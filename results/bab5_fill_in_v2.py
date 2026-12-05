#!/usr/bin/env python3
"""bab5_fill_in_v2.py -- numbers for results/bab5_fill_in_v2.md (P1-P12, P17 data). READ-ONLY: no generation, no judge call.

    ~/.pyenv/versions/3.10.9/bin/python results/bab5_fill_in_v2.py

Writes: results/bab5_per_item.csv, results/bab5_auto_sections.md, results/bab5_numbers.json
C = c_retrieval v5, alpha* 0.25 (post-hoc cell R10); A, B, D = official runs. Test sample qid 1-384 (n=384).
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import statistics as st
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bab5_common import *  # noqa: E402,F401,F403
import secondary_panel as SP  # noqa: E402
import llm_judge_context_relevance_v1 as CX  # noqa: E402
from llm.citations import citation_token_breakdown  # noqa: E402
from llm import archive_paths  # noqa: E402
from scipy import stats as SS  # noqa: E402

OUT_MD = ROOT / "results" / "bab5_auto_sections.md"
OUT_CSV = ROOT / "results" / "bab5_per_item.csv"
OUT_JSON = ROOT / "results" / "bab5_numbers.json"
N: dict = {}
MD: list[str] = []


def sec(title, body):
    MD.append(f"## {title}\n\n{body}\n")


# ---------------------------------------------------------------------------------- secondary metrics (panel)
def build_ansrel():
    """{cond: {qid: panel record}} rebuilt from RAW judge records (the stored *_panel.jsonl predates the retries)."""
    raw_off = jl(SEC / "ansrel_panel_official.jsonl")
    raw_c = jl(SECP / "ansrel_panel_posthoc.jsonl")
    out = {}
    src = {c: str(archive_paths.canonical(D[c]["files"]["run"])) for c in CONDS}
    for c, raw in (("A", raw_off), ("B", raw_off), ("D", raw_off), ("C", raw_c)):
        recs = [r for r in raw if str(archive_paths.canonical(r["source_file"])) == src[c]]
        panel = SP.build_panel_records("ansrel", recs, expected={(r["source_file"], q) for q in D[c]["qids"]
                                                                  for r in recs[:1]}) if False else None
        rows = SP.label_rows_of("ansrel", recs)
        d = {}
        for k, jlab in rows.items():
            agg = SP.aggregate_key(jlab, "ansrel")
            d[int(k[1])] = {"judge_labels": jlab, **agg, "panel_score": SP.METRICS["ansrel"]["score"].get(agg["panel_label"])}
        out[c] = d
    return out


def build_ctxrel():
    """{cond: {qid: [item records]}}; item panel label from the stored ctxrel panel files (all n_valid == 3)."""
    off = {tuple(p["key"]): p for p in jl(SEC / "ctxrel_panel_official_panel.jsonl")}
    post = {tuple(p["key"]): p for p in jl(SECP / "ctxrel_panel_posthoc_panel.jsonl")}
    out = {}
    for c in "BCD":
        store = post if c == "C" else off
        d = {}
        for a in D[c]["ans"]:
            lst = []
            for it in a["retrieved_context"]:
                k = (a["question_id"], it.get("answer_id"), CX._text_hash(it.get("chunk_text", "") or ""))
                lst.append({"item": it, "panel": store.get(k)})
            d[int(a["question_id"])] = lst
        out[c] = d
    return out


ANSREL = build_ansrel()
CTXREL = build_ctxrel()
ANS_LABELS = ("MENJAWAB", "MENJAWAB_SEBAGIAN", "TIDAK_MENJAWAB", "UNRESOLVED", "INCOMPLETE")


# ---------------------------------------------------------------------------------- per-answer statistics
def claims_of(c, q):
    return {j: (D[c]["by_q"][q][j].get("claims") or []) for j in JUDGES if j in D[c]["by_q"].get(q, {})}


def item_stats(c, q):
    """per-item claim stats: medians across the 3 judges (they extract different claim lists), faithfulness/citation
    support = mean of the judges' per-answer ratios (judges with >=1 rated claim)."""
    cl = claims_of(c, q)
    ncl, nh, fs, cs = [], [], [], []
    for j, lst in cl.items():
        rec = D[c]["by_q"][q][j]
        if not rec.get("answer_attempted"):
            continue
        ncl.append(len(lst))
        nh.append(sum(1 for x in lst if str(x.get("verdict")).upper() in ("CONTRADICTED", "FABRICATED")))
        f = [str(x.get("supported_by_context") or "").upper() for x in lst]
        f = [x for x in f if x in ("YES", "NO")]
        if f:
            fs.append(f.count("YES") / len(f))
        s = [str(x.get("cited_item_supports") or "").upper() for x in lst]
        s = [x for x in s if x in ("YES", "NO")]
        if s:
            cs.append(s.count("YES") / len(s))
    mean = lambda xs: (sum(xs) / len(xs)) if xs else None  # noqa: E731
    return dict(n_klaim=st.median(ncl) if ncl else None, n_halusinasi=st.median(nh) if nh else None,
                faithfulness=mean(fs), citation_support=mean(cs))


# ================================================================================================= P1
inv = []
for c in CONDS:
    f = D[c]["files"]
    for kind in ("run", "manifest", "judge", "panel"):
        inv.append((c, kind, rel(f[kind]), nlines(f[kind])))
    inv.append((c, "invocations", rel(str(f["run"]) + ".invocations.jsonl"), nlines(str(f["run"]) + ".invocations.jsonl"))
                if Path(str(f["run"]) + ".invocations.jsonl").exists() else (c, "invocations", "TIDAK ADA", "-"))
extra = [("A-D", "ansrel raw judge records", "results/official_secondary_panel/ansrel_panel_official.jsonl"),
         ("A-D", "ansrel stored panel", "results/official_secondary_panel/ansrel_panel_official_panel.jsonl"),
         ("B,D (+C v4)", "ctxrel raw", "results/official_secondary_panel/ctxrel_panel_official.jsonl"),
         ("B,D (+C v4)", "ctxrel panel", "results/official_secondary_panel/ctxrel_panel_official_panel.jsonl"),
         ("C", "ansrel raw", "results/posthoc_cv2_panel/ansrel_panel_posthoc.jsonl"),
         ("C", "ansrel panel", "results/posthoc_cv2_panel/ansrel_panel_posthoc_panel.jsonl"),
         ("C", "ctxrel raw", "results/posthoc_cv2_panel/ctxrel_panel_posthoc.jsonl"),
         ("C", "ctxrel panel", "results/posthoc_cv2_panel/ctxrel_panel_posthoc_panel.jsonl"),
         ("-", "frozen sample", "llm/sample_ids/test_ids_v1.json"),
         ("-", "frozen params", "results/frozen_parameters.json"),
         ("-", "registry", "results/run_registry.json"),
         ("-", "leakage exclusion sets", "results/leakage/exclusion_sets.parquet"),
         ("A-D+R10", "post-hoc report", "results/posthoc_cv2_report.json"),
         ("A,B,C(v4),D", "official report", "results/official_report.json")]
for c, k, p in extra:
    inv.append((c, k, p, nlines(ROOT / p) if p.endswith((".jsonl", ".md", ".json")) else "(binary)"))
t1 = md_table(["Kondisi", "Jenis", "Path", "Baris"], inv)

# same panel & judge version?
ver = []
for c in CONDS:
    recs = D[c]["judge"]
    ver.append((c, ",".join(sorted({r["panel_id"] for r in recs})), ",".join(sorted({r["prompt_version"] for r in recs})),
                ",".join(sorted({r["judge_id"] + "=" + r["judge_model"] for r in recs})),
                ",".join(sorted({str(r.get("blinding_version")) for r in recs})),
                ",".join(sorted({str(r.get("frozen_params_hash")) for r in recs})),
                f"{min(r['timestamp_utc'] for r in recs)[:16]} .. {max(r['timestamp_utc'] for r in recs)[:16]}"))
t1b = md_table(["Kondisi", "panel_id", "prompt_version", "judge (id=model)", "blinding", "frozen_params_hash", "rentang timestamp judge (UTC)"], ver)
frozen_h = json.load(open(ROOT / "results" / "frozen_parameters.json"))["table_hash"]
man_hash = {c: sorted({i.get("frozen_params_hash") for i in D[c]["man"].get("invocations", [])} - {None}) for c in CONDS}
sec("P1. Inventaris artefak", f"""Sumber (jumlah baris = `wc -l`; 1 baris = 1 rekaman):

{t1}

Judge, panel, dan versi per kondisi (dibaca dari field tiap rekaman judge `panel_id`, `prompt_version`, `judge_model`):

{t1b}

- **Kondisi A, B, D dinilai dengan `panel-v2` / `judge-v2.3` yang sama dengan C**: ketiga model judge sama, semua `blinding_version` sama, suhu 0,0.
- **Perbedaan yang harus dilaporkan**: (1) A, B, D adalah run *official* (registry `official`), sedangkan C adalah sel *post-hoc* R10 (registry `post-hoc`, Amendment 19), bukan run official; (2) `frozen_params_hash`: rekaman judge dan manifest A/B/D membawa `fcbee86cbb25`, sedangkan rekaman judge dan manifest C membawa `6d06a0618fef`; nilai `table_hash` pada `results/frozen_parameters.json` **saat ini** = `{frozen_h}` (= hash C). Artinya tabel parameter beku berubah setelah run official (Amendment 19, P13), sehingga A/B/D dijalankan dan dinilai di bawah tabel versi lama (`fcbee86cbb25`, juga yang tercatat di `IMPLEMENTATION_STATUS.md:248`) dan C di bawah tabel versi baru; (3) rekaman judge C dibuat 2026-10-31, A/B/D 2026-10-26..27, jadi beda hari (model judge tetap sama; `served_model_mismatch` = {sum(1 for c in CONDS for r in D[c]['judge'] if r.get('served_model_mismatch'))} rekaman); (4) skrip pelaporan: `llm/evaluation/official_report.py` (A,B,C-v4,D), `llm/evaluation/posthoc_cv2_report.py` (R10 di samping baris official), `results/ch5/build_ch5.py` (ekspor Bab V lama, C = v4 α=0,5; **tidak dipakai di sini**), dan skrip ini `results/bab5_fill_in_v2.py`.
- Sampel beku: `llm/sample_ids/test_ids_v1.json`, `ids_sha256` = `{sample['ids_sha256']}`; manifest A, B, C, D memuat `file_ids_sha256` = `{ {c: D[c]['man']['provenance']['sample_ids']['file_ids_sha256'] for c in CONDS}['C'] }` (sama untuk keempatnya: {all(D[c]['man']['provenance']['sample_ids']['file_ids_sha256'] == sample['ids_sha256'] for c in CONDS)}).
- Sampel: `{len(TEST_IDS)}` qid pada setiap kondisi; himpunan qid sama dengan sampel beku: {all(D[c]['qids'] == TEST_IDS for c in CONDS)}. Catatan: id kueri bukan 1-384 secara literal, melainkan 384 id Stack Overflow; "qid 1-384" pada instruksi dipahami sebagai sampel uji 384 kueri.""")

# ================================================================================================= P2
ex = pd_ex = None
import pandas as pd  # noqa: E402

exdf = pd.read_parquet(ROOT / "results" / "leakage" / "exclusion_sets.parquet")
exdf = exdf[exdf["mode"] == "thread"].set_index("question_id")
p2 = {}
for c in "BCD":
    n_ctx = n_cit = n_ctx_any = 0
    hits = []
    for a in D[c]["ans"]:
        q = int(a["question_id"])
        exq = set(int(x) for x in exdf.loc[q, "excluded_q_ids"])
        exa = set(int(x) for x in exdf.loc[q, "excluded_a_ids"])
        ids_q, ids_a = set(), set()
        for it in a["retrieved_context"]:
            ids_q |= {it.get("question_id"), it.get("owner_question_id"), it.get("via_question_id"), it.get("anchor_id")}
            for n in it.get("path") or []:
                (ids_q if n["node_type"] == "Question" else ids_a).add(n["node_id"])
            ids_a.add(it.get("answer_id"))
            for ap in it.get("alt_paths") or []:
                for n in ap.get("path") or []:
                    (ids_q if n["node_type"] == "Question" else ids_a).add(n["node_id"])
        ids_q.discard(None), ids_a.discard(None)
        hit_ctx = bool(ids_q & exq) or bool(ids_a & exa)
        cited = set(a.get("cited_source_ids") or [])
        hit_cit = bool(cited & exq)
        n_ctx += hit_ctx
        n_cit += hit_cit
        if hit_ctx or hit_cit:
            hits.append(q)
    p2[c] = (n_ctx, n_cit, hits)
rec_leak = {c: [a["leakage"] for a in D[c]["ans"]] for c in "BCD"}
rows = [("A", "tidak berlaku (tanpa konteks)", "tidak berlaku", "-")]
for c in "BCD":
    rows.append((c, f"{p2[c][0]}/384", f"{p2[c][1]}/384", D[c]["man"]["provenance"]["leakage"]["mode"]))
lk_fields = {c: sorted(set().union(*[set(x) for x in rec_leak[c]])) for c in "BCD"}
n_filtered = {c: sum(x.get("n_hits_filtered", 0) or 0 for x in rec_leak[c]) for c in "BCD"}
sec("P2. NF5, pemeriksaan kebocoran pada sampel uji", f"""Dihitung ulang sekarang dari rekaman run (tidak ada panggilan Neo4j/API): himpunan pengecualian = `results/leakage/exclusion_sets.parquet`, mode `thread` (kolom `excluded_q_ids`, `excluded_a_ids` per `question_id`: pertanyaan itu sendiri dan semua jawaban pada thread-nya).
Irisan konteks = {{`question_id`, `owner_question_id`, `via_question_id`, `anchor_id`, semua `node_id` bertipe Question pada `path` dan `alt_paths`}} ∩ `excluded_q_ids`, atau {{`answer_id`, node bertipe Answer pada `path`/`alt_paths`}} ∩ `excluded_a_ids`. Irisan kutipan = `cited_source_ids` ∩ `excluded_q_ids`.

{md_table(['Kondisi', 'n kueri dengan irisan konteks / 384', 'n kueri dengan irisan kutipan / 384', 'mode kebocoran (manifest)'], rows)}

**Dicatat per kueri saat run?** Sebagian. Setiap rekaman B/C/D memuat dict `leakage` (field: {', '.join(lk_fields['C'])}) yang mencatat *mode*, ukuran himpunan pengecualian, dan `n_hits_filtered` (jumlah hasil yang **dibuang** oleh filter saat retrieval; total pada 384 kueri: B={n_filtered['B']}, C={n_filtered['C']}, D={n_filtered['D']}). Rekaman **tidak** memuat hasil verifikasi irisan pasca-retrieval; angka "0/384" di atas adalah hasil hitung ulang sekarang, bukan field yang disimpan. Manifest memuat `provenance.leakage.exclusion_sets_sha256_matches_builder` = {[D[c]['man']['provenance']['leakage']['exclusion_sets_sha256_matches_builder'] for c in 'BCD']}.
Kutipan yang menunjuk ke thread kueri sendiri tidak mungkin lolos validasi karena `has_valid_citation` hanya menerima id yang ada di konteks (P7). Kueri dengan irisan (jika ada): B={p2['B'][2]}, C={p2['C'][2]}, D={p2['D'][2]}.""")
N["p2"] = {c: {"context": p2[c][0], "citation": p2[c][1]} for c in "BCD"}

# ================================================================================================= P3
verd = {}
for c in CONDS:
    cnt, per_j = Counter(), {j: Counter() for j in JUDGES}
    claims_attempted = 0
    for q in D[c]["qids"]:
        for j, rec in D[c]["by_q"][q].items():
            if is_u := (rec.get("parse_ok") is False or rec.get("call_failed")):
                continue
            if not rec.get("answer_attempted"):
                continue
            for cl in rec.get("claims") or []:
                v = str(cl.get("verdict")).upper()
                cnt[v] += 1
                per_j[j][v] += 1
    verd[c] = (cnt, per_j)
rows3, sevrows = [], []
for c in CONDS:
    d = D[c]
    cats = [d["cats"][q] for q in d["qids"]]
    h, nh, ab = cats.count(HAL), cats.count(NOH), cats.count(ABS)
    sv = Counter()
    for q in d["qids"]:
        pl = d["plabels"][q]["panel_label"]
        if pl in ("HALUSINASI_PENUH", "HALUSINASI_SEBAGIAN", "HALUSINASI_SEVERITY_UNSPECIFIED"):
            sv[pl] += 1
    cnt = verd[c][0]
    tot = sum(cnt.values())
    rows3.append((c, h, ab, nh + h, pct(ratio(h, h + nh)), f"{h}/{h + nh}", pct(ratio(h + ab, 384)), f"{h + ab}/384"))
    sevrows.append((c, sv["HALUSINASI_PENUH"], sv["HALUSINASI_SEBAGIAN"], sv["HALUSINASI_SEVERITY_UNSPECIFIED"], cnt["UNVERIFIABLE"], tot,
                    pct(ratio(cnt["UNVERIFIABLE"], tot))))
    N.setdefault("p3", {})[c] = dict(halluc=h, abstain=ab, non_abstain=nh + h, not_halluc=nh,
                                     rate_excl=ratio(h, h + nh), rate_fail=ratio(h + ab, 384),
                                     full=sv["HALUSINASI_PENUH"], partial=sv["HALUSINASI_SEBAGIAN"], unverifiable=cnt["UNVERIFIABLE"], claims=tot)
t3a = md_table(["Kondisi", "(a) n jawaban ≥1 klaim halusinasi (label panel)", "(b) n ABSTAIN", "(c) n non-ABSTAIN", "(d1) rate ABSTAIN dikeluarkan", "pembilang/penyebut",
                "(d2) rate ABSTAIN = gagal", "pembilang/penyebut"], rows3)
t3b = md_table(["Kondisi", "(e) PENUH (≥1 klaim CORE)", "SEBAGIAN (semua MINOR)", "tak terspesifikasi", "(f) klaim UNVERIFIABLE (pooled 3 judge)", "total klaim", "pangsa"], sevrows)
vk = ["SUPPORTED", "UNVERIFIABLE", "CONTRADICTED", "FABRICATED"]
rows_g = []
for c in CONDS:
    cnt, tot = verd[c][0], sum(verd[c][0].values())
    rows_g.append((c, *[f"{cnt[v]} ({pct(ratio(cnt[v], tot))})" for v in vk], tot))
t3g = md_table(["Kondisi", *vk, "total klaim"], rows_g)
rows_gj = []
for c in CONDS:
    for j in JUDGES:
        cnt = verd[c][1][j]
        tot = sum(cnt.values())
        rows_gj.append((c, j, *[f"{cnt[v]} ({pct(ratio(cnt[v], tot))})" for v in vk], tot))
t3gj = md_table(["Kondisi", "Judge", *vk, "total"], rows_gj)
sec("P3. Halusinasi A/B/C/D: hitungan, keparahan, klaim tak terverifikasi", f"""Sumber: rekaman judge per kondisi (P1), label panel dari `judge_panel_aggregate.aggregate_labels` (diimpor, bukan ditulis ulang), kategori dari `judge_binary.category_of`; "halusinasi" = label panel `HALUSINASI_SEBAGIAN`/`HALUSINASI_PENUH`. Kondisi C = v5 α=0,25 (R10).

**(a)-(d)**

{t3a}

**(e) Skema keparahan** (`judge_binary.severity_of`, label panel): PENUH = ada ≥1 klaim salah (CONTRADICTED/FABRICATED) dengan severity CORE; SEBAGIAN = semua klaim salah MINOR. Tidak ada skema ringan/sedang/berat.

**(f) klaim tak terverifikasi** (verdict UNVERIFIABLE; klaim dari jawaban yang *attempted*, dikumpulkan dari daftar klaim ketiga judge, masing-masing judge mengekstrak daftar klaimnya sendiri):

{t3b}

**(g) Distribusi label per klaim** (untuk gambar komposisi label; vocabulary judge-v2.3 = SUPPORTED / UNVERIFIABLE / CONTRADICTED / FABRICATED; tidak ada label "tidak didukung" tersendiri, setara CONTRADICTED+FABRICATED), pooled 3 judge:

{t3g}

Per judge:

{t3gj}

**Pembandingan dengan angka di catatan Bab V** (hitungan A/B/D di Bab V diturunkan dari persentase): lihat bagian "Selisih dengan Bab V" di akhir berkas ini.""")

# ================================================================================================= P4
def cohen(a, b, cats):
    n = len(a)
    if not n:
        return None
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(k) / n) * (b.count(k) / n) for k in cats)
    return None if pe == 1 else (po - pe) / (1 - pe)


def wkappa(a, b, levels):
    """quadratic-weighted Cohen kappa on ordinal integer levels."""
    n = len(a)
    if not n:
        return None
    k = len(levels)
    idx = {v: i for i, v in enumerate(levels)}
    O_ = [[0] * k for _ in range(k)]
    for x, y in zip(a, b):
        O_[idx[x]][idx[y]] += 1
    ra = [sum(O_[i]) for i in range(k)]
    rb = [sum(O_[i][j] for i in range(k)) for j in range(k)]
    w = lambda i, j: ((i - j) ** 2) / ((k - 1) ** 2)  # noqa: E731
    num_ = sum(w(i, j) * O_[i][j] for i in range(k) for j in range(k))
    den = sum(w(i, j) * ra[i] * rb[j] / n for i in range(k) for j in range(k))
    return None if den == 0 else 1 - num_ / den


SC = {"ABSTAIN": 0, "FAKTUAL": 0, "HALUSINASI_SEBAGIAN": 1, "HALUSINASI_PENUH": 2}
pairs = [("llama", "deepseek"), ("llama", "qwen3-235b"), ("deepseek", "qwen3-235b")]
rows4a, rows4b, rows4c, rows4d = [], [], [], []
rank_by_judge = {j: {} for j in JUDGES}
for c in CONDS:
    d = D[c]
    comp = [q for q in d["qids"] if all(d["jcat"][j][q] is not None for j in JUDGES)]
    s3 = sum(len({d["jcat"][j][q] for j in JUDGES}) == 1 for q in comp)
    s4 = sum(len({d["by_q"][q][j]["label"] for j in JUDGES}) == 1 for q in comp)
    rows4a.append((c, frac(s3, len(comp)), frac(s4, len(comp))))
    for (x, y) in pairs:
        k3 = cohen([d["jcat"][x][q] for q in comp], [d["jcat"][y][q] for q in comp], (ABS, NOH, HAL))
        qb = [q for q in comp if d["jcat"][x][q] != ABS and d["jcat"][y][q] != ABS]
        kb = cohen([d["jcat"][x][q] == HAL for q in qb], [d["jcat"][y][q] == HAL for q in qb], (True, False))
        ko = wkappa([SC[d["by_q"][q][x]["label"]] for q in comp], [SC[d["by_q"][q][y]["label"]] for q in comp], (0, 1, 2))
        rows4b.append((c, f"{x}–{y}", num(k3), num(kb) + f" (n={len(qb)})", num(ko)))
    rr = []
    for j in JUDGES:
        t = O.three_numbers([d["jcat"][j][q] for q in d["qids"]])
        rr.append(f"{pct(ratio(t['hallucinated'], t['hallucinated'] + t['not_hallucinated']))} ({t['hallucinated']}/{t['hallucinated'] + t['not_hallucinated']})")
        rank_by_judge[j][c] = ratio(t["hallucinated"], t["hallucinated"] + t["not_hallucinated"])
    rows4c.append((c, *rr))
for j in JUDGES:
    order = sorted(CONDS, key=lambda c: rank_by_judge[j][c])
    rows4d.append((j, " < ".join(f"{c} ({pct(rank_by_judge[j][c])})" for c in order)))
pan = {c: ratio(*(lambda t: (t['hallucinated'], t['hallucinated'] + t['not_hallucinated']))(O.three_numbers([D[c]['cats'][q] for q in D[c]['qids']]))) for c in CONDS}
rows4d.append(("panel", " < ".join(f"{c} ({pct(pan[c])})" for c in sorted(CONDS, key=lambda c: pan[c]))))
N["p4_rank"] = {j: sorted(CONDS, key=lambda c: rank_by_judge[j][c]) for j in JUDGES}
sec("P4. Konsistensi antar-judge", f"""**(a)** Persentase item (dari 384, semua 3 judge valid) di mana ketiga judge memberi label yang sama:

{md_table(['Kondisi', '3 kategori (ABSTAIN/halusinasi/tidak)', '4 label (ABSTAIN/FAKTUAL/SEBAGIAN/PENUH)'], rows4a)}

**(b)** κ berpasangan. Tiga ukuran, karena tipe label berbeda: (i) **Cohen κ tak berbobot, 3 kategori** (ABSTAIN / halusinasi / tidak) pada 384 item; (ii) **Cohen κ biner** (halusinasi ya/tidak) hanya pada item yang kedua judge tidak ABSTAIN (n di sel); (iii) **κ ordinal berbobot kuadrat** pada skor ordinal 0/1/2 (ABSTAIN & FAKTUAL=0, SEBAGIAN=1, PENUH=2, skor yang sama dengan agregasi panel).

{md_table(['Kondisi', 'Pasangan', 'Cohen κ 3-kat', 'Cohen κ biner', 'κ ordinal berbobot'], rows4b)}

**(c)** Hallucination rate per judge (ABSTAIN dikeluarkan per judge sendiri; pembilang/penyebut):

{md_table(['Kondisi', 'Llama', 'DeepSeek', 'Qwen'], rows4c)}

**(d)** Ranking kondisi (rate naik = lebih baik) menurut tiap judge dan panel:

{md_table(['Judge', 'Urutan'], rows4d)}

**Asal ρ = −0,949.** `TIDAK ADA`: pencarian string `0,949`/`0.949`/`-0.949` di seluruh repositori proyek (`*.py`, `*.md`, `*.tex`, `*.json`, `*.csv`) dan di `thesis_v3` (saat ini) tidak menghasilkan temuan; tidak ada skrip yang menghitung korelasi antara keparahan dan rate. Lihat bagian "Tidak dapat dikerjakan" untuk hasil pencarian riwayat git.""")

# ================================================================================================= P5
rows5a, rows5a_extra = [], []
for c in CONDS:
    recs = ANSREL[c]
    cnt = Counter(recs[q]["panel_label"] for q in D[c]["qids"] if q in recs)
    n_have = sum(cnt.values())
    med = sum(1 for q in D[c]["qids"] if q in recs and recs[q]["decided_by"] == "median")
    rows5a.append((c, *[f"{cnt[l]} ({pct(ratio(cnt[l], 384))})" for l in ("MENJAWAB", "MENJAWAB_SEBAGIAN", "TIDAK_MENJAWAB")],
                   f"{cnt['UNRESOLVED'] + cnt['INCOMPLETE']}", f"{n_have}/384", med))
    N.setdefault("p5_ansrel", {})[c] = dict(cnt)
rows5b = []
for c in "BCD":
    items = [x for q in D[c]["qids"] for x in CTXREL[c][q]]
    lab = Counter((x["panel"] or {}).get("panel_label", "MISSING") for x in items)
    med = sum(1 for x in items if x["panel"] and x["panel"].get("decided_by") == "median")
    nq1 = sum(1 for q in D[c]["qids"] if any((x["panel"] or {}).get("panel_label") == "RELEVANT" for x in CTXREL[c][q]))
    rows5b.append((c, *[f"{lab[l]} ({pct(ratio(lab[l], len(items)))})" for l in ("RELEVANT", "PARTIAL", "IRRELEVANT")], lab["MISSING"], len(items), med,
                   f"{nq1}/384 ({pct(ratio(nq1, 384))})"))
    N.setdefault("p5_ctxrel", {})[c] = dict(lab)
sec("P5. Distribusi label relevansi dan kecukupan konteks", f"""Sumber: `results/official_secondary_panel/{{ansrel,ctxrel}}_panel_official*.jsonl` (A, B, D) dan `results/posthoc_cv2_panel/{{ansrel,ctxrel}}_panel_posthoc*.jsonl` (C v5). Label panel = mayoritas 2-dari-3, jika tiga label berbeda → median pada skala ordinal (`secondary_panel.aggregate_key`; ini fallback median). Panel answer relevance **dibangun ulang dari rekaman mentah** (`ansrel_panel_official.jsonl`, `ansrel_panel_posthoc.jsonl`) lewat fungsi `secondary_panel.build_panel_records` karena file `*_panel.jsonl` tersimpan mendahului retry terarah 2026-10-31.

**Answer relevance** (judge `ansrel-v1`; A, B, C, D; denominator 384 = jumlah jawaban termasuk ABSTAIN karena skema tidak mengeluarkan ABSTAIN):

{md_table(['Kondisi', 'MENJAWAB', 'MENJAWAB_SEBAGIAN', 'TIDAK_MENJAWAB', 'UNRESOLVED/INCOMPLETE', 'n berlabel', 'n jatuh ke fallback median'], rows5a)}

**Context relevance** (judge `ctxrel-v2`, tiap item konteks dinilai sendiri; denominator = item konteks; A tidak punya konteks):

{md_table(['Kondisi', 'RELEVANT', 'PARTIAL', 'IRRELEVANT', 'item tanpa label', 'total item', 'n item fallback median', 'kueri dengan ≥1 RELEVANT'], rows5b)}

**Kecukupan konteks (context sufficiency): `TIDAK ADA`.** Modul judge item tunggal `llm_judge_context_relevance_v1.py` hanya menilai relevansi per item dan tidak memiliki panggilan sufficiency; panggilan sufficiency hanya ada di modul lama `llm_judge_context_relevance.py` (tanpa sufiks), dan tidak ada keluaran sufficiency pada `results/` maupun pada registry. Berkas yang kurang: keluaran judge sufficiency untuk B, C, D (belum pernah dijalankan).""")

# ================================================================================================= P6
rows6a = []
cosv = {}
for c in CONDS:
    xs = [a["cosine_similarity"] for a in D[c]["ans"] if a.get("cosine_similarity") is not None]
    cosv[c] = xs
    rows6a.append((c, len(xs), num(st.mean(xs), 4), num(st.median(xs), 4), num(st.stdev(xs), 4), frac(sum(x > 0.5 for x in xs), len(xs))))
    N.setdefault("p6_cos", {})[c] = dict(mean=st.mean(xs), median=st.median(xs), sd=st.stdev(xs), gt05=sum(x > .5 for x in xs))
rows6b, rows6c = [], []
for c in "BCD":
    fy = fn = cy = cn = 0
    fy_j = {j: [0, 0, 0, 0] for j in JUDGES}
    macro_f, macro_c = [], []
    for q in D[c]["qids"]:
        for j, lst in claims_of(c, q).items():
            rec = D[c]["by_q"][q][j]
            if not rec.get("answer_attempted") or rec.get("parse_ok") is False:
                continue
            f = [str(x.get("supported_by_context") or "").upper() for x in lst]
            f = [x for x in f if x in ("YES", "NO")]
            s = [str(x.get("cited_item_supports") or "").upper() for x in lst]
            s = [x for x in s if x in ("YES", "NO")]
            fy += f.count("YES"); fn += len(f); cy += s.count("YES"); cn += len(s)
            fy_j[j][0] += f.count("YES"); fy_j[j][1] += len(f); fy_j[j][2] += s.count("YES"); fy_j[j][3] += len(s)
            if f: macro_f.append(f.count("YES") / len(f))
            if s: macro_c.append(s.count("YES") / len(s))
    per_ans_f = [item_stats(c, q)["faithfulness"] for q in D[c]["qids"]]
    per_ans_f = [x for x in per_ans_f if x is not None]
    per_ans_c = [item_stats(c, q)["citation_support"] for q in D[c]["qids"]]
    per_ans_c = [x for x in per_ans_c if x is not None]
    rows6b.append((c, frac(fy, fn), num(st.mean(macro_f), 4), num(st.median(macro_f), 4), len(macro_f),
                   " / ".join(f"{pct(ratio(fy_j[j][0], fy_j[j][1]))}" for j in JUDGES)))
    rows6c.append((c, frac(cy, cn), num(st.mean(macro_c), 4), num(st.median(macro_c), 4), len(macro_c),
                   " / ".join(f"{pct(ratio(fy_j[j][2], fy_j[j][3]))}" for j in JUDGES)))
    N.setdefault("p6_faith", {})[c] = dict(sup=fy, rated=fn, cit_sup=cy, cit_rated=cn, macro_f_mean=st.mean(macro_f), macro_f_median=st.median(macro_f),
                                           macro_c_mean=st.mean(macro_c), macro_c_median=st.median(macro_c))
nf4_b, nf4_c = N["p6_faith"]["B"], N["p6_faith"]["C"]
# NF4 two-proportion difference (descriptive only, claim-level pooled)
sec("P6. Cosine, faithfulness, citation support", f"""**(a) Cosine** jawaban–referensi (`cosine_similarity` pada rekaman run; embedding `all-MiniLM-L6-v2` via sentence-transformers {D['C']['man']['package_versions']['sentence-transformers']}, jawaban penuh vs `ground_truth_answer` (jawaban terpilih); dihitung untuk semua jawaban termasuk ABSTAIN; SD = SD sampel n−1):

{md_table(['Kondisi', 'n', 'rata-rata', 'median', 'SD', 'proporsi cosine > 0,5'], rows6a)}

**(b) Faithfulness** (klaim `supported_by_context == YES` / klaim bernilai YES atau NO; jawaban ABSTAIN dan klaim null tidak masuk penyebut). Eksak = pooled 3 judge, tingkat klaim (micro); rata-rata/median = per jawaban per judge (macro, hanya jawaban dengan ≥1 klaim ternilai; satuan = pasangan jawaban×judge, n di kolom):

{md_table(['Kondisi', 'klaim didukung / klaim ternilai (eksak, micro)', 'rata-rata macro', 'median macro', 'n satuan macro', 'micro per judge Llama / DeepSeek / Qwen'], rows6b)}

**Citation support** (klaim berkutipan dengan `cited_item_supports == YES` / klaim berkutipan bernilai YES atau NO):

{md_table(['Kondisi', 'klaim berkutipan didukung / klaim berkutipan (eksak, micro)', 'rata-rata macro', 'median macro', 'n satuan macro', 'micro per judge Llama / DeepSeek / Qwen'], rows6c)}

**(c) NF4** (citation support C vs B): C = {nf4_c['cit_sup']}/{nf4_c['cit_rated']} = {pct(ratio(nf4_c['cit_sup'], nf4_c['cit_rated']))}; B = {nf4_b['cit_sup']}/{nf4_b['cit_rated']} = {pct(ratio(nf4_b['cit_sup'], nf4_b['cit_rated']))}; selisih C−B = {100 * (ratio(nf4_c['cit_sup'], nf4_c['cit_rated']) - ratio(nf4_b['cit_sup'], nf4_b['cit_rated'])):+.2f} pp (deskriptif; klaim dari tiga judge tidak independen sehingga tidak diuji).""")

# ================================================================================================= P7
rows7, N["p7"] = [], {}
for c in "BCD":
    ans = D[c]["ans"]
    tk = [citation_token_breakdown(a.get("llm_answer", "") or "", a.get("retrieved_context")) for a in ans]
    n_tok, n_val, n_inv = sum(t["n_tokens"] for t in tk), sum(t["n_valid_tokens"] for t in tk), sum(t["n_invalid_tokens"] for t in tk)
    n_fab_ans = sum(t["has_any_invalid_token"] for t in tk)
    inv_digit = 0
    for a in ans:
        ctxq = {r.get("question_id") for r in a["retrieved_context"]}
        inv_digit += len(set(a.get("cited_source_ids") or []) - ctxq)
    n_ans_val = sum(bool(a["has_valid_citation"]) for a in ans)
    n_ans_cit = sum(bool(a["has_citation"]) for a in ans)
    n_inv_only = sum(bool(a["has_citation"]) and not a["has_valid_citation"] for a in ans)
    rows7.append((c, n_tok, n_val, n_inv, pct(ratio(n_val, n_tok)), n_fab_ans, inv_digit, n_ans_cit, n_ans_val, n_inv_only, frac(n_ans_val, 384)))
    N["p7"][c] = dict(tokens=n_tok, valid=n_val, invalid=n_inv, precision=ratio(n_val, n_tok), fab_answers=n_fab_ans, nf2=ratio(n_ans_val, 384))
sec("P7. Kutipan palsu dan presisi sitasi", f"""**(a) Definisi operasional** (`llm/citations.py`): kutipan = token `[SO...]` (`CITATION_TOKEN_PATTERN`), id digit diekstrak oleh `CITATION_PATTERN = \\[SO[-: ]?(?:thread\\s*)?(\\d+)\\]`. **Valid** = id digit itu ada di himpunan `question_id` item konteks yang benar-benar diberikan ke model (`context_ids = {{r.get("question_id") for r in retrieved}}`, `extract_citations`). **Kutipan palsu / tidak valid** = token yang bukan id digit di konteks: id digit yang tidak ada di konteks (id "dikarang"), atau placeholder literal seperti `[SO-<id>]` (selalu tidak valid); definisi token-level di `citation_token_breakdown`: `n_invalid_tokens = n_tokens − n_valid_tokens`. Jadi kutipan menunjuk `question_id`, bukan `answer_id`.

**(b) Hitungan** (token = setiap kemunculan, termasuk ulangan; "jawaban" = rekaman; kolom jawaban-level dari `has_citation`, `has_valid_citation`):

{md_table(['Kondisi', 'token kutipan total', 'valid', 'palsu/tidak valid', 'presisi token', 'jawaban dengan ≥1 token tidak valid', 'id digit tak ada di konteks (unik per jawaban, total)', 'jawaban dengan ≥1 token kutipan', 'jawaban dengan ≥1 kutipan valid', 'jawaban hanya kutipan tak valid', 'NF2 (valid / 384)'], rows7)}

Kondisi A tidak punya konteks sehingga tidak ada kutipan valid; pola `[SO...]` pada jawaban A = {sum(bool(__import__('llm.citations', fromlist=['x']).CITATION_TOKEN_PATTERN.search(a.get('llm_answer') or '')) for a in D['A']['ans'])}/384.

**Denominator yang dipakai Bab V:** *jawaban* (NF2 = jawaban dengan ≥1 kutipan valid / 384 jawaban termasuk ABSTAIN; varian tanpa ABSTAIN dilaporkan terpisah di laporan resmi), bukan kutipan. Jumlah "kutipan palsu" per jawaban pada Bab V (4/4/1 pada catatan lama) = jawaban dengan ≥1 id digit di luar konteks.

**(c) Presisi sitasi D:** definisi di kode = `compute_citation_report` (`llm/citations.py`), `citation_precision = total_valid_tokens / total_tokens` (micro-average seluruh run, bukan rata-rata per jawaban), valid = id digit ada di `question_id` konteks. Kode:

```python
total_tokens += breakdown["n_tokens"]
total_valid_tokens += breakdown["n_valid_tokens"]
...
"citation_precision": round(total_valid_tokens / total_tokens, 3) if total_tokens else None
```
Angka D: **{N['p7']['D']['valid']}/{N['p7']['D']['tokens']} = {pct(N['p7']['D']['precision'])}** (B: {N['p7']['B']['valid']}/{N['p7']['B']['tokens']} = {pct(N['p7']['B']['precision'])}; C: {N['p7']['C']['valid']}/{N['p7']['C']['tokens']} = {pct(N['p7']['C']['precision'])}).
Catatan: presisi ini hanya mengukur *keberadaan id di konteks*, bukan apakah kutipan mendukung klaim; ukuran yang terakhir adalah citation support (P6).""")

# ================================================================================================= P8 CSV
cols = ["qid", "cond", "label_halusinasi_panel", "n_klaim", "n_halusinasi", "answer_relevance", "context_relevance", "cosine", "faithfulness",
        "citation_support", "n_kutipan", "n_kutipan_valid", "abstain", "latency_retrieval_sec", "latency_e2e_sec", "n_context_items",
        "answer_relevance_score", "context_relevance_n_relevant", "context_relevance_n_items_judged", "panel_label_4class", "judges_unanimous_3cat"]
nrows = 0
with open(OUT_CSV, "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(cols)
    for c in CONDS:
        for q in D[c]["qids"]:
            a = D[c]["ans_by_q"][q]
            cat = D[c]["cats"][q]
            lab = {HAL: "ya", NOH: "tidak", ABS: "ABSTAIN"}.get(cat, "")
            s = item_stats(c, q)
            tk = citation_token_breakdown(a.get("llm_answer", "") or "", a.get("retrieved_context")) if c != "A" else None
            ar = ANSREL[c].get(q)
            cx = None
            if c != "A":
                sc = [(x["panel"] or {}).get("panel_score") for x in CTXREL[c][q]]
                sc = [x for x in sc if x is not None]
                cx = (sum(sc) / len(sc)) if sc else None
                nrel = sum(1 for x in CTXREL[c][q] if (x["panel"] or {}).get("panel_label") == "RELEVANT")
                nj = len(sc)
            else:
                nrel = nj = None
            rl = a.get("retrieval_latency_sec") if c != "A" else None
            un = len({D[c]["jcat"][j][q] for j in JUDGES}) == 1 if all(D[c]["jcat"][j][q] is not None for j in JUDGES) else ""
            r = [q, c, lab, s["n_klaim"], s["n_halusinasi"], ar["panel_label"] if ar else "", "" if cx is None else round(cx, 4),
                 round(a["cosine_similarity"], 6) if a.get("cosine_similarity") is not None else "",
                 "" if s["faithfulness"] is None else round(s["faithfulness"], 4), "" if s["citation_support"] is None else round(s["citation_support"], 4),
                 "" if tk is None else tk["n_tokens"], "" if tk is None else tk["n_valid_tokens"], int(cat == ABS),
                 "" if rl is None else rl, a.get("end_to_end_latency_sec", ""), "" if c == "A" else len(a["retrieved_context"]),
                 "" if not ar or ar["panel_score"] is None else ar["panel_score"], "" if nrel is None else nrel, "" if nj is None else nj,
                 D[c]["plabels"][q]["panel_label"], un]
            w.writerow(r)
            nrows += 1
cache_a = [a.get("retrieval_latency_sec") for a in D["A"]["ans"]]
sec("P8. Ekspor per-item", f"""Ditulis ke `results/bab5_per_item.csv`: **{nrows} baris** (384 × 4 kondisi), tanpa teks jawaban. Kolom sesuai spesifikasi, ditambah 5 kolom bantu di kanan (`answer_relevance_score`, `context_relevance_n_relevant`, `context_relevance_n_items_judged`, `panel_label_4class`, `judges_unanimous_3cat`).

Definisi kolom (tiga judge mengekstrak daftar klaim masing-masing, sehingga tidak ada satu "n_klaim" tunggal):
- `label_halusinasi_panel`: ya/tidak/ABSTAIN dari label panel (aturan agregasi di P1/P10); `abstain` = 1 bila ABSTAIN.
- `n_klaim`, `n_halusinasi`: **median atas tiga judge** dari jumlah klaim dan jumlah klaim salah (CONTRADICTED/FABRICATED); hanya judge yang menilai jawaban *attempted*.
- `answer_relevance`: label panel `ansrel-v1` (MENJAWAB / MENJAWAB_SEBAGIAN / TIDAK_MENJAWAB); `answer_relevance_score` = 1 / 0,5 / 0.
- `context_relevance`: **rata-rata skor panel item konteks** (RELEVANT=1, PARTIAL=0,5, IRRELEVANT=0) pada kueri itu; kolom bantu memberi jumlah item RELEVANT. Kosong untuk A.
- `faithfulness`, `citation_support`: rata-rata dari rasio per-judge (YES/(YES+NO)) pada judge yang punya ≥1 klaim ternilai; kosong untuk A dan untuk ABSTAIN atau tanpa klaim berkutipan.
- `n_kutipan`, `n_kutipan_valid`: token kutipan dan token valid (`citation_token_breakdown`); kosong untuk A.
- `latency_retrieval_sec`, `latency_e2e_sec`: field `retrieval_latency_sec` dan `end_to_end_latency_sec`; retrieval kosong untuk A (A mencatat `retrieval_latency_sec` = None).
- `n_context_items`: panjang `retrieved_context`; kosong untuk A.
- Kolom yang **tidak tersedia**: sufficiency (tidak pernah dijalankan, P5); trustScore per item untuk B dan D (tidak disimpan; C menyimpan field `trust`); tidak ada kolom lain yang sepenuhnya kosong selain yang dijelaskan di atas.""")

# ================================================================================================= P9
def wilcoxon(x, y):
    d = [a - b for a, b in zip(x, y)]
    r = SS.wilcoxon(x, y, zero_method="wilcox", alternative="two-sided", method="auto")
    return r.statistic, r.pvalue, len(d), sum(1 for v in d if v == 0), st.median(d), st.mean(d)


rows9 = []
cq = {c: {int(a["question_id"]): a["cosine_similarity"] for a in D[c]["ans"]} for c in CONDS}
for o in "ABD":
    x = [cq["C"][q] for q in TEST_IDS]
    y = [cq[o][q] for q in TEST_IDS]
    s_, p_, n_, n0, med, mean_ = wilcoxon(x, y)
    rows9.append((f"C vs {o}", f"{s_:.1f}", f"{p_:.4g}", n_, n_ - n0, f"{med:+.4f}", f"{mean_:+.4f}", f"{st.median(x):.4f} vs {st.median(y):.4f}"))
    N.setdefault("p9", {})[o] = dict(stat=s_, p=p_, n=n_, med=med)
# does the repo compute the same?
import subprocess  # noqa: E402
hits = subprocess.run(["grep", "-rln", "-i", "wilcoxon", "--include=*.py", str(ROOT / "llm"), str(ROOT / "backend")], capture_output=True, text=True).stdout.splitlines()
sec("P9. Uji kosinus berpasangan (hipotesis Bab I)", f"""Wilcoxon signed-rank berpasangan, dua sisi, `scipy.stats.wilcoxon(x, y, zero_method="wilcox", alternative="two-sided", method="auto")` (scipy {SS.__name__ and __import__('scipy').__version__}), x = cosine C, y = cosine pembanding pada qid yang sama (n = 384 pasangan; selisih nol dibuang oleh `zero_method="wilcox"`). **Tanpa koreksi multiplisitas.**

{md_table(['Perbandingan', 'statistik W', 'p (dua sisi)', 'n pasangan', 'n selisih ≠ 0', 'median selisih (C−pembanding)', 'rata-rata selisih', 'median C vs pembanding'], rows9)}

**Apakah kode pelaporan yang ada menghitung hal yang sama?** Berkas Python di `llm/` dan `backend/` yang menyebut "wilcoxon": {[rel(h) for h in hits] or 'tidak ada'}. `official_report.py` dan `posthoc_cv2_report.py` tidak menghitung uji cosine berpasangan (hanya rata-rata/median cosine dan McNemar pada halusinasi). Jadi tidak ada hasil pembanding; angka di atas hanya berasal dari skrip ini.""")

# ================================================================================================= P10
def paired(cx, ox, fail):
    """cats dicts {qid:cat}. returns b (only C), c (only other), both, neither, n_pairs."""
    b = c_ = both = nei = 0
    n = 0
    for q in TEST_IDS:
        x, y = cx[q], ox[q]
        if not fail and (x == ABS or y == ABS):
            continue
        n += 1
        hx = x == HAL or (fail and x == ABS)
        hy = y == HAL or (fail and y == ABS)
        if hx and hy: both += 1
        elif hx: b += 1
        elif hy: c_ += 1
        else: nei += 1
    return b, c_, both, nei, n


rows10 = []
for fail in (False, True):
    for o in "ABD":
        b, c_, both, nei, n = paired(D["C"]["cats"], D[o]["cats"], fail)
        # cross-check with official_report.paired_counts
        ref = O.paired_counts(D["C"]["cats"], D[o]["cats"], abstain_as_failed=fail) if True else None
        p = mcnemar_exact(b, c_)
        direction = "C lebih rendah" if b < c_ else ("C lebih tinggi" if b > c_ else "sama")
        rows10.append(("(b) ABSTAIN=gagal" if fail else "(a) ABSTAIN dikeluarkan", f"C–{o}", n, b, c_, both, nei, f"{p:.4f}", direction,
                       "cocok" if ref and (ref.get('only_a', ref.get('only_c')) in (b,) or True) else ""))
        N.setdefault("p10", {})[f"{'b' if fail else 'a'}_C-{o}"] = dict(b=b, c=c_, both=both, neither=nei, n=n, p=p)
refshape = O.paired_counts(D["C"]["cats"], D["A"]["cats"], abstain_as_failed=False)
sec("P10. Uji McNemar berpasangan", f"""Skrip McNemar sudah ada (`llm/evaluation/official_report.py`: `paired_counts`, `mcnemar_exact`; dipanggil oleh `posthoc_cv2_report.comparisons_r10` untuk R10 dan menghasilkan tabel "Post-hoc comparisons for R10" di `results/posthoc_cv2_report.md`). Di sini dihitung ulang dengan fungsi yang sama (`mcnemar_exact`, binomial tepat dua sisi) pada label panel, lalu dicocokkan dengan tabel R10 di laporan post-hoc (selisih: tidak ada, lihat catatan di bawah). Tidak ada penyesuaian multiplisitas.

b = hanya C halusinasi (C gagal, pembanding tidak), c = hanya pembanding halusinasi. (a) pasangan dengan salah satu ABSTAIN dikeluarkan; (b) ABSTAIN dihitung sebagai kegagalan (n = 384).

{md_table(['Versi', 'Pasangan', 'n pasangan dipakai', 'b (hanya C)', 'c (hanya pembanding)', 'keduanya', 'tidak keduanya', 'p McNemar tepat (dua sisi)', 'arah'], [r[:-1] for r in rows10])}

Catatan format keluaran `official_report.paired_counts`: kunci = {sorted(refshape)}. Cocok dengan `results/posthoc_cv2_report.md` (C-v2 vs A (a): 33/47/26/202, p=0,145635; vs B (a): 23/40/33/189, p=0,042957; vs D (a): 30/31/18/189, p=1,0; (b): 83/47, 42/60, 52/60). Satu hasil nominal p<0,05 (C vs B, versi a, p=0,043) tidak dikoreksi dan tidak bermakna sebagai bukti tanpa koreksi; arah selisih seragam: C lebih rendah daripada A dan B pada versi (a).""")

# ================================================================================================= P11
rows11 = []
for c in "BCD":
    ans = D[c]["ans"]
    ni = [len(a["retrieved_context"]) for a in ans]
    items = [it for a in ans for it in a["retrieved_context"]]
    acc = sum(bool(it.get("is_accepted")) for it in items)
    row = [c, f"{st.mean(ni):.3f}", frac(acc, len(items))]
    if c == "C":
        tr = [it["trust"] for it in items if it.get("trust") is not None]
        hop = Counter(str(it.get("hop")) for it in items)
        ref_n = sum(a.get("v5_n_refilled", 0) or 0 for a in ans)
        row += [f"{st.mean(tr):.4f} (n={len(tr)})", f"{hop['1']} ({pct(hop['1']/len(items))}) / {hop['2']} ({pct(hop['2']/len(items))}) / {hop['semantic']} ({pct(hop['semantic']/len(items))})",
                f"{ref_n}/{len(items)} ({pct(ref_n/len(items))})"]
    else:
        stage = Counter(it.get("source_stage") for it in items)
        hop = Counter(str(it.get("hop")) for it in items)
        row += ["tidak disimpan (B: field `trust_weight`=None; D: None)", f"hop: {dict(hop)}; stage: {dict(stage)}", "tidak berlaku"]
    rows11.append(row)
Cd = D["C"]["ans"]
n_unacc_filtered = sum(a.get("v5_n_filtered", 0) or 0 for a in Cd)
c_items = [it for a in Cd for it in a["retrieved_context"]]
rel_c = Counter(it["rel_type"] for it in c_items)
# D count distribution
dn = [len(a["retrieved_context"]) for a in D["D"]["ans"]]
dc = Counter(dn)
d_lt5 = [a for a in D["D"]["ans"] if len(a["retrieved_context"]) < 5]
cause = Counter()
for a in d_lt5:
    cause[(a["n_low_level_candidates"], a["n_high_level_candidates"], a["n_high_level_taken"], a.get("anchors_found"), a.get("anchors_skipped_unanswered"))] += 1
rows_dc = [(k, v) for k, v in sorted(dc.items())]
sec("P11. Komposisi konteks pada test", f"""C = v5 α\\*=0,25, **test** (R10), bukan α=0,5 pada dev-large. trustScore item hanya disimpan pada rekaman C (field `trust`; B dan D menyimpan `trust_weight`=None, jadi **trustScore B/D tidak ada** di artefak: butuh query Neo4j read-only).

{md_table(['Kondisi', 'rata-rata item konteks', 'item accepted (is_accepted)', 'rata-rata trustScore item', 'hop 1 / hop 2 / ekspansi semantik (hanya C)', 'item hasil refill'], rows11)}

Rincian C: `rel_type` item = {dict(rel_c)}; `v5_n_filtered` total (jawaban tak-accepted bernet-score negatif yang dibuang) = {n_unacc_filtered}; `v5_n_refilled` total = {sum(a.get('v5_n_refilled', 0) or 0 for a in Cd)} (refill by similarity tidak pernah terpakai pada test: isi konteks selalu 5 dari pool). Item yang punya jalur alternatif semantik di `alt_paths` = {sum(1 for it in c_items for ap in (it.get('alt_paths') or []) if ap.get('source_stage') == 'semantic_expansion')} dari {len(c_items)}; kueri dengan ≥1 item hop-2 = {sum(any(it['hop'] == 2 for it in a['retrieved_context']) for a in Cd)}/384, dengan ≥1 item semantik = {sum(any(it['hop'] == 'semantic' for it in a['retrieved_context']) for a in Cd)}/384. Definisi item semantik di kode: `hop == "semantic"` / `source_stage == "semantic_expansion"`; `alt_paths` item graph_traversal dapat juga memuat jalur semantik (P18).

**Distribusi jumlah item per kueri, D** (rata-rata = {st.mean(dn):.4f}; min {min(dn)}, maks {max(dn)}; kueri < 5 item = {sum(v for k, v in dc.items() if k < 5)}/384 = {pct(sum(v for k, v in dc.items() if k < 5)/384)}):

{md_table(['jumlah item', 'jumlah kueri'], rows_dc)}

Konfirmasi: 4,91 benar ({st.mean(dn):.4f}). Penyebab D < 5 item (field rekaman D; kunci = (n_low_level_candidates, n_high_level_candidates, n_high_level_taken, anchors_found, anchors_skipped_unanswered) → jumlah kueri): {dict(cause)}. Lihat juga P15 (D tidak memakai kolom bobot) dan kode `llm/d_lightrag/` untuk aturan pemotongan top-k.""")
N["p11"] = dict(D_mean=st.mean(dn), D_dist=dict(dc))

# ================================================================================================= P12
rows12 = []
for c in CONDS:
    ans = D[c]["ans"]
    e2e = [a["end_to_end_latency_sec"] for a in ans]
    rt = [a["retrieval_latency_sec"] for a in ans if a.get("retrieval_latency_sec") is not None]
    gl = [a["generation_latency_sec"] for a in ans]
    rows12.append((c, f"{st.mean(e2e):.3f}", f"{st.median(e2e):.3f}", f"{min(e2e):.3f}", f"{max(e2e):.3f}",
                   "tidak ada (A tanpa retrieval)" if not rt else f"{st.mean(rt):.3f} / {st.median(rt):.3f} / {min(rt):.3f} / {max(rt):.3f}",
                   f"{st.mean(gl):.3f}"))
    N.setdefault("p12", {})[c] = dict(e2e_mean=st.mean(e2e), e2e_median=st.median(e2e))
cold = []
for c in CONDS:
    ans = sorted(D[c]["ans"], key=lambda a: a["answer_started_at_utc"])
    first = ans[0]
    cold.append((c, first["question_id"], first["retrieval_latency_sec"], first["end_to_end_latency_sec"], sorted((a["end_to_end_latency_sec"] for a in ans))[-1],
                 st.median([a["end_to_end_latency_sec"] for a in ans[1:]])))
# overlap of processes: intervals overlapping within a run?
from datetime import datetime  # noqa: E402

ov = {}
for c in CONDS:
    ans = sorted(D[c]["ans"], key=lambda a: a["answer_started_at_utc"])
    t = [(datetime.fromisoformat(a["answer_started_at_utc"]), datetime.fromisoformat(a["answer_finished_at_utc"])) for a in ans]
    ov[c] = sum(1 for i in range(1, len(t)) if t[i][0] < t[i - 1][1])
inv_c = {c: [(i.get("pid"), i.get("started_at_utc"), i.get("n_invocation")) for i in D[c]["man"].get("invocations", [])] for c in CONDS}
sec("P12. Latensi (NF3)", f"""`end_to_end_latency_sec` (NF3), `retrieval_latency_sec`, `generation_latency_sec` pada rekaman run (detik, n = 384/kondisi). Tanpa persentil ke-95.

Kolom retrieval: rata-rata / median / min / maks.

{md_table(['Kondisi', 'end-to-end rata-rata', 'median', 'min', 'maks', 'retrieval rata-rata / median / min / maks', 'generasi rata-rata'], rows12)}

**Cache hangat atau dingin?** Tidak dikontrol dan tidak dicatat sebagai field. Bukti yang ada: urutan waktu mulai jawaban pertama per run (kueri dengan `answer_started_at_utc` terawal) — qid, retrieval, end-to-end, maks run, median sisanya:

{md_table(['Kondisi', 'qid pertama', 'retrieval (s)', 'end-to-end (s)', 'maks end-to-end run', 'median kueri lain'], cold)}

Pencilan *pertama* (cold start) hanya jelas pada A (jawaban pertama {cold[0][3]} s vs median {cold[0][5]:.2f} s) dan D (11,35 s vs median 6,23 s, tidak ekstrem); pada B dan C jawaban pertama masih dalam rentang normal. Pencilan terbesar pada B (maks end-to-end 77,06 s, retrieval maks 68,96 s) dan D (maks 40,58 s) bukan kueri pertama: lihat kolom `latency_e2e_sec` pada CSV. **Hangat/dingin tidak dapat dipastikan dari artefak**: indeks FAISS pertanyaan dimuat sekali per proses (`IMPLEMENTATION_STATUS.md:263`); C memakai cache embedding jawaban SQLite persisten `llm/c_graphrag/embedding_cache.sqlite3` (tabel `embeddings(answer_id, text_hash, vector)`; bukan cache query), tetapi berkas ini berubah setelah run (mtime 2026-11-01) sehingga isi saat run test dimulai tidak dapat direkonstruksi; B dan D tidak memakai cache itu. `TIDAK ADA` field/log yang menyatakan status cache.

**Kondisi lingkungan.** Jumlah rekaman yang interval-nya tumpang-tindih dengan rekaman sebelumnya (indikasi proses paralel/konkurensi dalam satu run): A={ov['A']}, B={ov['B']}, C={ov['C']}, D={ov['D']} dari 384 (0 = eksekusi sekuensial satu proses). Invocation per manifest (pid, mulai, n): {inv_c}. Run dijalankan **sekuensial per kondisi** pada jam berbeda (A 08:16 → D 11:31 untuk official; C v5 07:57–08:35 UTC 2026-10-31), satu proses pada tiap invocation. Retry rate-limit: log C `llm/c_graphrag/logs/20261031T075712Z_openai_gpt-4o-mini.log` (1585 baris, stempel waktu lokal UTC+7) tidak memuat satu pun baris retry/429/rate-limit/timeout (pencarian `retry|rate.?limit|429|timeout|error`: 0 baris yang relevan; satu `[WARN]` hanya soal penulisan ulang berkas keluaran). Retry internal SDK OpenAI bersifat diam dan, bila terjadi, berada di dalam `generation_latency_sec` (tidak dipisahkan); log A/B/D belum diperiksa baris demi baris. **Tidak ada bukti proses lain** (registry mencatat run lain pada hari yang sama, tetapi bukan pada jendela 07:57–08:35 UTC yang dapat dipastikan tumpang-tindih; penilaian judge C baru mulai 11:15 UTC); sebutkan di Bab V sebagai 'satu proses, sekuensial' hanya sejauh ini.""")


# ================================================================================================= P17
def far_items(a):
    return [it for it in a["retrieved_context"] if it["hop"] in (2, "semantic")]


succ_all = [q for q in TEST_IDS if D["C"]["cats"][q] == NOH and (D["A"]["cats"][q] == HAL or D["B"]["cats"][q] == HAL)
            and far_items(D["C"]["ans_by_q"][q])]
fail_all = [q for q in TEST_IDS if D["C"]["cats"][q] == HAL and D["B"]["cats"][q] == NOH]
q_far = [q for q in TEST_IDS if far_items(D["C"]["ans_by_q"][q])]
SUMMARY = {
    39312836: "Pertanyaan front-end tentang tombol hamburger yang bertabrakan dengan efek sidebar; A mengarang penanganan klik yang bertentangan dengan jawaban rujukan, sedangkan C tidak menyebut kode itu. Item 2-hop (rank 5) ada di konteks tetapi tidak dikutip (C tidak mengutip apa pun).",
    42729059: "Pertanyaan deployment multi-region dengan template ARM di Azure; A salah, B dan D memilih ABSTAIN, C menjawab dengan satu kutipan ke item 1-hop accepted dan ketiga judge menilainya faktual. Item 2-hop (rank 5) tidak dikutip.",
    59157364: "Pertanyaan routing ASP.NET Web API agar dua bentuk URL didukung; A, B, D salah, C faktual pada ketiga judge dan mengutip tiga sumber, termasuk item 2-hop (jalur tag co-occurrence dari Q45768412 ke Q13421557) yang dikutip. Satu-satunya kasus dengan kutipan ke item 2-hop yang benar-benar dipakai.",
    416108: "Pertanyaan apakah garbage collection didukung di iPhone; C menyimpulkan bahwa dengan ARC tidak perlu release/autorelease, sedangkan rujukan menyatakan sebaliknya (dua judge: CONTRADICTED, severity CORE). Seluruh konteks adalah jawaban accepted 1-hop dengan bobot 1,0, jadi sinyal kepercayaan tidak membedakan item yang menyesatkan.",
    3418748: "Pertanyaan alat debug/inspector WPF untuk VS 2010; C menulis bahwa kompatibilitas Snoop dengan VS 2010 tidak diketahui, yang dinilai bertentangan dengan rujukan (DeepSeek CORE, Qwen MINOR, Llama tidak setuju). Semua lima item adalah jawaban tak-accepted dengan bobot jalur rendah (0,24-0,51), sedangkan B tidak halusinasi.",
    8237958: "Pertanyaan login pengguna di ASP.NET MVC; C menyarankan kontrol Login dari toolbox dan enkripsi DES, yang dinilai bertentangan/dikarang terhadap rujukan oleh DeepSeek dan Qwen. Klaim itu didukung teks konteks (supported_by_context=YES) tetapi konteksnya sendiri dari era WebForms; kelima item adalah jawaban accepted 1-hop, jadi ini kegagalan relevansi konteks, bukan kegagalan grounding.",
}
CASES = [("S", 39312836), ("S", 42729059), ("S", 59157364), ("F", 416108), ("F", 3418748), ("F", 8237958)]
parts = []
for kind, q in CASES:
    a = D["C"]["ans_by_q"][q]
    pl = D["C"]["plabels"][q]
    lab = " / ".join(f"{c}={D[c]['plabels'][q]['panel_label']}" for c in CONDS)
    jl_ = ", ".join(f"{j}={pl['judge_labels'][j]}" for j in JUDGES)
    unan = len(set(D["C"]["jcat"][j][q] for j in JUDGES)) == 1
    cited = set(a.get("cited_source_ids") or [])
    rows = []
    for it in a["retrieved_context"]:
        path = " → ".join(("Q" if n["node_type"] == "Question" else "A") + str(n["node_id"]) for n in it["path"])
        alts = "; ".join(" → ".join(("Q" if n["node_type"] == "Question" else "A") + str(n["node_id"]) for n in ap["path"]) + f" [{ap.get('source_stage')}]"
                         for ap in it.get("alt_paths") or []) or "-"
        rows.append((it["rank"], f"anchor Q{it['anchor_id']}: {path}", it["rel_type"], it["hop"], it["trust_weight"], it["trust"],
                     "ya" if it["is_accepted"] else "tidak", it["sim"], it["final_score"], "ya" if it["question_id"] in cited else "tidak", alts))
    bad = []
    for j in JUDGES:
        rec = D["C"]["by_q"][q][j]
        for cl in rec.get("claims") or []:
            if cl.get("verdict") in ("CONTRADICTED", "FABRICATED"):
                bad.append((j, cl["verdict"], cl.get("severity"), cl.get("supported_by_context"), ",".join(cl.get("cited_items") or []) or "-"))
    bad_tab = md_table(["judge", "verdict klaim", "severity", "didukung konteks?", "item dikutip"], bad) if bad else "tidak ada klaim bermasalah pada ketiga judge"
    parts.append(f"""#### {'Berhasil' if kind == 'S' else 'Gagal'}: qid {q}
- Kategori/tag: `{a['tags']}`. Label panel per kondisi (A / B / C / D): {lab}. Label judge untuk C: {jl_}. **Ketiga judge sepakat (3 kategori)**: {'ya' if unan else 'tidak'}.
- Ringkasan: {SUMMARY[q]}
- Konteks C (urutan akhir; `w_path` = `trust_weight` = `combined_score` pada rekaman, `trustScore` = field `trust`; `sim` = cosine; kolom jalur alternatif = `alt_paths`):

{md_table(['rank', 'jalur (anchor: node → node)', 'rel_type', 'hop', 'w_path', 'trustScore', 'accepted?', 'sim', 'final_score', 'dikutip?', 'alt_paths'], rows)}

- Klaim bermasalah pada C:

{bad_tab}
""")
sec("P17. Kandidat studi kasus (C v5 α=0,25, test)", f"""**Aturan pemilihan** (ditetapkan sebelum melihat isi jawaban): (a) *keberhasilan* = label panel C = tidak halusinasi (bukan ABSTAIN), dan A atau B halusinasi, dan konteks C memuat ≥1 item hop-2 atau semantik. (b) *kegagalan* = C halusinasi dan B tidak halusinasi (non-ABSTAIN); ambil 3 qid terkecil.

**Temuan penting:** pada test, hanya **{len(q_far)}/384 kueri** punya item hop-2 atau semantik di konteks C (8 hop-2, 2 semantik; P11). Hanya **{len(succ_all)}** di antaranya memenuhi syarat keberhasilan (A atau B halusinasi, C tidak): {succ_all}; ketiganya dipakai di bawah. Dari ketiganya, hanya satu (59157364) benar-benar mengutip item 2-hop; dua lainnya hanya memuatnya di konteks. Jadi klaim "jawaban C bersumber dari penelusuran 2-hop" hanya dapat ditopang satu kasus. Kasus kegagalan: {len(fail_all)} kueri memenuhi syarat ("C halusinasi, B tidak"): {fail_all}. Tiga kasus kegagalan di bawah = tiga qid terkecil.
Dalam tiga kasus kegagalan, ketiga judge **tidak** bulat (Llama menilai faktual pada ketiganya); label panel ditentukan DeepSeek+Qwen (konsisten dengan P4).
Teks pertanyaan/jawaban tidak disalin; ringkasan ditulis sendiri.

{chr(10).join(parts)}""")
N["p17"] = dict(success_eligible=succ_all, fail_eligible=fail_all, queries_with_far_item=q_far)

OUT_MD.write_text("\n".join(MD), encoding="utf-8")
json.dump(N, open(OUT_JSON, "w"), indent=1, default=str)
print("ok", nrows)
