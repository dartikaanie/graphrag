"""Benchmark latensi RETRIEVAL SAJA untuk Kondisi B, C-Acc, C-Acc+Vote dengan sub-timer seragam.

Tidak ada panggilan LLM generator / panel juri. Kode eksperimen tidak diubah: fungsi retrieval yang sama
diimpor dari llm/b_rag/b_condition_b_rag.py, llm/b_rag/kg_corpus.py, llm/c_graphrag/c_graphrag.py,
llm/common/anchors.py. Dua bagian TIDAK bisa diimpor sebagai satu fungsi dan disalin dengan timer
(lihat README.md, "Salinan"):
  * retrieve_context_kg()      (b_condition_b_rag.py:489-511)  -> retrieve_b() di bawah
  * blok per-pertanyaan C v5   (c_graphrag.py:1306-1401)       -> retrieve_c() di bawah
Semua yang dipanggil di dalamnya (kg.search, kg.fetch_docs, select_answer_level_anchors, fetch_answer_pool,
traverse_graph, semantic_expansion, fuse_and_rank, build_*_messages) adalah fungsi asli, tidak ditulis ulang.

Jalankan dari root repositori:
    ~/.pyenv/versions/3.10.9/bin/python bench_latency/bench_latency.py --help
"""
import argparse
import csv
import json
import os
import platform
import random
import subprocess
import sys
import threading
import time
from datetime import datetime, timezone
from pathlib import Path

sys.dont_write_bytecode = True
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"

ROOT = Path(__file__).resolve().parent.parent
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "llm" / "c_graphrag"))  # `from embedding_cache import ...` seperti c_graphrag.py

CONDS = ["B", "C-Acc", "C-Acc+Vote"]
CFG = {"C-Acc": {"binary_trust": True, "vote_trust": False}, "C-Acc+Vote": {"binary_trust": False, "vote_trust": True}}
TOP_K, N_ANCHOR, N_EXP, TOKEN_CHUNK, ALPHA, MAX_HOPS = 5, 3, 3, 400, 0.25, 2
EMBED_MODEL = "all-MiniLM-L6-v2"
SEED_DATA = 42
STAGES = ["T1", "T2", "T3", "T4", "T5", "T6", "T7", "T8"]
SPIKE_MS = 30_000.0
ORIGINAL = {  # hasil eksperimen utama (hanya dibaca: ID top-5 untuk cek kebenaran)
    "B": "llm/b_rag/results/condition_b_openai_gpt-4o-mini_n384_seed42_grounded_v3_4313f6c578.jsonl",
    "C-Acc": "llm/c_graphrag/results/ablation_cv2_binarytrust_test/condition_c_openai_gpt-4o-mini_n384_seed42_fw1-0-0-0_v5-alpha0-25_binarytrust_v3_7048606315.jsonl",
    "C-Acc+Vote": "llm/c_graphrag/results/main_cells/cacc_vote/condition_c_openai_gpt-4o-mini_n384_seed42_fw1-0-0-0_v5-alpha0-25_votetrust_v3_b71a886f71.jsonl",
}
pc = time.perf_counter


def ms(x):
    return round(x * 1000.0, 3)


def log(msg):
    print(f"{datetime.now().strftime('%H:%M:%S')} | {msg}", flush=True)


# --------------------------------------------------------------------------- pemantau sumber daya
class Sampler(threading.Thread):
    COLS = ["timestamp_utc", "t_epoch", "fase", "cpu_sistem_pct", "cpu_proses_pct", "load1", "load5", "mem_terpakai_pct",
            "mem_tersedia_mb", "swap_terpakai_mb", "rss_proses_mb", "disk_baca_mb_per_s", "disk_tulis_mb_per_s"]

    def __init__(self, path):
        super().__init__(daemon=True)
        import psutil
        self.ps, self.proc = psutil, psutil.Process()
        self.path, self.stop_ev, self.fase = Path(path), threading.Event(), "init"

    def run(self):
        ps = self.ps
        new = not self.path.exists()
        f = open(self.path, "a", newline="")
        w = csv.writer(f)
        if new:
            w.writerow(self.COLS)
        ps.cpu_percent(None)
        self.proc.cpu_percent(None)
        prev, tprev = ps.disk_io_counters(), time.time()
        while not self.stop_ev.wait(1.0):
            now = time.time()
            io = ps.disk_io_counters()
            dt = max(now - tprev, 1e-6)
            vm, sw = ps.virtual_memory(), ps.swap_memory()
            la = os.getloadavg()
            w.writerow([datetime.fromtimestamp(now, timezone.utc).isoformat(), f"{now:.3f}", self.fase, ps.cpu_percent(None),
                        self.proc.cpu_percent(None), la[0], la[1], vm.percent, round(vm.available / 2**20, 1),
                        round(sw.used / 2**20, 1), round(self.proc.memory_info().rss / 2**20, 1),
                        round((io.read_bytes - prev.read_bytes) / 2**20 / dt, 3),
                        round((io.write_bytes - prev.write_bytes) / 2**20 / dt, 3)])
            f.flush()
            prev, tprev = io, now
        f.close()


def top_processes(path, fase, n=8):
    import psutil
    procs = list(psutil.process_iter(["pid", "name"]))
    for p in procs:
        try:
            p.cpu_percent(None)
        except Exception:
            pass
    time.sleep(1.0)
    rows = []
    for p in procs:
        try:
            rows.append((p.cpu_percent(None), p.info["pid"], p.info["name"], round(p.memory_info().rss / 2**20, 1)))
        except Exception:
            pass
    rows.sort(reverse=True)
    new = not Path(path).exists()
    with open(path, "a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["timestamp_utc", "fase", "peringkat", "pid", "nama", "cpu_pct", "rss_mb"])
        for i, (cpu, pid, name, rss) in enumerate(rows[:n], 1):
            w.writerow([datetime.now(timezone.utc).isoformat(), fase, i, pid, name, cpu, rss])


# --------------------------------------------------------------------------- lingkungan & data
class Env:
    pass


def setup(out_dir, log=log):
    """Muat semua sekali: sampel (seperti c_graphrag.main baris ~2078-2100), Neo4j, FAISS, memmap, model, indeks B."""
    import numpy as np
    import duckdb
    import llm.c_graphrag.c_graphrag as cg  # mengatur OMP_NUM_THREADS=1 (setdefault) sebelum faiss dimuat, seperti eksperimen
    import llm.b_rag.b_condition_b_rag as bm
    from llm.common.leakage import LeakageContext
    from llm.common.anchors import select_answer_level_anchors
    from llm.common.question_index import query_vector
    from llm.sample_split import verify_sample
    from llm.b_rag.kg_corpus import load_kg_answer_index
    import faiss

    e = Env()
    e.cg, e.bm, e.np = cg, bm, np
    e.select_answer_level_anchors, e.query_vector = select_answer_level_anchors, query_vector
    qp, ap = os.getenv("QUESTIONS_PARQUET"), os.getenv("ANSWERS_PARQUET")
    con = duckdb.connect()
    con.execute("SET memory_limit='2GB'")
    con.execute("SET threads=2")
    con.execute("SET preserve_insertion_order=false")
    pool = 384 * 4
    cand = cg.filter_by_token_limit(cg.get_candidate_questions(con, qp, ap, pool, SEED_DATA))
    test_df = cg.sample_questions_split(cand, 384, SEED_DATA, split="test")
    verify_sample(test_df["Id"], "test", 384, 385)  # == llm/sample_ids/test_ids_v1.json
    dev_df = cg.sample_questions_split(cand, 30, SEED_DATA, split="dev", dev_offset=385)
    assert not (set(test_df["Id"]) & set(dev_df["Id"])), "dev dan test tidak boleh beririsan"
    acc = cg.get_accepted_answers(con, ap, test_df["AcceptedAnswerId"].dropna().unique().tolist())
    test_df = test_df.merge(acc, on="AcceptedAnswerId", how="left").dropna(subset=["AcceptedAnswerBody"]).reset_index(drop=True)
    assert len(test_df) == 384
    e.test_df, e.dev_df = test_df, dev_df
    ids = [int(x) for x in list(test_df["Id"]) + list(dev_df["Id"])]
    e.ans_map_c = cg.get_all_answer_ids_for_questions(con, ap, ids)

    e.driver, e.database = cg.connect_neo4j(log)
    e.faiss_index, e.faiss_ids, e.faiss_emb, e.id_to_row = cg.load_faiss_cache(Path(os.getenv("KG_WORKSPACE_DIR")), log)
    from sentence_transformers import SentenceTransformer
    e.embed_model = SentenceTransformer(EMBED_MODEL, device="cpu")
    index_cache = os.getenv("INDEX_CACHE_DIR", str(ROOT / "llm" / "b_rag" / "index_cache"))
    e.kg = load_kg_answer_index(index_cache, TOKEN_CHUNK, EMBED_MODEL, log)
    e.ans_map_b = e.kg.thread_answer_ids(ids)
    # Cache embedding kandidat: isi cache eksperimen dibaca (read-only, immutable) ke SQLite DALAM MEMORI. Tidak ada tulisan ke
    # file cache eksperimen maupun ke disk; folder proyek disinkronkan sehingga SQLite WAL di dalamnya gagal (disk I/O error).
    import sqlite3
    from embedding_cache import EmbeddingCache, default_cache_path
    e.cache = EmbeddingCache(":memory:")
    src = sqlite3.connect(f"file:{default_cache_path()}?mode=ro&immutable=1", uri=True)
    src.backup(e.cache._conn)
    src.close()
    e.cache_n_awal = e.cache._conn.execute("SELECT COUNT(*) FROM embeddings").fetchone()[0]
    log(f"cache embedding kandidat dimuat ke memori: {e.cache_n_awal} vektor")
    e.leakage = LeakageContext.from_mode("thread")

    # pembungkus pengukur (instance/modul di proses ini saja; file kode tidak diubah)
    e.acc = {"search": 0.0, "fuse_embed": 0.0}
    orig_search = e.kg.search

    def timed_search(*a, **k):
        t = pc()
        try:
            return orig_search(*a, **k)
        finally:
            e.acc["search"] += pc() - t

    e.kg.search = timed_search
    orig_sim = cg.compute_candidate_similarities

    def timed_sim(*a, **k):
        t = pc()
        try:
            return orig_sim(*a, **k)
        finally:
            e.acc["fuse_embed"] += pc() - t

    cg.compute_candidate_similarities = timed_sim
    e.faiss = faiss
    return e


def env_info(e):
    import numpy, torch, sentence_transformers, neo4j, psutil, duckdb
    info = {"python": sys.version, "platform": platform.platform(), "machine": platform.machine(),
            "faiss": e.faiss.__version__, "faiss_omp_max_threads": e.faiss.omp_get_max_threads(),
            "OMP_NUM_THREADS": os.environ.get("OMP_NUM_THREADS"), "torch": torch.__version__, "torch_threads": torch.get_num_threads(),
            "sentence_transformers": sentence_transformers.__version__, "numpy": numpy.__version__, "neo4j_driver": neo4j.__version__,
            "duckdb": duckdb.__version__, "psutil": psutil.__version__, "cpu_logical": psutil.cpu_count(), "cpu_physical": psutil.cpu_count(False),
            "ram_total_gb": round(psutil.virtual_memory().total / 2**30, 2), "neo4j_database": e.database,
            "cache_embedding_vektor_awal": e.cache_n_awal, "index_faiss_pertanyaan_ntotal": e.faiss_index.ntotal, "index_jawaban_B_ntotal": getattr(e.kg, "ntotal", None),
            "kg_workspace_dir": os.getenv("KG_WORKSPACE_DIR")}
    try:
        with e.driver.session(database=e.database) as s:
            info["neo4j_components"] = [dict(r) for r in s.run("CALL dbms.components() YIELD name, versions, edition RETURN name, versions, edition")]
            try:
                info["neo4j_memory_config"] = {r["name"]: r["value"] for r in s.run(
                    "CALL dbms.listConfig() YIELD name, value WHERE name CONTAINS 'memory' OR name CONTAINS 'pagecache' RETURN name, value")}
            except Exception as ex:
                info["neo4j_memory_config"] = f"tidak dapat dibaca: {type(ex).__name__}: {ex}"
    except Exception as ex:
        info["neo4j_error"] = f"{type(ex).__name__}: {ex}"
    return info


# --------------------------------------------------------------------------- retrieval berinstrumen
def retrieve_b(e, row):
    """Salinan retrieve_context_kg() (b_condition_b_rag.py:489-511) dengan timer; tiap pemanggilan di dalamnya fungsi asli."""
    qid = int(row["Id"])
    st = {}
    t = pc()
    excl = e.leakage.exclusion_for(qid, e.ans_map_b.get(qid, []), row["AcceptedAnswerId"])
    st["T0"] = ms(pc() - t)
    leak = {"n_hits_filtered": 0}
    t = pc()  # b_condition_b_rag.py:606-607
    query_text = e.bm.build_query_text(row["Title"], row["Body"])
    q = e.bm.encode_query(e.embed_model, query_text)
    st["T1"] = ms(pc() - t)
    t = pc()  # :496 kg.search
    hits = e.kg.search(q, TOP_K, excl, stats=leak)
    st["T2"] = ms(pc() - t)
    t = pc()  # :497-511 fetch_docs + susun hasil + provenance
    docs = e.kg.fetch_docs([int(e.kg.answer_ids[r]) for r, _ in hits])
    res = []
    for r, score in hits:
        aid = int(e.kg.answer_ids[r])
        d = docs[aid]
        res.append({"answer_id": aid, "question_id": int(d["question_id"]), "question_title": d["question_title"],
                    "chunk_text": d["doc_text"], "score": score, "is_accepted": bool(d["is_accepted"])})
    retrieved = e.bm.add_vector_only_provenance(res)
    st["T7"] = ms(pc() - t)
    t = pc()  # penyusunan konteks/prompt (tanpa memanggil LLM): b_condition_b_rag.py:633
    e.bm.build_rag_messages(row["Title"], row["Body"], row["Tags"], retrieved, require_citation=True, require_grounding=True)
    st["T8"] = ms(pc() - t)
    return [int(r["answer_id"]) for r in retrieved], st


def retrieve_c(e, row, cond):
    """Salinan blok per-pertanyaan C v5 (c_graphrag.py:1306-1401, cabang v5) dengan timer."""
    cg, cfg = e.cg, CFG[cond]
    qid = int(row["Id"])
    st = {}
    t = pc()  # :1310
    excl = e.leakage.exclusion_for(qid, e.ans_map_c.get(qid, []), row["AcceptedAnswerId"])
    st["T0"] = ms(pc() - t)
    exq, exa = set(excl.question_ids), set(excl.answer_ids)
    leak = {"n_hits_filtered": 0}
    t = pc()  # :1320-1325
    if qid in e.id_to_row:
        q = e.query_vector(e.faiss_emb, e.id_to_row[qid])
    else:
        q = cg.embed_query(e.bm.build_query_text(row["Title"], row["Body"]), e.embed_model)
        st["T1_jalur"] = "encode"
    st["T1"] = ms(pc() - t)
    e.acc["search"] = e.acc["fuse_embed"] = 0.0
    t = pc()  # :1330 (kg.search + pemetaan anchor di dalam satu fungsi asli; kg.search dibungkus untuk memisahkan T2)
    anchors, b_hits = e.select_answer_level_anchors(e.kg, q, N_ANCHOR, excl, stats=leak)
    tt = pc() - t
    st["T2"] = ms(e.acc["search"])
    st["T3"] = ms(tt - e.acc["search"])
    t = pc()  # :1332
    b_cand = cg.fetch_answer_pool(e.driver, e.database, [int(e.kg.answer_ids[r]) for r, _ in b_hits], exq, exa,
                                  binary_trust=cfg["binary_trust"], net_score_filter=False, vote_trust=cfg["vote_trust"])
    st["T7"] = ms(pc() - t)
    anchor_ids = [a for a, _ in anchors]
    t = pc()  # :1349-1355
    graph = []
    if anchor_ids:
        graph = cg.traverse_graph(e.driver, e.database, anchor_ids, exq, exa, max_hops=MAX_HOPS, edge_types=None, trust_weights=True,
                                  binary_trust=cfg["binary_trust"], net_score_filter=False, vote_trust=cfg["vote_trust"])
    st["T4"] = ms(pc() - t)
    t = pc()  # :1358-1368
    seen = exq | set(anchor_ids)
    expn = cg.semantic_expansion(e.driver, e.database, graph, e.faiss_index, e.faiss_ids, e.embed_model, N_EXP, seen, exq, exa,
                                 edge_types=None, stats=leak, require_answer=True, trust_weights=True,
                                 binary_trust=cfg["binary_trust"], net_score_filter=False, vote_trust=cfg["vote_trust"])
    st["T5"] = ms(pc() - t)
    t = pc()  # :1380-1393
    pins = cg.V5_FUSION_PINS
    retrieved, _ = cg.fuse_and_rank(b_cand + graph, expn, TOP_K, TOKEN_CHUNK, fusion_mode="trust_weighted",
                                    w_path_trust=pins["w_path_trust"], w_intrinsic=pins["w_intrinsic"],
                                    expansion_trust_cap=pins["expansion_trust_cap"], c_retrieval_version="v5", alpha=ALPHA,
                                    embed_model=e.embed_model, query_emb=q, embedding_cache=e.cache,
                                    accepted_only=cg.DEFAULT_ACCEPTED_ONLY, use_author_trust=False, trace={}, net_score_filter=False)
    st["T6"] = ms(pc() - t)
    st["T6a_embedding_kandidat"] = ms(e.acc["fuse_embed"])  # bagian dari T6, bukan tahap tambahan
    t = pc()  # penyusunan konteks/prompt (tanpa LLM): c_graphrag.py:1461
    from llm.prompts import build_graphrag_messages
    build_graphrag_messages(row["Title"], row["Body"], row["Tags"], retrieved, require_grounding=True)
    st["T8"] = ms(pc() - t)
    # referensi, DI LUAR total: biaya meng-embed teks kueri seperti yang dilakukan B (T1 B)
    t = pc()
    e.bm.encode_query(e.embed_model, e.bm.build_query_text(row["Title"], row["Body"]))
    st["T1_referensi_encode"] = ms(pc() - t)
    return [int(r["answer_id"]) for r in retrieved], st


def retrieve(e, row, cond):
    return retrieve_b(e, row) if cond == "B" else retrieve_c(e, row, cond)


# --------------------------------------------------------------------------- penulisan data
COLS = (["putaran", "mode", "kondisi", "urutan_dalam_blok", "indeks_pertanyaan", "id_pertanyaan", "seed_urutan_pertanyaan", "waktu_mulai_utc",
         "t_epoch", "fase"] + [f"{s}_ms" for s in STAGES] +
        ["T_total_retrieval_ms", "T_bersama_ms", "T_tambahan_C_ms", "T_setara_timer_asli_ms", "T0_exclusion_ms", "T6a_embedding_kandidat_ms",
         "T1_referensi_encode_ms", "T1_jalur", "lonjakan", "top5_answer_id"])


class Writer:
    def __init__(self, path):
        new = not Path(path).exists()
        self.f = open(path, "a", newline="")
        self.w = csv.DictWriter(self.f, fieldnames=COLS)
        if new:
            self.w.writeheader()

    def row(self, **kw):
        self.w.writerow(kw)

    def flush(self):
        self.f.flush()


def one(e, wr, sampler, row, cond, meta, record=True):
    t_epoch = time.time()
    ids, st = retrieve(e, row, cond)
    if not record:
        return ids
    stages = {s: st.get(s) for s in STAGES}
    vals = [v for v in stages.values() if v is not None]
    total = round(sum(vals), 3)
    g = lambda k: st.get(k)  # noqa: E731
    bersama = round(stages["T1"] + stages["T2"], 3)
    tamb = None if cond == "B" else round(sum(stages[s] for s in ("T3", "T4", "T5", "T6")), 3)
    setara = round(sum(stages[s] for s in STAGES[:7] if stages[s] is not None) + (g("T0") if cond != "B" else 0), 3)
    wr.row(**meta, kondisi=cond, id_pertanyaan=int(row["Id"]), waktu_mulai_utc=datetime.fromtimestamp(t_epoch, timezone.utc).isoformat(),
           t_epoch=f"{t_epoch:.3f}", fase=sampler.fase, **{f"{s}_ms": stages[s] for s in STAGES},
           T_total_retrieval_ms=total, T_bersama_ms=bersama, T_tambahan_C_ms=tamb, T_setara_timer_asli_ms=setara, T0_exclusion_ms=g("T0"),
           T6a_embedding_kandidat_ms=g("T6a_embedding_kandidat"), T1_referensi_encode_ms=g("T1_referensi_encode"), T1_jalur=g("T1_jalur"),
           lonjakan=int(total > SPIKE_MS), top5_answer_id=" ".join(map(str, ids)))
    return ids


def warmup(e, cond, sampler):
    sampler.fase = f"pemanasan:{cond}"
    t = pc()
    for _, row in e.dev_df.iterrows():
        retrieve(e, row, cond)
    log(f"      pemanasan {cond}: {len(e.dev_df)} pertanyaan dev, {pc() - t:.1f} s (dibuang)")


def run_session(e, args, wr, sampler, out_dir):
    n = args.smoke or 384
    rows = [e.test_df.iloc[i] for i in range(n)]
    label = args.label or ("interleave_hangat" if args.interleave else ("terputar_dingin" if args.sesi == "dingin" else "terputar_hangat"))
    conds = args.kondisi or CONDS
    plan = []
    if args.interleave:
        rounds = [args.nomor_putaran or 1]
    else:
        rounds = [args.nomor_putaran] if args.nomor_putaran else list(range(1, args.putaran + 1))
    for r in rounds:
        rng = random.Random(args.seed * 1000 + r)
        order = list(conds)
        rng.shuffle(order)
        plan.append({"putaran": r, "urutan_kondisi": order, "seed_urutan_kondisi": args.seed * 1000 + r})
    for p in plan:
        r = p["putaran"]
        top_processes(out_dir / "proses_teratas.csv", f"awal putaran {r} [{label}]")
        if args.interleave:
            if not args.tanpa_pemanasan:
                for c in p["urutan_kondisi"]:
                    warmup(e, c, sampler)
            qseed = args.seed * 1000 + r + 777
            idx = list(range(n))
            random.Random(qseed).shuffle(idx)
            crng = random.Random(qseed + 1)
            sampler.fase = f"putaran{r}:interleave"
            for k, i in enumerate(idx):
                order = list(conds)
                crng.shuffle(order)
                for c in order:
                    one(e, wr, sampler, rows[i], c, dict(putaran=r, mode=label, urutan_dalam_blok=k, indeks_pertanyaan=i + 1, seed_urutan_pertanyaan=qseed))
                if k % 50 == 0:
                    wr.flush()
                    log(f"      [{label} r{r}] {k + 1}/{n}")
        else:
            for c in p["urutan_kondisi"]:
                if not args.tanpa_pemanasan:
                    warmup(e, c, sampler)
                qseed = args.seed * 1000 + r * 10 + CONDS.index(c) + 1
                idx = list(range(n))
                random.Random(qseed).shuffle(idx)
                sampler.fase = f"putaran{r}:{c}"
                t = pc()
                for k, i in enumerate(idx):
                    one(e, wr, sampler, rows[i], c, dict(putaran=r, mode=label, urutan_dalam_blok=k, indeks_pertanyaan=i + 1, seed_urutan_pertanyaan=qseed))
                    if k % 50 == 0:
                        wr.flush()
                wr.flush()
                log(f"      [{label} r{r}] {c}: {n} pertanyaan, {pc() - t:.1f} s")
        top_processes(out_dir / "proses_teratas.csv", f"akhir putaran {r} [{label}]")
    return plan, label


def cold_orchestrate(args, out_dir):
    """Sesi dingin: proses baru per (putaran, kondisi); bila `sudo -n purge` tersedia, cache OS dikosongkan dulu, jika tidak
    TIDAK dipaksa dan dicatat bahwa dingin hanya berarti proses baru."""
    notes = []
    for r in range(1, args.putaran + 1):
        rng = random.Random(args.seed * 1000 + r)
        order = list(CONDS)
        rng.shuffle(order)
        for c in order:
            rc = subprocess.run(["sudo", "-n", "purge"], capture_output=True).returncode
            notes.append({"putaran": r, "kondisi": c, "purge_returncode": rc, "cache_os_dikosongkan": rc == 0})
            cmd = [sys.executable, str(Path(__file__)), "--sesi", "dingin-worker", "--kondisi", c, "--nomor-putaran", str(r), "--putaran", "1",
                   "--seed", str(args.seed), "--keluaran", str(out_dir), "--tanpa-pemanasan", "--label", "terputar_dingin"]
            if args.smoke:
                cmd += ["--smoke", str(args.smoke)]
            log(f"[dingin] putaran {r} kondisi {c} purge_rc={rc}")
            subprocess.run(cmd, check=True)
    (out_dir / "sesi_dingin_catatan.json").write_text(json.dumps(notes, indent=1))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--putaran", type=int, default=5, help="jumlah putaran R (default 5)")
    ap.add_argument("--seed", type=int, default=42, help="seed dasar untuk urutan kondisi/pertanyaan (dicatat per baris)")
    ap.add_argument("--interleave", action="store_true", help="per pertanyaan jalankan B, C-Acc, C-Acc+Vote berurutan acak; satu putaran")
    ap.add_argument("--sesi", choices=["hangat", "dingin", "dingin-worker"], default="hangat")
    ap.add_argument("--keluaran", default=str(HERE), help="folder keluaran (harus di dalam bench_latency/)")
    ap.add_argument("--smoke", type=int, default=0, help="uji asap: hanya N pertanyaan pertama; tampilkan ringkasan")
    ap.add_argument("--kondisi", nargs="+", choices=CONDS, default=None)
    ap.add_argument("--tanpa-pemanasan", action="store_true")
    ap.add_argument("--nomor-putaran", type=int, default=0)
    ap.add_argument("--label", default=None)
    args = ap.parse_args()
    out_dir = Path(args.keluaran).resolve()
    assert str(out_dir).startswith(str(HERE)), "keluaran harus di dalam bench_latency/"
    out_dir.mkdir(parents=True, exist_ok=True)
    if args.sesi == "dingin":
        cold_orchestrate(args, out_dir)
        return
    log(f"memuat lingkungan (sekali per proses) ...")
    e = setup(out_dir)
    info = env_info(e)
    (out_dir / "lingkungan.json").write_text(json.dumps(info, indent=1, default=str))
    log(f"FAISS omp_max_threads={info['faiss_omp_max_threads']} OMP_NUM_THREADS={info['OMP_NUM_THREADS']} python={platform.python_version()}")
    sampler = Sampler(out_dir / "sumber_daya.csv")
    sampler.start()
    wr = Writer(out_dir / "data_per_pertanyaan.csv")
    t0 = time.time()
    try:
        plan, label = run_session(e, args, wr, sampler, out_dir)
    finally:
        wr.flush()
        sampler.stop_ev.set()
        sampler.join(3)
        e.cache.close()
    meta = {"argv": sys.argv, "mulai_utc": datetime.fromtimestamp(t0, timezone.utc).isoformat(), "selesai_utc": datetime.now(timezone.utc).isoformat(),
            "rencana": plan, "label": label}
    with open(out_dir / "rencana_sesi.jsonl", "a") as f:
        f.write(json.dumps(meta) + "\n")
    log("selesai")


if __name__ == "__main__":
    main()
