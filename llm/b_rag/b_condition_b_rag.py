"""
b_condition_b_rag.py
=====================================
Fase 2 — Kondisi B (Conventional RAG) pada protokol evaluasi tiga-kondisi
penelitian: dense retrieval flat-chunk atas korpus komunitas Stack Overflow
(SORD) sebagai pembanding bagi Kondisi A (LLM murni) dan Kondisi C
(GraphRAG Framework berbobot).

METODOLOGI
------------------------------------------------------------
Sama seperti Kondisi A untuk bagian yang overlap (supaya perbandingan adil):
  - Kriteria inklusi/eksklusi pertanyaan evaluasi: identik Kondisi A
    (hanya pertanyaan dg accepted answer, <= TOKEN_LIMIT token).
  - Ukuran sampel evaluasi, seed, provider LLM: identik pola Kondisi A.
  - Model embedding utk similarity scoring akhir: SAMA (all-MiniLM-L6-v2)
    supaya cosine similarity Kondisi A vs B vs C bisa dibandingkan apple-
    to-apple.

Yang BARU dibanding Kondisi A (retrieval-augmented generation):
  1. Korpus retrieval (default --corpus kg_answers, reports/b_corpus_parity.md):
     SEMUA Answer node di Knowledge Graph yang sama dengan yang dijangkau
     Kondisi C (725.795 jawaban pada KG 2026-10-17), satu vektor per
     jawaban dengan teks "Q: <title pertanyaan induk>\nA: <body jawaban>"
     dipotong ke TOKEN_CHUNK_LIMIT token -- teks PERSIS yang dilihat C per
     kandidat (llm/common/text.py: answer_doc_text + truncate_doc_text).
     Di-index pakai FAISS IndexFlatIP (exact search) atas embedding
     all-MiniLM-L6-v2 ternormalisasi (= cosine similarity), tanpa graph,
     relasi, maupun trust -- itu yang membedakan B dari C.
     Neo4j HANYA dipakai offline sebagai sumber ekspor teks
     (build_kg_answer_index.py --stage export); saat runtime B membaca
     index FAISS + kg_answers.parquet (lookup teks via DuckDB) dan TIDAK
     PERNAH mengakses Neo4j.
     --corpus legacy_sample: korpus lama (sampel acak INDEX_POOL jawaban
     dari parquet, multi-chunk, query "Title\nBody") -- HANYA untuk
     reproduksi pilot lama.
  2. Retrieval top-k per pertanyaan evaluasi sebelum prompting. Teks query
     (korpus KG) = build_query_text(Title, Body) = f"{Title} {str(Body)[:1000]}"
     -- format PERSIS yang dipakai Kondisi C (embed_query) dan
     11_densify_embedding_similarity.py (title + " " + body[:1000]),
     di-encode satu teks per panggilan di CPU seperti embed_query() C.
  3. Prompt memakai struktur 4-turn chat dialog yang SAMA PERSIS dengan
     Kondisi A (system persona umum -> user persona dari tags -> assistant
     priming -> user pertanyaan+deskripsi), DITAMBAH konteks hasil
     retrieval disisipkan di turn user terakhir sebelum pertanyaan. LLM
     dipanggil via factory provider yang SAMA PERSIS dengan Kondisi A
     (get_llm_client).
  4. Index di-cache ke disk (INDEX_CACHE_DIR). Korpus KG: dibangun SEKALI
     oleh build_kg_answer_index.py (cache key kg_answers_v1_tok<N>_<model>_
     <hash daftar answer_id>). legacy_sample: dibangun saat run pertama,
     --rebuild-index untuk paksa rebuild.

KEPUTUSAN METODOLOGIS EKSPLISIT (didokumentasikan supaya bisa dipertanggung-
jawabkan di sidang / bab metodologi)
------------------------------------------------------------
  - Korpus retrieval = Title pertanyaan asal + Body jawaban (BUKAN body
    jawaban saja) -- jawaban SO seringkali ambigu tanpa konteks
    pertanyaannya, jadi title diikutsertakan ke setiap chunk supaya
    retrieval secara semantik lebih bermakna.
  - PENCEGAHAN DATA LEAKAGE (ketat, PER QUERY -- sama dengan Kondisi C):
    korpus KG memuat juga thread pertanyaan evaluasi, jadi exclusion
    dilakukan saat search: over-fetch top_k + |jawaban thread| + 5, buang
    hasil yang question_id-nya = pertanyaan yang sedang dijawab atau
    answer_id-nya milik thread itu (+ accepted answer), lalu potong ke
    top_k (llm/common/leakage.py, satu definisi utk B/C/D; jawaban thread
    diambil dari kg_answers.parquet, bukan Neo4j). Setiap hasil retrieval
    di-assert: retrieved ∩ exclusion set = ∅ (LeakageError bila tidak).
    (Korpus legacy_sample: exclusion global saat build seperti dulu, plus
    assert per query yang sama.)
  - Satu vektor per jawaban (korpus KG): dokumen dipotong ke
    TOKEN_CHUNK_LIMIT token (tiktoken cl100k_base) dengan fungsi yang SAMA
    dengan C, tanpa multi-chunk. (legacy_sample: multi-chunk berurutan
    tanpa overlap, seperti pilot lama.)
  - retrieved_context disimpan lengkap di output (bukan cuma teks final
    LLM) supaya nanti bisa dipakai utk metrik RAGAS (context precision/
    recall) di Bab VI tanpa perlu re-run retrieval.

INSTALL DEPENDENCY (tambahan dari Kondisi A)
-------------------
    pip install faiss-cpu
    # dependency lain (duckdb, tiktoken, pandas, python-dotenv,
    # sentence-transformers, + provider LLM) sama seperti Kondisi A.

SETUP .env (WAJIB)
----------------------------------------------------------------------------
    # Path data (relatif terhadap folder b_rag/, sejajar dg 00_datasource/)
    QUESTIONS_PARQUET=../00_datasource/merged/questions_raw_union.parquet
    ANSWERS_PARQUET=../00_datasource/merged/answers_raw_union.parquet
    OUTPUT_DIR=results
    # ^ Nama file JSONL otomatis: condition_b_{provider}_{safe_model}.jsonl
    #   (pola identik Kondisi A). Pakai --output untuk override manual.

    # Parameter sampel evaluasi -- SAMAKAN dengan Kondisi A supaya sample
    # pertanyaan yang dievaluasi identik (fair comparison). Kalau SEED sama
    # dan OVERSAMPLE_POOL/N_SAMPLE sama, sample_questions() akan reproduce
    # sample pertanyaan yang persis sama dengan Kondisi A.
    N_SAMPLE=384
    SEED=42
    OVERSAMPLE_POOL=1200

    # Parameter retrieval (BARU utk Kondisi B)
    B_CORPUS=kg_answers   # atau legacy_sample (reproduksi pilot lama saja)
    INDEX_POOL=8000
    # ^ HANYA utk --corpus legacy_sample: jumlah kandidat jawaban (sebelum
    #   chunking) yang di-sample utk index FAISS lama.
    TOP_K=5
    TOKEN_CHUNK_LIMIT=400
    INDEX_CACHE_DIR=index_cache
    EMBED_MODEL=all-MiniLM-L6-v2

    # Provider LLM: openai / anthropic / local / ollama -- pola SAMA
    # PERSIS dengan Kondisi A, tinggal ganti flag, tidak ada perubahan
    # struktur kode.
    LLM_PROVIDER=openai
    LLM_MODEL=gpt-4o-mini
    OPENAI_API_KEY=sk-...
    ANTHROPIC_API_KEY=sk-ant-...

CARA PAKAI
----------
    # Sekali (offline): bangun korpus KG + index FAISS (satu-satunya langkah yg pakai Neo4j)
    python build_kg_answer_index.py --stage all --device mps

    python b_condition_b_rag.py --sample-split dev --n-sample 35

    # Reproduksi pilot lama (korpus sampel 8.000 jawaban)
    python b_condition_b_rag.py --corpus legacy_sample

    # legacy_sample dgn index kecil + provider dev (ollama); paksa rebuild index lama
    python b_condition_b_rag.py --corpus legacy_sample --provider ollama --model qwen2.5:1.5b --n-sample 10 --index-pool 2000
    python b_condition_b_rag.py --corpus legacy_sample --rebuild-index

Skrip ini RESUMABLE (pola sama dgn Kondisi A): kalau terhenti di tengah
jalan, jalankan ulang command yang sama -- pertanyaan yang sudah diproses
(tercatat di file output) otomatis dilewati. Index korpus KG tidak pernah
dibangun di sini; index legacy yang sudah di-cache TIDAK di-rebuild ulang
kecuali --rebuild-index dipakai.
"""

import argparse
import json
import logging
import os
import pickle
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("RAYON_NUM_THREADS", "1")
os.environ.setdefault("USE_TF", "0")
os.environ.setdefault("USE_FLAX", "0")

from dotenv import load_dotenv

load_dotenv()

# Import modul LLM bersama (llm/) di root repo -- dipakai SEMUA kondisi
# (A/B/C) supaya cara panggil provider LLM & struktur prompt dasar tidak
# terduplikasi/berisiko diam-diam berbeda antar file kondisi.
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from llm.citations import compute_citation_report, extract_citations
from llm.b_rag.kg_corpus import CORPUS_CHOICES, CORPUS_KG, CORPUS_LEGACY, KGAnswerIndex, corpus_dir_name, encode_query
from llm.client_factory import get_llm_client
from llm.common.leakage import (LEGACY_CONTEXT, MODE_THREAD, LeakageContext, LeakageError,  # noqa: F401 -- LeakageError re-exported
                                add_leakage_arguments, assert_no_leakage, build_exclusion, config_leakage_key,
                                leakage_mode_from_args)
from llm.common.text import build_query_text
from llm.manifest import read_already_done, sum_usage_tokens, write_manifest
from llm.prompts import PROMPT_VERSION, build_rag_messages
from llm.record_schema import answer_timing, latency_fields, new_run_id, record_header
from llm.common.provenance import run_provenance  # noqa: E402
from llm.common import item_provenance as iprov  # per-item retrieval provenance (provenance_version v2)
from llm.sample_split import SampleMismatchError, verify_sample

TOKEN_LIMIT = 2048  # kriteria eksklusi pertanyaan evaluasi, sama dgn Kondisi A

# Dibind ke logger.info di dalam main() setelah setup_logging() dipanggil.
log = print

LOG_DIR = Path("logs")


def setup_logging(provider: str, model: str) -> tuple[logging.Logger, Path]:
    """Identik pola Kondisi A: 1 file log timestamped per run + tampil di
    console, nama file mengandung provider+model."""
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    safe_model = model.replace("/", "_").replace(":", "_").replace(".", "_")
    log_path = LOG_DIR / f"{ts}_{provider}_{safe_model}.log"

    logger = logging.getLogger("condition_b")
    logger.setLevel(logging.INFO)
    logger.handlers.clear()

    fmt = logging.Formatter("%(asctime)s | %(message)s", datefmt="%H:%M:%S")

    file_handler = logging.FileHandler(log_path, encoding="utf-8")
    file_handler.setFormatter(fmt)
    logger.addHandler(file_handler)

    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(console_handler)

    return logger, log_path


def append_run_history(record: dict):
    """Sama pola dgn Kondisi A -- satu baris ringkasan per run di
    logs/run_history.jsonl, dipakai utk tabel perbandingan A vs B vs C."""
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    history_path = LOG_DIR / "run_history.jsonl"
    with open(history_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, default=str) + "\n")
    return history_path


# ---------------------------------------------------------------------
# 1-4. Sampel pertanyaan evaluasi + ground truth
# (IDENTIK Kondisi A -- disalin apa adanya supaya sample pertanyaan
#  evaluasi reproducible sama persis kalau SEED/N_SAMPLE/OVERSAMPLE_POOL
#  disamakan, untuk perbandingan yang adil antar kondisi)
# ---------------------------------------------------------------------

def get_candidate_questions(con: duckdb.DuckDBPyConnection, questions_parquet: str,
                             answers_parquet: str, oversample_pool: int, seed: int) -> pd.DataFrame:
    log(f"[1/8] Mengambil oversample pool ({oversample_pool} kandidat pertanyaan "
          f"evaluasi yang SUDAH dipastikan punya accepted answer matching)...")
    query = f"""
        SELECT Id, Title, Body, Tags, AcceptedAnswerId, ViewCount, Score
        FROM (
            SELECT *, ROW_NUMBER() OVER (PARTITION BY Id ORDER BY match_source) AS rn
            FROM read_parquet('{questions_parquet}')
            WHERE AcceptedAnswerId IS NOT NULL AND AcceptedAnswerId != 0
              AND AcceptedAnswerId IN (
                  SELECT DISTINCT Id FROM read_parquet('{answers_parquet}')
              )
        )
        WHERE rn = 1
        USING SAMPLE {oversample_pool} ROWS (reservoir, {seed})
    """
    df = con.execute(query).df()
    log(f"      Oversample pool diambil: {len(df):,} kandidat")
    return df


def filter_by_token_limit(df: pd.DataFrame, limit: int = TOKEN_LIMIT) -> pd.DataFrame:
    import tiktoken

    log(f"[2/8] Menghitung token (title+body+tags) & filter <= {limit} token "
          f"(kriteria sama dgn Kondisi A)...")
    enc = tiktoken.get_encoding("cl100k_base")

    def count_tokens(row):
        text = f"{row['Title']} {row['Body']} {row['Tags']}"
        return len(enc.encode(str(text)))

    df = df.copy()
    df["n_tokens"] = df.apply(count_tokens, axis=1)
    before = len(df)
    df_filtered = df[df["n_tokens"] <= limit]
    excluded = before - len(df_filtered)
    log(f"      {before:,} kandidat -> {len(df_filtered):,} lolos filter token "
          f"({excluded:,} dikecualikan, {excluded/before*100:.1f}%)")
    return df_filtered


def sample_questions(df: pd.DataFrame, n: int, seed: int) -> pd.DataFrame:
    """NESTED SAMPLING -- IDENTIK Kondisi A (lihat komentar lengkap di
    a_baseline_replication.py). Permutasi SEKALI dgn seed tetap, ambil N
    pertama sbg PREFIX -- menjamin sample n=30 SUBSET PERSIS dari n=100/n=384,
    SELAMA oversample_pool & seed identik di semua run/kondisi."""
    log(f"[3/8] Mengambil {n} pertanyaan evaluasi PERTAMA dari permutasi tetap "
          f"(seed={seed}) -- prefix ini NESTED thd n_sample lain...")
    df_permuted = df.sample(frac=1.0, random_state=seed).reset_index(drop=True)
    if len(df_permuted) < n:
        log(f"      [WARN] Populasi hasil filter ({len(df_permuted)}) < target sample ({n}), "
              f"pakai semua yang tersedia.")
        return df_permuted
    return df_permuted.head(n).reset_index(drop=True)


def get_accepted_answers(con: duckdb.DuckDBPyConnection, answers_parquet: str,
                          accepted_answer_ids: list) -> pd.DataFrame:
    log("[4/8] Mengambil teks accepted answer (ground truth) dari Answers parquet...")
    ids_str = ",".join(str(int(i)) for i in accepted_answer_ids)
    query = f"""
        SELECT Id AS AcceptedAnswerId, Body AS AcceptedAnswerBody
        FROM (
            SELECT *, ROW_NUMBER() OVER (PARTITION BY Id ORDER BY match_source) AS rn
            FROM read_parquet('{answers_parquet}')
            WHERE Id IN ({ids_str})
        )
        WHERE rn = 1
    """
    df = con.execute(query).df()
    log(f"      Ditemukan {len(df):,} accepted answer")
    return df


# ---------------------------------------------------------------------
# 5. Bangun korpus retrieval (Answers JOIN Questions via ParentId),
#    exclude leakage, chunking per TOKEN_CHUNK_LIMIT token
# ---------------------------------------------------------------------

def build_retrieval_corpus(con: duckdb.DuckDBPyConnection, questions_parquet: str,
                            answers_parquet: str, index_pool: int, seed: int,
                            exclude_question_ids: list, exclude_answer_ids: list) -> pd.DataFrame:
    """Ambil pasangan (Title pertanyaan asal + Body jawaban) sebagai dokumen
    korpus retrieval. Flat (tanpa struktur graph) -- ini yang membedakan
    Kondisi B dari Kondisi C nanti.

    PENCEGAHAN LEAKAGE (ketat): exclude_answer_ids (accepted answer dari
    seluruh sample evaluasi) DAN exclude_question_ids (semua jawaban lain,
    termasuk non-accepted, dari pertanyaan mana pun yang sedang dievaluasi)
    dibuang SEBELUM sampling -- supaya index retrieval tidak pernah bisa
    menemukan kembali jawaban dari pertanyaan yang sedang diprediksi.
    """
    log(f"[5/8] Membangun korpus retrieval ({index_pool} kandidat jawaban, "
          f"exclude {len(exclude_answer_ids)} accepted answer + jawaban lain dari "
          f"{len(exclude_question_ids)} pertanyaan evaluasi -- cegah leakage)...")

    excl_q_str = ",".join(str(int(i)) for i in exclude_question_ids) or "-1"
    excl_a_str = ",".join(str(int(i)) for i in exclude_answer_ids) or "-1"

    query = f"""
        SELECT a.Id AS answer_id, a.ParentId AS question_id, a.Score AS answer_score,
               q.Title AS question_title, q.Tags AS question_tags, a.Body AS answer_body
        FROM (
            SELECT *, ROW_NUMBER() OVER (PARTITION BY Id ORDER BY match_source) AS rn
            FROM read_parquet('{answers_parquet}')
            WHERE Id NOT IN ({excl_a_str})
              AND ParentId NOT IN ({excl_q_str})
        ) a
        JOIN (
            SELECT *, ROW_NUMBER() OVER (PARTITION BY Id ORDER BY match_source) AS rn
            FROM read_parquet('{questions_parquet}')
        ) q
        ON a.ParentId = q.Id
        WHERE a.rn = 1 AND q.rn = 1
        USING SAMPLE {index_pool} ROWS (reservoir, {seed})
    """
    df = con.execute(query).df()
    log(f"      Korpus retrieval (sebelum chunking): {len(df):,} dokumen (title+answer)")
    return df


def chunk_corpus(df: pd.DataFrame, token_limit: int) -> pd.DataFrame:
    """Pecah tiap dokumen (title + body) jadi beberapa chunk berurutan
    <= token_limit token (tiktoken cl100k_base, konsisten dgn Kondisi A).
    Dokumen pendek -> 1 chunk. Tanpa overlap (desain sederhana Kondisi B)."""
    import tiktoken

    log(f"[5/8] Chunking korpus (<= {token_limit} token/chunk, tiktoken cl100k_base)...")
    enc = tiktoken.get_encoding("cl100k_base")

    rows = []
    for _, row in df.iterrows():
        doc_text = f"Q: {row['question_title']}\nA: {row['answer_body']}"
        token_ids = enc.encode(doc_text)
        if len(token_ids) <= token_limit:
            chunks = [doc_text]
        else:
            chunks = [
                enc.decode(token_ids[i:i + token_limit])
                for i in range(0, len(token_ids), token_limit)
            ]
        for c_idx, chunk_text in enumerate(chunks):
            rows.append({
                "answer_id": int(row["answer_id"]),
                "question_id": int(row["question_id"]),
                "question_title": row["question_title"],
                "chunk_idx": c_idx,
                "chunk_text": chunk_text,
            })
    chunk_df = pd.DataFrame(rows)
    log(f"      {len(df):,} dokumen -> {len(chunk_df):,} chunk")
    return chunk_df


# ---------------------------------------------------------------------
# 6. Build/Load FAISS index (IndexFlatIP atas embedding ternormalisasi
#    = cosine similarity) -- di-cache ke disk supaya tidak rebuild tiap run
# ---------------------------------------------------------------------

def build_or_load_faiss_index(chunk_df: pd.DataFrame, embed_model, cache_dir: Path,
                               index_pool: int, token_chunk_limit: int, embed_model_name: str,
                               rebuild: bool):
    import faiss

    cache_dir.mkdir(parents=True, exist_ok=True)
    cache_key = f"idx{index_pool}_tok{token_chunk_limit}_{embed_model_name.replace('/', '_')}"
    index_path = cache_dir / f"{cache_key}.faiss"
    meta_path = cache_dir / f"{cache_key}_meta.pkl"

    if not rebuild and index_path.exists() and meta_path.exists():
        log(f"[6/8] Memuat index FAISS dari cache -> {index_path}")
        index = faiss.read_index(str(index_path))
        with open(meta_path, "rb") as f:
            meta_df = pickle.load(f)
        log(f"      Index dimuat: {index.ntotal:,} vektor "
              f"(pakai --rebuild-index kalau korpus/parameter berubah)")
        return index, meta_df

    log(f"[6/8] Membangun index FAISS baru dari {len(chunk_df):,} chunk "
          f"(embedding model: {embed_model_name})...")
    embeddings = embed_model.encode(
        chunk_df["chunk_text"].tolist(),
        convert_to_numpy=True,
        show_progress_bar=False,
        batch_size=64,
    ).astype("float32")
    faiss.normalize_L2(embeddings)  # normalisasi -> inner product == cosine similarity

    dim = embeddings.shape[1]
    index = faiss.IndexFlatIP(dim)
    index.add(embeddings)

    faiss.write_index(index, str(index_path))
    with open(meta_path, "wb") as f:
        pickle.dump(chunk_df.reset_index(drop=True), f)

    log(f"      Index dibangun & di-cache -> {index_path} ({index.ntotal:,} vektor)")
    return index, chunk_df.reset_index(drop=True)


def add_vector_only_provenance(results: list[dict]) -> list[dict]:
    """Per-item provenance for B (llm/common/item_provenance.py): B is flat dense
    retrieval, so every item is `vector_only` -- no hop, no KG edge, no anchor, no
    trust weight (all explicit None), and the path is just the retrieved Answer.
    Fields B already wrote (score, is_accepted, ...) are untouched."""
    for rank, r in enumerate(results, start=1):
        r.update(iprov.provenance_fields(source_stage=iprov.STAGE_VECTOR, hop=None,
                                         path=iprov.vector_only_path(r["answer_id"]), rank=rank,
                                         via_question_id=r["question_id"]))
        r.update({"source_stage": iprov.STAGE_VECTOR, "hop": None, "rel_type": None, "trust_weight": None})
        r.setdefault("is_accepted", None)
    return results


def retrieve_context(embed_model, index, meta_df: pd.DataFrame, query_text: str, top_k: int):
    """Retrieve top_k chunk paling mirip (cosine similarity) untuk 1 query."""
    import faiss

    q_emb = embed_model.encode([query_text], convert_to_numpy=True).astype("float32")
    faiss.normalize_L2(q_emb)
    scores, indices = index.search(q_emb, top_k)

    results = []
    for score, idx in zip(scores[0], indices[0]):
        if idx == -1:
            continue
        row = meta_df.iloc[idx]
        results.append({
            "answer_id": int(row["answer_id"]),
            "question_id": int(row["question_id"]),
            "question_title": row["question_title"],
            "chunk_text": row["chunk_text"],
            "score": float(score),
        })
    return add_vector_only_provenance(results)


def retrieve_full_candidate_ids(embed_model, index, meta_df: pd.DataFrame, query_text: str, pool_k: int) -> list:
    """Opt-in (--log-full-candidates), TIDAK dipanggil sama sekali kecuali
    flag itu aktif: cari pool LEBIH BESAR dari top_k hanya untuk mencatat
    daftar LENGKAP question_id kandidat SEBELUM top-k cutoff -- dipakai
    versi lanjutan analyze_retrieval_quality.py untuk menghitung Recall@k
    yang sesungguhnya (recall butuh tahu total item relevan yang tersedia,
    bukan cuma yang lolos ke top-k). TIDAK mempengaruhi retrieved_context
    yang benar-benar dikirim ke prompt -- itu tetap murni dari
    retrieve_context()/top_k, fungsi ini query TERPISAH yang hasilnya
    hanya ditulis sbg metadata tambahan di record."""
    import faiss

    q_emb = embed_model.encode([query_text], convert_to_numpy=True).astype("float32")
    faiss.normalize_L2(q_emb)
    scores, indices = index.search(q_emb, pool_k)
    return [int(meta_df.iloc[idx]["question_id"]) for idx in indices[0] if idx != -1]


def retrieve_context_kg(embed_model, kg: KGAnswerIndex, query_text: str, top_k: int, exclusion,
                        query_emb: np.ndarray | None = None, stats: dict | None = None) -> list[dict]:
    """Korpus KG: top_k jawaban (cosine, exact search) SETELAH exclusion per
    query (kg.search over-fetch lalu filter), teks diambil dari
    kg_answers.parquet via DuckDB -- doc_text = teks yang di-encode saat
    build, identik dgn chunk_text C utk answer_id yang sama. Tanpa Neo4j."""
    if query_emb is None:
        query_emb = encode_query(embed_model, query_text)
    hits = kg.search(query_emb, top_k, exclusion, stats=stats)
    docs = kg.fetch_docs([int(kg.answer_ids[row]) for row, _ in hits])
    results = []
    for row, score in hits:
        aid = int(kg.answer_ids[row])
        d = docs[aid]
        results.append({
            "answer_id": aid,
            "question_id": int(d["question_id"]),
            "question_title": d["question_title"],
            "chunk_text": d["doc_text"],
            "score": score,
            "is_accepted": bool(d["is_accepted"]),
        })
    return add_vector_only_provenance(results)


def retrieve_full_candidate_ids_kg(kg: KGAnswerIndex, query_emb: np.ndarray, pool_k: int, exclusion) -> list:
    """Padanan retrieve_full_candidate_ids() utk korpus KG (exclusion yang
    sama diterapkan, supaya thread pertanyaan itu sendiri tidak ikut)."""
    return [int(kg.question_ids[row]) for row, _ in kg.search(query_emb, pool_k, exclusion)]


# ---------------------------------------------------------------------
# B-Acc / B-Acc+Vote (docs/c_0_b_acc_setup.md): vector retrieval as B, then the SAME trust formula as C-Acc / C-Acc+Vote
# (c_retrieval_version v5: score = (1 - alpha) * sim_norm + alpha * w, sim_norm = min-max cosine over the pool, w = the
# Cypher weight of c_graphrag._qa_weight_cypher via fetch_answer_pool; ties by answer id) over B's top-10 answers (the
# pool C v5 takes from B's search, llm.common.anchors.N_B_ANSWERS), keeping top_k. No traversal, no expansion.
# Opt-in (--rerank); the default path above is untouched. This path reads the weights from Neo4j (B proper never does).
# ---------------------------------------------------------------------
RERANK_MODES = ("acc", "acc_vote")  # acc = C-Acc weight (accepted 1/0), acc_vote = C-Acc+Vote weight
RERANK_POOL = 10                    # == llm.common.anchors.N_B_ANSWERS
RERANK_LABELS = {"acc": "B-Acc", "acc_vote": "B-Acc+Vote"}


def rerank_by_trust(pool: list[dict], weights: dict, alpha: float, top_k: int) -> list[dict]:
    """Pure: `pool` = B hits in cosine order (item["score"] = cosine), `weights` = answer_id -> w (missing = 0.0).
    Returns the top_k items by (-final_score, answer_id), each with sim_norm / trust / final_score / alpha / pool_rank."""
    from llm.c_graphrag.c_graphrag import min_max_normalize  # the very function C uses

    norms = min_max_normalize([float(r["score"]) for r in pool])
    scored = []
    for pool_rank, (r, sn) in enumerate(zip(pool, norms), start=1):
        w = float(weights.get(int(r["answer_id"]), 0.0))
        scored.append(((1 - alpha) * sn + alpha * w, r, sn, w, pool_rank))
    scored.sort(key=lambda t: (-t[0], int(t[1]["answer_id"])))
    out = []
    for fs, r, sn, w, pool_rank in scored[:top_k]:
        item = dict(r)
        item.update({"sim_norm": round(float(sn), 4), "trust": round(w, 4), "final_score": round(float(fs), 4),
                     "alpha": alpha, "pool_rank": pool_rank})
        out.append(item)
    return out


def retrieve_context_kg_reranked(embed_model, kg: KGAnswerIndex, query_text: str, top_k: int, exclusion, rerank: str,
                                 driver, database, query_emb: np.ndarray | None = None,
                                 stats: dict | None = None) -> list[dict]:
    from llm.c_graphrag.c_graphrag import fetch_answer_pool
    from llm.c_graphrag.official_params import MAIN_ALPHA

    if rerank not in RERANK_MODES:
        raise ValueError(f"rerank must be one of {RERANK_MODES}, got {rerank!r}")
    pool = retrieve_context_kg(embed_model, kg, query_text, max(RERANK_POOL, top_k), exclusion, query_emb, stats=stats)
    rows = fetch_answer_pool(driver, database, [r["answer_id"] for r in pool], set(), set(),
                             binary_trust=(rerank == "acc"), net_score_filter=False, vote_trust=(rerank == "acc_vote"))
    weights = {int(r["answer_id"]): float(r["edge_weight"] or 0.0) for r in rows}
    final = rerank_by_trust(pool, weights, MAIN_ALPHA, top_k)
    return add_vector_only_provenance(final)  # ranks 1..k = the reranked order


# ---------------------------------------------------------------------
# 7. Prompt retrieval-augmented & pemanggilan model -- lihat
#    llm/prompts.py (build_rag_messages) dan llm/client_factory.py
#    (dipakai bersama semua kondisi eksperimen)
# ---------------------------------------------------------------------


# ---------------------------------------------------------------------
# 8. Similarity scoring -- IDENTIK Kondisi A
# ---------------------------------------------------------------------

def compute_similarity(embed_model, text_a: str, text_b: str) -> float:
    from sentence_transformers import util
    emb_a = embed_model.encode(str(text_a), convert_to_tensor=True)
    emb_b = embed_model.encode(str(text_b), convert_to_tensor=True)
    return float(util.cos_sim(emb_a, emb_b).item())


# ---------------------------------------------------------------------
# Proses per-pertanyaan (dipakai CLI main() DAN dashboard backend/engine_service)
# ---------------------------------------------------------------------

def process_sample(sample_df: pd.DataFrame, llm_client, call_llm_fn, embed_model, index, meta_df: pd.DataFrame,
                    top_k: int, model: str, output_path: Path, already_done: set | None = None,
                    on_progress=None, check_cancel=None, require_citation: bool = True,
                    require_grounding: bool = False, log_full_candidates: bool = False,
                    config: dict | None = None, config_hash: str | None = None,
                    leakage: LeakageContext | None = None, run_id: str | None = None,
                    rerank: str | None = None, neo4j_handle: tuple | None = None) -> list[dict]:
    """`rerank` ("acc" / "acc_vote", KG corpus only; `neo4j_handle` = (driver, database)): B-Acc / B-Acc+Vote, see
    retrieve_context_kg_reranked(). None (default) = Condition B unchanged.

    Proses satu-per-satu sample_df: retrieval top-k + prompt RAG + hitung
    cosine similarity, tulis ke output_path (append, resumable). Diekstrak
    dari main() dengan pola SAMA PERSIS dengan process_sample() Kondisi A
    (llm/a_pure_llm/a_baseline_replication.py) supaya CLI dan dashboard
    backend (PLAN_UI_UX.md §5.7) berbagi satu implementasi.

    `on_progress(dict)` / `check_cancel()` -> lihat docstring Kondisi A;
    keduanya opsional supaya CLI (main()) tidak berubah perilaku.

    `require_citation` (default True -- lihat --require-citation di main()):
    kalau True, build_rag_messages() memberi label [SO-<id>] + instruksi
    sitasi (format sama dgn Kondisi C), dan setiap jawaban divalidasi via
    llm/citations.py.extract_citations() sehingga record punya field
    has_citation/cited_source_ids/has_valid_citation/valid_cited_source_ids
    -- dipakai utk membandingkan NF2 (citation compliance) Kondisi B vs C.

    `require_grounding` (default False, HANYA berlaku kalau require_citation
    juga True -- lihat --require-grounding di main()): sejak prompt-parity
    v3 (docs/PROMPT_PARITY_V3.md), kalau True ("B-grounded") instruksinya
    BYTE-IDENTICAL dengan Kondisi C/D (require_grounding=True); kalau False
    ("B-plain", default -- perilaku B SEBELUM prompt-parity v3), citation-
    only tanpa constraint grounding. Direkam per-record DAN di run_history
    (field "require_grounding" + "grounding": "on"/"off" -- field DEDICATED,
    BUKAN fusion_mode) supaya run_label membedakan keduanya sama seperti
    "C-uniform-grounded"/"C-trust-plain" -- lihat llm/evaluation/
    _run_metadata.py dan docs/GROUNDING_FACTOR_UI.md.

    `run_id`: UUID of this run, written into every record and the manifest
    (llm/record_schema.py); a fresh one when not given.
    """
    already_done = already_done or set()
    run_id = run_id or new_run_id()
    # `leakage` (llm/common/leakage.py): mode + precomputed exclusion table (read
    # from results/leakage/exclusion_sets.parquet -- never Neo4j). None = MODE_THREAD.
    leakage = leakage or LEGACY_CONTEXT
    total = len(sample_df)
    results = []
    # `index` = KGAnswerIndex (korpus KG, default) ATAU index FAISS lama +
    # meta_df (korpus legacy_sample). Jawaban thread tiap pertanyaan utk
    # exclusion per query: dari kg_answers.parquet (korpus KG) -- tidak
    # pernah dari Neo4j.
    use_kg = isinstance(index, KGAnswerIndex)
    if rerank and not (use_kg and neo4j_handle):
        raise ValueError("rerank needs the KG corpus and a (driver, database) neo4j_handle")
    thread_answer_ids = index.thread_answer_ids(sample_df["Id"].astype(int).tolist()) if use_kg else {}
    with open(output_path, "a") as f_out:
        for i, row in sample_df.iterrows():
            if check_cancel is not None and check_cancel():
                log(f"      [cancelled] Dihentikan setelah {len(results)}/{total} pertanyaan.")
                break

            qid = int(row["Id"])
            if qid in already_done:
                continue

            t_query_start = time.time()
            exclusion = leakage.exclusion_for(qid, thread_answer_ids.get(qid, []), row["AcceptedAnswerId"])
            leak_stats: dict = {"n_hits_filtered": 0}
            t_retrieval_start = time.time()
            if use_kg:
                query_text = build_query_text(row["Title"], row["Body"])
                query_emb = encode_query(embed_model, query_text)
                if rerank:
                    retrieved = retrieve_context_kg_reranked(embed_model, index, query_text, top_k, exclusion, rerank,
                                                             neo4j_handle[0], neo4j_handle[1], query_emb, stats=leak_stats)
                else:
                    retrieved = retrieve_context_kg(embed_model, index, query_text, top_k, exclusion, query_emb,
                                                    stats=leak_stats)
            else:
                query_text = f"{row['Title']}\n{row['Body']}"  # format pilot lama, reproduksi saja
                retrieved = retrieve_context(embed_model, index, meta_df, query_text, top_k)
            retrieval_latency = time.time() - t_retrieval_start
            if leakage.active:
                assert_no_leakage(retrieved, exclusion)
            leakage_log = leakage.query_log(exclusion, leak_stats["n_hits_filtered"], len(retrieved))
            log(f"      [leakage] Id={qid} " + " ".join(f"{k}={v}" for k, v in leakage_log.items()))
            if len(retrieved) < top_k:
                leakage_log["final_k_lt_k"] = True
                log(f"      [WARN] Id={qid} hanya {len(retrieved)} konteks (< top_k={top_k}) setelah exclusion.")

            all_candidate_question_ids = None
            if log_full_candidates:
                if use_kg:
                    all_candidate_question_ids = retrieve_full_candidate_ids_kg(
                        index, query_emb, max(50, top_k * 5), exclusion,
                    )
                else:
                    all_candidate_question_ids = retrieve_full_candidate_ids(
                        embed_model, index, meta_df, query_text, max(50, top_k * 5),
                    )

            messages = build_rag_messages(row["Title"], row["Body"], row["Tags"], retrieved,
                                           require_citation=require_citation,
                                           require_grounding=require_grounding)
            try:
                t_generation_start = time.time()
                call_result = call_llm_fn(llm_client, messages, model)
                t_answer_end = time.time()  # end of retrieval + generation (evaluation steps excluded)
                generation_latency = t_answer_end - t_generation_start
                llm_answer = call_result["content"]
            except Exception as e:
                log(f"      [{i+1}/{total}] Id={qid} [FAIL] API error: {e}")
                if on_progress:
                    on_progress({"question_id": qid, "index": i, "total": total,
                                 "status": "failed", "error": str(e)})
                continue

            similarity = compute_similarity(embed_model, llm_answer, row["AcceptedAnswerBody"])

            if require_citation:
                has_citation, cited_ids, has_valid_citation, valid_ids = extract_citations(llm_answer, retrieved)
            total_latency = time.time() - t_query_start
            # one machine-readable line per answered question in the run's file log (llm/latency_report.py): retrieval =
            # question in -> context ready; total = question in -> generator returned (== end_to_end_latency_sec)
            log(f"      [latency] cond=B Id={qid} retrieval_sec={retrieval_latency:.3f} total_sec={t_answer_end - t_query_start:.3f}")

            view_count = row.get("ViewCount")
            question_score = row.get("Score")
            record = {
                "question_id": qid,
                **record_header(run_id, "B"),
                "title": row["Title"],
                "tags": row["Tags"],
                "n_tokens": int(row["n_tokens"]),
                # cast eksplisit ke native Python (numpy int64/float64 dari pandas
                # tidak JSON-serializable secara default) -- + default=str di bawah
                # sebagai jaring pengaman kalau ada tipe non-serializable lain lolos.
                "view_count": None if pd.isna(view_count) else int(view_count),
                "question_score": None if pd.isna(question_score) else int(question_score),
                "accepted_answer_id": int(row["AcceptedAnswerId"]),
                "ground_truth_answer": row["AcceptedAnswerBody"],
                "retrieved_context": retrieved,  # utk RAGAS (context precision/recall) nanti
                "provenance_version": iprov.PROVENANCE_VERSION,
                # Same field name/meaning as Condition C/D: actual number of
                # context items sent to the LLM, == len(retrieved_context)
                # (B's FAISS top-k retrieval already caps at top_k directly).
                "n_context_items_used": len(retrieved),
                "query_text": query_text,
                "leakage": leakage_log,
                **latency_fields(retrieval_latency, generation_latency, total_latency),
                **answer_timing(t_query_start, t_answer_end),
                "prompt_messages": messages,
                "llm_answer": llm_answer,
                "llm_model": model,
                "cosine_similarity": similarity,
                "response_id": call_result.get("response_id"),
                "response_model": call_result.get("response_model"),
                "response_created": call_result.get("response_created"),
                "system_fingerprint": call_result.get("system_fingerprint"),
                "finish_reason": call_result.get("finish_reason"),
                "usage_full": call_result.get("usage_full"),
                "request_params": call_result.get("request_params"),
                "config": config,
                "config_hash": config_hash,
                **({
                    "has_citation": has_citation,
                    "cited_source_ids": cited_ids,
                    "has_valid_citation": has_valid_citation,
                    "valid_cited_source_ids": valid_ids,
                    "require_grounding": require_grounding,
                } if require_citation else {}),
                **({"all_candidate_question_ids": all_candidate_question_ids} if log_full_candidates else {}),
                **({"rerank": rerank} if rerank else {}),
            }
            try:
                line = json.dumps(record, default=str)
            except Exception as e:
                log(f"      [{i+1}/{total}] Id={qid} [FAIL-WRITE] "
                      f"gagal serialize record ke JSON: {e}")
                if on_progress:
                    on_progress({"question_id": qid, "index": i, "total": total,
                                 "status": "failed", "error": str(e)})
                continue

            n_written = f_out.write(line + "\n")
            f_out.flush()
            os.fsync(f_out.fileno())  # paksa OS tulis ke disk, hindari false-negative di stat() akhir
            results.append(record)
            citation_note = f" citation={record['has_valid_citation']}" if require_citation else ""
            log(f"      [{i+1}/{total}] Id={qid} "
                  f"retrieved={len(retrieved)} similarity={similarity:.3f}{citation_note} "
                  f"retrieval={retrieval_latency:.2f}s (tertulis {n_written} char)")
            if on_progress:
                on_progress({"question_id": qid, "index": i, "total": total,
                             "status": "done", "similarity": similarity, "record": record})
            time.sleep(0.3)
    return results


# ---------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------

def build_config(provider: str, model: str, n_sample: int, seed: int, oversample_pool: int | None,
                  top_k: int, require_citation: bool, require_grounding: bool,
                  sample_split: str = "test", corpus: str = CORPUS_KG, token_chunk_limit: int = 400,
                  leakage_mode: str | None = None,
                  provenance_version: str | None = iprov.PROVENANCE_VERSION, rerank: str | None = None) -> dict:
    """`rerank` (B-Acc / B-Acc+Vote, docs/c_0_b_acc_setup.md): written ONLY when set, so every existing B hash is unchanged.

    The full set of parameters that affect Condition B's answers -- see
    llm/a_pure_llm/a_baseline_replication.py::build_config()'s docstring
    for why this exists (stored in every record/manifest AND hashed into
    the output filename).

    `corpus`: the KG-answer corpus (default) adds "corpus":
    "kg_answers_v1_tok<limit>", so its runs never share a config_hash /
    output file (and resume state) with a legacy-corpus run. The key is
    absent for corpus="legacy_sample" -- every existing run's hash is
    unchanged."""
    from llm.sample_split import add_split_to_config
    config = {
        "condition": "B", "provider": provider, "model": model, "n_sample": n_sample, "seed": seed,
        "oversample_pool": oversample_pool, "top_k": top_k,
        "require_citation": require_citation, "require_grounding": require_grounding,
    }
    if corpus == CORPUS_KG:
        config["corpus"] = corpus_dir_name(token_chunk_limit)
    elif corpus != CORPUS_LEGACY:
        raise ValueError(f"Unknown corpus '{corpus}' -- must be one of {CORPUS_CHOICES}")
    config.update(config_leakage_key(leakage_mode))  # None (pre-Amendment-8 run) -> absent, earlier hashes unchanged; "thread" is written
    if provenance_version is not None:  # part of config_hash; None = a run made before provenance existed
        config["provenance_version"] = provenance_version
    if rerank:
        if rerank not in RERANK_MODES or corpus != CORPUS_KG:
            raise ValueError(f"rerank {rerank!r} needs one of {RERANK_MODES} and the KG corpus")
        config["rerank"] = {"mode": rerank, "pool": RERANK_POOL, "formula": "c_retrieval_v5 (1-alpha)*sim_norm+alpha*w"}
    return add_split_to_config(config, sample_split)  # sample_split only present when not "test" -- existing hashes unchanged


def build_output_path(output_dir: str, provider: str, model: str, n_sample: int, seed: int,
                       require_citation: bool = False, require_grounding: bool = False,
                       oversample_pool: int | None = None, top_k: int = 5,
                       sample_split: str = "test", corpus: str = CORPUS_KG,
                       token_chunk_limit: int = 400, leakage_mode: str | None = None,
                       provenance_version: str | None = iprov.PROVENANCE_VERSION, rerank: str | None = None) -> Path:
    """Nama file JSONL otomatis dari provider+model+n_sample+seed -- identik
    pola Kondisi A, format:
    condition_b_{provider}_{safe_model}_n{n_sample}_seed{seed}.jsonl.

    PENTING: n_sample & seed WAJIB di nama file. Kalau tidak, run dengan
    ukuran sample berbeda (mis. pilot n=5 lalu n=30) akan menulis ke file
    yang sama, dan fitur resume di bawah akan mengira sample lama 'sudah
    diproses' lalu menambahkan sample baru ke situ -- file JSONL jadi
    campuran dua sample yang tidak koheren.

    `require_citation`/`require_grounding` add a "_plain"/"_grounded"
    suffix -- WITHOUT this, B-plain and B-grounded (require_citation=True
    both, only require_grounding differs) compute the IDENTICAL filename,
    so whichever one runs second sees the first's output as "already
    done" and silently does zero new generation (the structural half of
    the bug that caused the B-plain AND B-grounded pilot runs to both
    no-op on 2026-10-05 -- the other half was the missing prompt_version
    gate on resume, fixed separately in llm/manifest.py::read_already_done).
    Omitted (require_citation=False, the default/back-compat value, B's
    third mode with no citation requirement at all) keeps the OLD
    unsuffixed filename -- no change for that mode."""
    from llm.manifest import compute_config_hash
    safe_model = model.replace("/", "-").replace(":", "-").replace(".", "-")
    base = f"condition_b_{provider}_{safe_model}_n{n_sample}_seed{seed}"
    suffix = ("_grounded" if require_grounding else "_plain") if require_citation else ""
    config_hash = compute_config_hash(
        build_config(provider, model, n_sample, seed, oversample_pool, top_k, require_citation, require_grounding,
                     sample_split, corpus, token_chunk_limit, leakage_mode, provenance_version, rerank)
    )
    if rerank:
        suffix += f"_rerank-{rerank.replace('_', '-')}"
    from llm.sample_split import split_filename_tag
    return Path(output_dir) / f"{base}{suffix}{split_filename_tag(sample_split)}_{PROMPT_VERSION}_{config_hash}.jsonl"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--questions-parquet", default=os.getenv("QUESTIONS_PARQUET"),
                         help="Default dari QUESTIONS_PARQUET di .env")
    parser.add_argument("--answers-parquet", default=os.getenv("ANSWERS_PARQUET"),
                         help="Default dari ANSWERS_PARQUET di .env")
    parser.add_argument("--output-dir", default=os.getenv("OUTPUT_DIR", "results"),
                         help="Folder output (default dari OUTPUT_DIR di .env). Nama file "
                              "JSONL dibuat OTOMATIS dari provider+model yang dipakai, "
                              "format: condition_b_{provider}_{safe_model}.jsonl")
    parser.add_argument("--output", default=None,
                         help="Override manual path output lengkap (opsional). Kalau diisi, "
                              "auto-naming dari --output-dir/provider/model DIABAIKAN.")
    parser.add_argument("--n-sample", type=int, default=int(os.getenv("N_SAMPLE", 384)),
                         help="Default dari N_SAMPLE di .env. SAMAKAN dgn Kondisi A "
                              "(+ seed + oversample-pool yg sama) utk sample pertanyaan identik.")
    parser.add_argument("--seed", type=int, default=int(os.getenv("SEED", 42)),
                         help="Default dari SEED di .env")
    parser.add_argument("--oversample-pool", type=int, default=int(os.getenv("OVERSAMPLE_POOL", 0)),
                         help="Default: otomatis 3x n_sample kalau tidak diset")
    parser.add_argument("--provider", default=os.getenv("LLM_PROVIDER", "openai"),
                         choices=["openai", "anthropic", "local", "ollama"],
                         help="Default dari LLM_PROVIDER di .env")
    parser.add_argument("--model", default=os.getenv("LLM_MODEL", "gpt-4o-mini"),
                         help="Default dari LLM_MODEL di .env")
    parser.add_argument("--corpus", choices=CORPUS_CHOICES, default=os.getenv("B_CORPUS", "kg_answers"),
                         help="kg_answers (default): SEMUA Answer node KG yang sama dgn Kondisi C, index "
                              "dibangun offline oleh build_kg_answer_index.py. legacy_sample: korpus pilot "
                              "lama (sampel --index-pool jawaban dari parquet) -- HANYA utk reproduksi.")
    parser.add_argument("--index-pool", type=int, default=int(os.getenv("INDEX_POOL", 8000)),
                         help="HANYA --corpus legacy_sample: jumlah kandidat jawaban (sebelum chunking) "
                              "utk index FAISS lama. Default dari INDEX_POOL di .env")
    parser.add_argument("--top-k", type=int, default=int(os.getenv("TOP_K", 5)),
                         help="Jumlah chunk yang diambil per pertanyaan. Default dari TOP_K di .env")
    parser.add_argument("--token-chunk-limit", type=int, default=int(os.getenv("TOKEN_CHUNK_LIMIT", 400)),
                         help="Ukuran maksimal token per chunk korpus. Default dari TOKEN_CHUNK_LIMIT di .env")
    parser.add_argument("--index-cache-dir",
                         default=os.getenv("INDEX_CACHE_DIR", str(Path(__file__).resolve().parent / "index_cache")),
                         help="Direktori cache index FAISS. Default dari INDEX_CACHE_DIR di .env")
    parser.add_argument("--embed-model", default=os.getenv("EMBED_MODEL", "all-MiniLM-L6-v2"),
                         help="Model sentence-transformers utk indexing/retrieval/scoring. "
                              "HARUS SAMA dgn Kondisi A supaya similarity comparable.")
    parser.add_argument("--rebuild-index", action="store_true",
                         help="HANYA --corpus legacy_sample: paksa rebuild index FAISS lama meski cache "
                              "sudah ada (korpus KG dibangun ulang lewat build_kg_answer_index.py)")
    parser.add_argument("--require-citation", action=argparse.BooleanOptionalAction,
                         default=os.getenv("CONDITION_B_REQUIRE_CITATION", "true").strip().lower()
                         in ("1", "true", "yes", "on"),
                         help="Wajibkan model mengutip [SO-<id>] per klaim, format PERSIS sama dgn "
                              "Kondisi C, supaya NF2 (citation compliance) B vs C bisa dibandingkan "
                              "apples-to-apples -- lihat llm/citations.py. Default: AKTIF, dari "
                              "CONDITION_B_REQUIRE_CITATION di .env. Nonaktifkan dgn "
                              "--no-require-citation utk RAG konvensional tanpa instruksi sitasi "
                              "(perilaku Kondisi B sebelum fitur ini ada).")
    parser.add_argument("--require-grounding", action=argparse.BooleanOptionalAction,
                         default=os.getenv("CONDITION_B_REQUIRE_GROUNDING", "false").strip().lower()
                         in ("1", "true", "yes", "on"),
                         help="HANYA berlaku kalau --require-citation juga aktif. Sejak prompt-"
                              "parity v3 (docs/PROMPT_PARITY_V3.md): kalau True ('B-grounded'), "
                              "pakai instruksi dual-constraint (grounding + citation) BYTE-IDENTICAL "
                              "dgn Kondisi C/D. Default: NONAKTIF ('B-plain' -- perilaku B sebelum "
                              "prompt-parity v3), dari CONDITION_B_REQUIRE_GROUNDING di .env.")
    parser.add_argument("--log-full-candidates", action="store_true", default=False,
                         help="Opt-in: simpan field tambahan all_candidate_question_ids (daftar LENGKAP "
                              "question_id kandidat SEBELUM top-k cutoff) di setiap record -- TIDAK "
                              "mempengaruhi retrieved_context yang dipakai prompt. Dipakai supaya run "
                              "BERIKUTNYA bisa dihitung Recall@k sesungguhnya di analyze_retrieval_quality.py "
                              "(versi saat ini belum menghitungnya). Default: nonaktif.")
    parser.add_argument("--rerank", choices=list(RERANK_MODES), default=None,
                         help="B-Acc (acc) / B-Acc+Vote (acc_vote), docs/c_0_b_acc_setup.md: rerank B's top-10 answers with the "
                              "C-Acc / C-Acc+Vote weight formula (alpha 0.25), keep top-k. KG corpus only; reads the weights "
                              "from Neo4j. Default: off = Condition B.")
    from llm.sample_split import add_split_arguments
    add_split_arguments(parser)
    add_leakage_arguments(parser)
    from llm.official_run_matrix import add_legacy_argument
    add_legacy_argument(parser)
    args = parser.parse_args()
    from llm.official_run_matrix import legacy_cell_error
    _legacy = legacy_cell_error("B", sample_split=args.sample_split, require_citation=args.require_citation,
                                require_grounding=args.require_grounding, allow_legacy=args.allow_legacy_cells)
    if _legacy:
        print(f"[ERROR] {_legacy}")
        sys.exit(2)
    from llm.official_run_matrix import pin_error
    _pin = pin_error("B", sample_split=args.sample_split, embed_model=args.embed_model)
    if _pin:
        print(f"[ERROR] {_pin}")
        sys.exit(2)
    leakage_mode = leakage_mode_from_args(args)
    if args.rerank and args.corpus != CORPUS_KG:
        parser.error("--rerank needs --corpus kg_answers")
    dev_tag = "" if args.sample_split == "test" else f" [{args.sample_split}]"

    global log
    logger, log_path = setup_logging(args.provider, args.model)
    log = logger.info
    run_started_at = datetime.now(timezone.utc)
    run_id = new_run_id()  # every record + the manifest (llm/record_schema.py)
    log(f"[logging] Log detail run ini -> {log_path}")

    # PENTING utk NESTED SAMPLING -- IDENTIK Kondisi A, lihat komentar
    # lengkap di a_baseline_replication.py. Pool FIXED thd MAX_PLANNED_N_SAMPLE,
    # BUKAN thd args.n_sample lagi -- WAJIB SAMA PERSIS dgn nilai di A & C
    # supaya ketiga kondisi menarik populasi kandidat & sample yang identik
    # (apple-to-apple comparison, lihat catatan metodologi sampling consistency).
    MAX_PLANNED_N_SAMPLE = 384
    oversample_pool = args.oversample_pool if args.oversample_pool > 0 else MAX_PLANNED_N_SAMPLE * 4
    if args.n_sample > MAX_PLANNED_N_SAMPLE:
        log(f"      [WARN] n_sample ({args.n_sample}) > MAX_PLANNED_N_SAMPLE "
            f"({MAX_PLANNED_N_SAMPLE}) -- pool otomatis TIDAK cukup, set "
            f"--oversample-pool manual (mis. {args.n_sample * 4}).")

    # Auto-naming -- pola sama dgn Kondisi A: nama file dibuat dari
    # provider+model yang benar-benar dipakai, kecuali di-override manual.
    if args.output:
        log(f"[config] --output diisi manual -- auto-naming provider/model diabaikan.")
    else:
        args.output = str(build_output_path(args.output_dir, args.provider, args.model,
                                             args.n_sample, args.seed,
                                             require_citation=args.require_citation,
                                             require_grounding=args.require_grounding,
                                             oversample_pool=oversample_pool, top_k=args.top_k,
                                             sample_split=args.sample_split, corpus=args.corpus,
                                             token_chunk_limit=args.token_chunk_limit, leakage_mode=leakage_mode,
                                             rerank=args.rerank))
        log(f"[config] output auto-generated dari provider='{args.provider}' "
              f"model='{args.model}' -> '{args.output}'")

    if not args.questions_parquet or not args.answers_parquet:
        log("[ERROR] QUESTIONS_PARQUET dan ANSWERS_PARQUET harus diset di .env "
              "(atau lewat --questions-parquet/--answers-parquet)")
        sys.exit(1)

    log(f"[config] questions_parquet = {args.questions_parquet}")
    log(f"[config] answers_parquet   = {args.answers_parquet}")
    log(f"[config] output            = {args.output}")
    log(f"[config] n_sample={args.n_sample} seed={args.seed} "
          f"provider={args.provider} model={args.model}")
    log(f"[config] corpus={args.corpus}"
        + (f" index_pool={args.index_pool}" if args.corpus == CORPUS_LEGACY else "")
        + f" top_k={args.top_k} token_chunk_limit={args.token_chunk_limit} embed_model={args.embed_model}")
    log(f"[config] require_citation={args.require_citation} "
          f"({'[SO-<id>] labels + citation instruction, format sama dgn Kondisi C' if args.require_citation else 'RAG konvensional tanpa instruksi sitasi'})")
    if args.require_citation:
        log(f"[config] require_grounding={args.require_grounding} "
              f"({'B-grounded -- instruksi BYTE-IDENTICAL dgn Kondisi C/D' if args.require_grounding else 'B-plain -- citation-only, tanpa constraint grounding'})")

    llm_client, call_llm_fn = get_llm_client(args.provider, args.model, log=log, with_meta=True)

    con = duckdb.connect()

    # --- 1-4: sample pertanyaan evaluasi + ground truth (identik Kondisi A) ---
    candidates = get_candidate_questions(con, args.questions_parquet, args.answers_parquet,
                                          oversample_pool, args.seed)
    candidates = filter_by_token_limit(candidates)
    if args.sample_split == "test":
        sample_df = sample_questions(candidates, args.n_sample, args.seed)
    else:
        from llm.sample_split import sample_questions_split
        sample_df = sample_questions_split(candidates, args.n_sample, args.seed, args.sample_split, args.dev_offset)
        log(f"[3/8] sample_split='{args.sample_split}': {len(sample_df)} pertanyaan dari posisi "
            f"{args.dev_offset}..{args.dev_offset + args.n_sample - 1} (1-based) permutasi tetap seed={args.seed}")

    # frozen sample-ID list (llm/sample_ids/, llm/sample_split.verify_sample)
    try:
        sample_check = verify_sample(sample_df["Id"], args.sample_split, args.n_sample, args.dev_offset)
    except SampleMismatchError as e:
        log(f"[ERROR] {e}")
        sys.exit(2)
    log(f"[sample] {sample_check['n_checked']} {args.sample_split} questions == frozen list {sample_check['file']}")

    accepted_ids = sample_df["AcceptedAnswerId"].dropna().unique().tolist()
    answers_df = get_accepted_answers(con, args.answers_parquet, accepted_ids)
    sample_df = sample_df.merge(answers_df, on="AcceptedAnswerId", how="left")

    missing_answer = sample_df["AcceptedAnswerBody"].isna().sum()
    if missing_answer:
        log(f"      [WARN] {missing_answer} pertanyaan tidak ketemu accepted answer-nya "
              f"di Answers parquet -- SEHARUSNYA jarang terjadi setelah semi-join di Step 1.")
    sample_df = sample_df.dropna(subset=["AcceptedAnswerBody"]).reset_index(drop=True)

    corpus_meta = {}
    if args.corpus == CORPUS_KG:
        # --- 5-6: korpus KG -- index FAISS + kg_answers.parquet yang dibangun
        # offline (build_kg_answer_index.py). TIDAK ada Neo4j di sini; leakage
        # exclusion dilakukan per query di process_sample().
        log(f"[5/8] Korpus KG ({corpus_dir_name(args.token_chunk_limit)}) -- leakage exclusion per query.")
        log(f"[6/8] Load model embedding ({args.embed_model}, device=cpu seperti Kondisi C)...")
        from sentence_transformers import SentenceTransformer
        embed_model = SentenceTransformer(args.embed_model, device="cpu")
        from llm.b_rag.kg_corpus import load_kg_answer_index
        index = load_kg_answer_index(args.index_cache_dir, args.token_chunk_limit, args.embed_model, log=log)
        meta_df = None
        corpus_meta = {"corpus_cache_key": index.cache_key, "corpus_ids_sha256": index.manifest["ids_sha256"],
                       "corpus_n_vectors": index.ntotal}
    else:
        # --- 5: bangun korpus retrieval legacy (exclude leakage global) + chunking ---
        eval_question_ids = sample_df["Id"].astype(int).tolist()
        corpus_df = build_retrieval_corpus(
            con, args.questions_parquet, args.answers_parquet, args.index_pool, args.seed,
            exclude_question_ids=eval_question_ids, exclude_answer_ids=accepted_ids,
        )
        chunk_df = chunk_corpus(corpus_df, args.token_chunk_limit)

        # --- 6: load embedding model + build/load index FAISS ---
        log(f"[6/8] Load model embedding ({args.embed_model})...")
        from sentence_transformers import SentenceTransformer
        embed_model = SentenceTransformer(args.embed_model)

        index, meta_df = build_or_load_faiss_index(
            chunk_df, embed_model, Path(args.index_cache_dir),
            args.index_pool, args.token_chunk_limit, args.embed_model, args.rebuild_index,
        )

    # --- Resume support: baca Id yang sudah pernah diproses ---
    from llm.manifest import compute_config_hash
    config = build_config(args.provider, args.model, args.n_sample, args.seed, oversample_pool,
                           args.top_k, args.require_citation, args.require_grounding, args.sample_split,
                           args.corpus, args.token_chunk_limit, leakage_mode, rerank=args.rerank)
    neo4j_handle = None
    if args.rerank:
        from llm.c_graphrag.c_graphrag import connect_neo4j
        neo4j_handle = connect_neo4j(log)
        log(f"[config] rerank={args.rerank} ({RERANK_LABELS[args.rerank]}): B top-{RERANK_POOL} -> top-{args.top_k} by the "
            "C v5 trust formula (weights from Neo4j)")
    leakage = LeakageContext.from_mode(leakage_mode)
    log(f"[config] leakage mode = {leakage_mode} (llm/common/leakage.py)")
    config_hash = compute_config_hash(config)
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    from llm.common.resume import ResumeRefused, prepare_resume
    try:  # official cells: refuse a resume under another commit / frozen hash; cut a torn last line; gate on config_hash only
        already_done = prepare_resume(output_path, config_hash, args.sample_split, log)
    except ResumeRefused as e:
        log(f"[ERROR] {e}")
        sys.exit(2)
    if already_done:
        log(f"      [resume] {len(already_done)} pertanyaan sudah diproses sebelumnya, akan dilewati")

    # --- 7-8: retrieval + prompting + similarity scoring ---
    log(f"[7/8] Retrieval top-{args.top_k} + prompting {args.model} untuk "
          f"{len(sample_df)} pertanyaan...")

    provenance = run_provenance(sample_check=sample_check, leakage_mode=leakage_mode,
                                b_index=index if args.corpus == CORPUS_KG else None)  # manifest (llm/common/provenance.py)
    process_sample(sample_df, llm_client, call_llm_fn, embed_model, index, meta_df, args.top_k,
                    args.model, output_path, already_done, require_citation=args.require_citation,
                    require_grounding=args.require_grounding,
                    log_full_candidates=args.log_full_candidates,
                    config=config, config_hash=config_hash, leakage=leakage, run_id=run_id,
                    rerank=args.rerank, neo4j_handle=neo4j_handle)
    if neo4j_handle:
        neo4j_handle[0].close()

    log("[8/8] Selesai memproses seluruh sample.")

    # --- Ringkasan akhir (pola sama dgn Kondisi A) ---
    file_exists = output_path.exists()
    file_size = output_path.stat().st_size if file_exists else -1
    log(f"[debug] Cek file output: exists={file_exists} "
          f"absolute_path={output_path.resolve()} size_bytes={file_size}")
    if not file_exists or file_size == 0:
        log("\n[ERROR] Tidak ada hasil tersimpan sama sekali -- cek pesan [FAIL]/[FAIL-WRITE] di atas.")
        history_path = append_run_history({
            "run_id": run_id,
            "prompt_version": PROMPT_VERSION,
            "run_started_at": run_started_at.isoformat(),
            "condition": "B",
            "status": "no_results",
            "provider": args.provider,
            "model": args.model,
            "n_sample_target": args.n_sample,
            "seed": args.seed,
            "sample_split": args.sample_split,
            "oversample_pool": oversample_pool,
            "log_full_candidates": args.log_full_candidates,
            "corpus": args.corpus,
            **corpus_meta,
            "leakage_mode": leakage_mode,
            "index_pool": args.index_pool if args.corpus == CORPUS_LEGACY else None,
            "top_k": args.top_k,
            **({"rerank": args.rerank} if args.rerank else {}),
            "config_hash": config_hash,
            "output_path": str(output_path),
            "log_path": str(log_path),
            "duration_sec": round((datetime.now(timezone.utc) - run_started_at).total_seconds(), 1),
        })
        log(f"[logging] Ringkasan run (gagal) dicatat -> {history_path}")
        run_label = (RERANK_LABELS[args.rerank] if args.rerank else (("B-grounded" if args.require_grounding else "B-plain") if args.require_citation else "B")) + dev_tag
        finished_at = datetime.now(timezone.utc)
        manifest_path = write_manifest(
            output_path, run_id=run_id, provenance=provenance, run_label=run_label, status="failed",
            config=config, config_hash=config_hash, log_path=str(log_path),
            started_at_utc=run_started_at.isoformat(), finished_at_utc=finished_at.isoformat(),
            item_counts={"attempted": args.n_sample, "succeeded": 0, "failed": args.n_sample},
            prompt_version=PROMPT_VERSION,
        )
        log(f"[logging] Manifest (gagal) ditulis -> {manifest_path}")
        return

    results_df = pd.read_json(output_path, lines=True)
    if "cosine_similarity" not in results_df.columns or len(results_df) == 0:
        log("\n[ERROR] File hasil ada tapi tidak berisi record valid.")
        history_path = append_run_history({
            "run_id": run_id,
            "prompt_version": PROMPT_VERSION,
            "run_started_at": run_started_at.isoformat(),
            "condition": "B",
            "status": "no_valid_records",
            "provider": args.provider,
            "model": args.model,
            "n_sample_target": args.n_sample,
            "seed": args.seed,
            "sample_split": args.sample_split,
            "oversample_pool": oversample_pool,
            "log_full_candidates": args.log_full_candidates,
            "corpus": args.corpus,
            **corpus_meta,
            "leakage_mode": leakage_mode,
            "index_pool": args.index_pool if args.corpus == CORPUS_LEGACY else None,
            "top_k": args.top_k,
            **({"rerank": args.rerank} if args.rerank else {}),
            "config_hash": config_hash,
            "output_path": str(output_path),
            "log_path": str(log_path),
            "duration_sec": round((datetime.now(timezone.utc) - run_started_at).total_seconds(), 1),
        })
        log(f"[logging] Ringkasan run (gagal) dicatat -> {history_path}")
        run_label = (RERANK_LABELS[args.rerank] if args.rerank else (("B-grounded" if args.require_grounding else "B-plain") if args.require_citation else "B")) + dev_tag
        finished_at = datetime.now(timezone.utc)
        manifest_path = write_manifest(
            output_path, run_id=run_id, provenance=provenance, run_label=run_label, status="failed",
            config=config, config_hash=config_hash, log_path=str(log_path),
            started_at_utc=run_started_at.isoformat(), finished_at_utc=finished_at.isoformat(),
            item_counts={"attempted": args.n_sample, "succeeded": 0, "failed": args.n_sample},
            prompt_version=PROMPT_VERSION,
        )
        log(f"[logging] Manifest (gagal) ditulis -> {manifest_path}")
        return

    log("\n" + "=" * 70)
    log("RINGKASAN HASIL KONDISI B (Conventional RAG)")
    log("=" * 70)
    log(f"Total pertanyaan diproses : {len(results_df)}")
    log(f"Cosine similarity rata-rata: {results_df['cosine_similarity'].mean():.4f}")
    log(f"Cosine similarity median   : {results_df['cosine_similarity'].median():.4f}")
    log(f"% similarity > 0.5         : {(results_df['cosine_similarity'] > 0.5).mean()*100:.1f}%")

    latency_summary = {}
    if "retrieval_latency_sec" in results_df.columns:
        avg_latency = results_df["retrieval_latency_sec"].mean()
        log(f"Retrieval latency rata-rata: {avg_latency:.3f}s")
        latency_summary = {"avg_retrieval_latency_sec": round(float(avg_latency), 3)}

    citation_summary = {}
    if args.require_citation and "has_valid_citation" in results_df.columns:
        pct_citation = results_df["has_citation"].mean() * 100
        pct_valid_citation = results_df["has_valid_citation"].mean() * 100
        log(f"% jawaban dgn >=1 kutipan format cocok  : {pct_citation:.1f}%")
        log(f"% jawaban dgn >=1 kutipan VALID (NF2)   : {pct_valid_citation:.1f}% "
            f"(pembanding langsung terhadap Kondisi C)")

        # Reporting TAMBAHAN di luar definisi NF2 -- lihat docs/
        # NF2_ROOT_CAUSE_PLACEHOLDER_CITATIONS.md.
        citation_report = compute_citation_report(results_df.to_dict("records"))
        log(f"  -- 3-way split: valid={citation_report['pct_valid']}% / "
            f"no_citation={citation_report['pct_no_citation']}% / "
            f"invalid_only={citation_report['pct_invalid_only']}%")
        log(f"  -- fabricated citation rate (>=1 invalid token, even if also has a valid one): "
            f"{citation_report['fabricated_citation_rate']}%")
        log(f"  -- citation precision (valid tokens / all citation tokens incl. placeholders): "
            f"{citation_report['citation_precision']}")

        citation_summary = {
            "pct_with_citation": round(float(pct_citation), 1),
            "pct_with_valid_citation": round(float(pct_valid_citation), 1),
            "pct_citation_valid": citation_report["pct_valid"],
            "pct_citation_no_citation": citation_report["pct_no_citation"],
            "pct_citation_invalid_only": citation_report["pct_invalid_only"],
            "fabricated_citation_rate": citation_report["fabricated_citation_rate"],
            "citation_precision": citation_report["citation_precision"],
        }
    log(f"\nHasil lengkap tersimpan -> {output_path}")

    history_path = append_run_history({
        "run_id": run_id,
        "prompt_version": PROMPT_VERSION,
        "run_started_at": run_started_at.isoformat(),
        "condition": "B",
        "status": "success",
        "provider": args.provider,
        "model": args.model,
        "n_sample_target": args.n_sample,
        "n_processed": len(results_df),
        "seed": args.seed,
            "sample_split": args.sample_split,
        "oversample_pool": oversample_pool,
        "n_candidates_after_token_filter": len(candidates),
        "log_full_candidates": args.log_full_candidates,
        "corpus": args.corpus,
        **corpus_meta,
        "leakage_mode": leakage_mode,
        "index_pool": args.index_pool if args.corpus == CORPUS_LEGACY else None,
        "top_k": args.top_k,
        **({"rerank": args.rerank} if args.rerank else {}),
        "token_chunk_limit": args.token_chunk_limit,
        "require_citation": args.require_citation,
        "require_grounding": args.require_grounding,
        "config_hash": config_hash,
        # "grounding" -- field DEDICATED (bukan fusion_mode, yg itu punya
        # arti beda: varian retrieval C uniform/trust_weighted) -- dibaca
        # oleh llm/evaluation/_run_metadata.py & history_service.py utk
        # membangun run_label 3-axis ("B-plain"/"B-grounded",
        # "C-uniform-grounded", dst.) -- lihat docs/PROMPT_PARITY_V3.md
        # dan docs/GROUNDING_FACTOR_UI.md. None kalau require_citation
        # False (varian ketiga B, RAG konvensional, tidak punya axis ini).
        "grounding": (("on" if args.require_grounding else "off") if args.require_citation else None),
        "cosine_similarity_mean": round(float(results_df["cosine_similarity"].mean()), 4),
        "cosine_similarity_median": round(float(results_df["cosine_similarity"].median()), 4),
        "pct_similarity_above_0_5": round(float((results_df["cosine_similarity"] > 0.5).mean() * 100), 1),
        **latency_summary,
        **citation_summary,
        "output_path": str(output_path),
        "log_path": str(log_path),
        "duration_sec": round((datetime.now(timezone.utc) - run_started_at).total_seconds(), 1),
    })
    log(f"[logging] Ringkasan run dicatat -> {history_path}")

    finished_at = datetime.now(timezone.utc)
    if args.require_citation:
        run_label = "B-grounded" if args.require_grounding else "B-plain"
    else:
        run_label = "B"
    run_label = (RERANK_LABELS[args.rerank] if args.rerank else run_label) + dev_tag
    manifest_path = write_manifest(
        output_path, run_id=run_id, provenance=provenance,
        run_label=run_label,
        config=config,
        config_hash=config_hash,
        log_path=str(log_path),
        started_at_utc=run_started_at.isoformat(),
        finished_at_utc=finished_at.isoformat(),
        item_counts={"attempted": args.n_sample, "succeeded": len(results_df),
                     "failed": args.n_sample - len(results_df)},
        prompt_version=PROMPT_VERSION,
        total_tokens=sum_usage_tokens(results_df.to_dict("records")),
    )
    log(f"[logging] Manifest ditulis -> {manifest_path}")


if __name__ == "__main__":
    sys.exit(main())