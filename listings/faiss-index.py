# sumber: llm/b_rag/build_kg_answer_index.py, baris 246-316, commit d00b3a5; llm/b_rag/build_kg_answer_index.py, baris 323-362, commit d00b3a5; llm/b_rag/kg_corpus.py, baris 132-140, commit 43e2f50; llm/b_rag/kg_corpus.py, baris 143-217, commit 43e2f50; llm/common/text.py, baris 1-42, commit d00b3a5
def stage_encode(paths, embed_model_name: str, batch_size: int = DEFAULT_BATCH_SIZE, device: str = "cpu",
                 unit_rows: int = DEFAULT_UNIT_ROWS, threads: int | None = None, stop_after_units: int | None = None,
                 model=None) -> dict:
    """Encode kg_answers.parquet's doc_text. Returns the checkpoint dict.
    `stop_after_units` simulates an interruption (tests / manual check)."""
    import duckdb

    export = read_json(paths.export_manifest)
    n_total, sha = export["n_rows"], export["ids_sha256"]
    paths.embed_dir.mkdir(parents=True, exist_ok=True)
    params = {"embed_model": embed_model_name, "batch_size": batch_size, "device": device, "unit_rows": unit_rows,
              "n_total": n_total, "ids_sha256": sha}

    if paths.encode_checkpoint.exists():
        ckpt = read_json(paths.encode_checkpoint)
        mismatch = {k: (ckpt.get(k), v) for k, v in params.items() if ckpt.get(k) != v}
        if mismatch:
            raise SystemExit(f"[ABORT] encode checkpoint was made with different parameters {mismatch} -- "
                             f"delete {paths.embed_dir} to start over, or rerun with the original values.")
        mode = "r+"
        log(f"[encode] resume dari checkpoint: {ckpt['next_row']:,}/{n_total:,} (last_id={ckpt['last_id']})")
    else:
        ckpt = {**params, "next_row": 0, "last_id": -1, "started_at_utc": _now(), "encode_sec": 0.0}
        mode = "w+"
    if ckpt["next_row"] >= n_total:
        log("[encode] sudah lengkap.")
        return ckpt

    emb_mm = np.memmap(paths.embeddings, dtype="float32", mode=mode, shape=(n_total, EMBED_DIM))
    ids_mm = np.memmap(paths.embed_ids, dtype="int64", mode=mode, shape=(n_total,))
    if model is None:
        if threads:
            import torch

            torch.set_num_threads(threads)
        model = _load_model(embed_model_name, device)
    con = duckdb.connect()
    parquet_sql = str(paths.parquet).replace("'", "''")
    row, last_id, units_done = ckpt["next_row"], ckpt["last_id"], 0
    t0 = time.time()
    while row < n_total:
        df = con.execute(
            f"SELECT answer_id, doc_text FROM read_parquet('{parquet_sql}') "
            f"WHERE answer_id > ? ORDER BY answer_id LIMIT ?", [last_id, unit_rows]
        ).df()
        if df.empty:
            break
        n = len(df)
        emb_mm[row:row + n] = encode_texts(model, df["doc_text"].tolist(), batch_size, device)
        ids_mm[row:row + n] = df["answer_id"].to_numpy(dtype="int64")
        emb_mm.flush()
        ids_mm.flush()
        row += n
        last_id = int(df["answer_id"].iloc[-1])
        ckpt.update(next_row=row, last_id=last_id, encode_sec=round(ckpt["encode_sec"] + time.time() - t0, 1),
                    updated_at_utc=_now(), peak_rss_mb=max(ckpt.get("peak_rss_mb", 0), peak_rss_mb()))
        t0 = time.time()
        write_json_atomic(paths.encode_checkpoint, ckpt)
        units_done += 1
        if units_done % 10 == 0 or row >= n_total:
            rate = row / ckpt["encode_sec"] if ckpt["encode_sec"] else 0
            log(f"[encode] {row:,}/{n_total:,} ({rate:.0f} teks/detik kumulatif, "
                f"ETA ~{(n_total - row) / rate / 60 if rate else float('nan'):.1f} menit, peak RSS {peak_rss_mb()} MB)")
        if stop_after_units is not None and units_done >= stop_after_units:
            log(f"[encode] berhenti setelah {units_done} unit (--stop-after-units).")
            break
    del emb_mm, ids_mm
    if row >= n_total:
        ckpt["finished_at_utc"] = _now()
        write_json_atomic(paths.encode_checkpoint, ckpt)
    return ckpt

def stage_index(paths, add_chunk: int = 65536) -> dict:
    import duckdb
    import faiss
    import pyarrow.parquet as pq

    export = read_json(paths.export_manifest)
    ckpt = read_json(paths.encode_checkpoint)
    n_total, sha = export["n_rows"], export["ids_sha256"]
    if ckpt["next_row"] < n_total or ckpt.get("ids_sha256") != sha:
        raise SystemExit(f"[ABORT] encoding incomplete ({ckpt['next_row']:,}/{n_total:,}) or for another export.")
    t0 = time.time()
    ids_mm = np.memmap(paths.embed_ids, dtype="int64", mode="r", shape=(n_total,))
    if ids_sha256(ids_mm) != sha:
        raise SystemExit("[ABORT] embedding id order != kg_answers.parquet id order.")
    emb_mm = np.memmap(paths.embeddings, dtype="float32", mode="r", shape=(n_total, EMBED_DIM))
    index = faiss.IndexFlatIP(EMBED_DIM)
    for i in range(0, n_total, add_chunk):
        index.add(np.ascontiguousarray(emb_mm[i:i + add_chunk]))
    faiss.write_index(index, str(paths.index(sha)))

    con = duckdb.connect()
    meta = con.execute(
        f"SELECT answer_id, question_id, is_accepted FROM read_parquet('{str(paths.parquet).replace(chr(39), chr(39) * 2)}') "
        f"ORDER BY answer_id"
    ).fetch_arrow_table()
    if not np.array_equal(meta.column("answer_id").to_numpy(), np.asarray(ids_mm)):
        raise SystemExit("[ABORT] meta answer_id order != embedding order.")
    pq.write_table(meta, paths.index_meta(sha), compression="zstd")
    manifest = {
        "cache_key": paths.key(sha), "corpus_version": CORPUS_VERSION, "index_type": "IndexFlatIP",
        "metric": "inner product over L2-normalized vectors (= cosine)", "n_vectors": int(index.ntotal),
        "dim": EMBED_DIM, "ids_sha256": sha, "embed_model": ckpt["embed_model"],
        "encode": {k: ckpt[k] for k in ("batch_size", "device", "unit_rows", "encode_sec")},
        "token_chunk_limit": export["token_chunk_limit"], "built_at_utc": _now(),
        "index_sec": round(time.time() - t0, 1), "index_bytes": paths.index(sha).stat().st_size,
        "peak_rss_mb": peak_rss_mb(),
    }
    write_json_atomic(paths.index_manifest(sha), manifest)
    log(f"[index] {index.ntotal:,} vektor -> {paths.index(sha)} ({manifest['index_bytes'] / 1e6:.0f} MB)")
    return manifest

def encode_query(embed_model, query_text: str) -> np.ndarray:
    """Same computation as c_graphrag.embed_query(): one text per encode
    call, float32, numpy L2-normalization -- on CPU, as C loads its model
    (device pinned here because the dashboard shares a default-device
    model between A and B)."""
    emb = embed_model.encode([query_text], convert_to_numpy=True, device="cpu").astype("float32")
    norm = np.linalg.norm(emb, axis=1, keepdims=True)
    norm[norm == 0] = 1e-9
    return emb / norm

class KGAnswerIndex:
    """Runtime view of the built corpus: FAISS IndexFlatIP + id arrays +
    kg_answers.parquet for text. No Neo4j."""

    def __init__(self, paths: CorpusPaths, index, answer_ids: np.ndarray, question_ids: np.ndarray,
                 manifest: dict, con=None):
        import duckdb

        self.paths = paths
        self.index = index
        self.answer_ids = answer_ids
        self.question_ids = question_ids
        self.manifest = manifest
        self.cache_key = paths.key(manifest["ids_sha256"])
        self._con = con or duckdb.connect()
        self._parquet_sql = str(paths.parquet).replace("'", "''")

    @property
    def ntotal(self) -> int:
        return int(self.index.ntotal)

    def thread_answer_ids(self, question_ids) -> dict:
        """question_id -> every answer_id of that thread in kg_answers.parquet
        (the per-query exclusion set's answer half)."""
        qids = [int(q) for q in question_ids]
        if not qids:
            return {}
        df = self._con.execute(
            f"SELECT question_id, answer_id FROM read_parquet('{self._parquet_sql}') "
            f"WHERE question_id IN ({','.join(map(str, qids))}) ORDER BY answer_id"
        ).df()
        out = {q: [] for q in qids}
        for q, a in zip(df["question_id"], df["answer_id"]):
            out[int(q)].append(int(a))
        return out

    def search(self, query_emb: np.ndarray, top_k: int, exclusion=None, stats: dict | None = None) -> list[tuple[int, float]]:
        """Top-k (row, score) with the exclusion applied BEFORE the cut:
        over-fetch top_k + |excluded answers| + 5 (every answer of every
        excluded question is in exclusion.answer_ids, so at most that many
        hits can be dropped), widen further if needed, filter, cut to top_k.
        Fewer than top_k only if the whole corpus runs out. `stats`
        (optional): stats["n_hits_filtered"] = hits dropped by the exclusion
        in the pass that produced the result."""
        n_excl = len(exclusion.answer_ids) if exclusion is not None else 0
        fetch = min(self.ntotal, top_k + n_excl + 5)
        while True:
            scores, rows = self.index.search(np.ascontiguousarray(query_emb, dtype="float32"), fetch)
            kept, dropped = [], 0
            for score, row in zip(scores[0], rows[0]):
                if row == -1:
                    continue
                if exclusion is not None and exclusion.excludes(self.question_ids[row], self.answer_ids[row]):
                    dropped += 1
                    continue
                kept.append((int(row), float(score)))
                if len(kept) >= top_k:
                    break
            if stats is not None:
                stats["n_hits_filtered"] = dropped
            if len(kept) >= top_k or fetch >= self.ntotal:
                return kept
            fetch = min(self.ntotal, fetch * 2)

    def fetch_docs(self, answer_ids: list[int]) -> dict:
        """answer_id -> row dict (question_id, question_title, doc_text,
        is_accepted) from kg_answers.parquet."""
        if not answer_ids:
            return {}
        df = self._con.execute(
            f"SELECT answer_id, question_id, question_title, doc_text, is_accepted "
            f"FROM read_parquet('{self._parquet_sql}') "
            f"WHERE answer_id IN ({','.join(str(int(a)) for a in answer_ids)})"
        ).df()
        return {int(r["answer_id"]): r for r in df.to_dict("records")}

"""Text representations shared by Conditions B and C (reports/b_corpus_parity.md).

- build_query_text(): the retrieval query text. Byte-identical to the
  expression Condition C (and D) has always used in its embed_query()
  fallback, f"{Title} {str(Body)[:1000]}", which is also the format
  01_data_cleaning/11_densify_embedding_similarity.py encoded every
  Question with (title + " " + body[:1000]). The ONE difference between the
  two: script 11 maps a NULL title/body to "" (`r["title"] or ""`), this
  function -- like C -- formats it as "None". No evaluation question has a
  NULL title or body (checked on the dev split), so the two agree wherever
  it matters; kept as C has it so C's behaviour does not change.
- answer_doc_text(): one answer as a retrieval document,
  f"Q: {question title}\nA: {answer body}" -- the text C builds per
  candidate in fuse_and_rank() and B indexes per answer.
- truncate_doc_text(): cut a document to its first `token_chunk_limit`
  cl100k_base tokens (moved here unchanged from c_graphrag._truncate_doc_text).
"""

QUERY_BODY_CHARS = 1000
TOKENIZER_NAME = "cl100k_base"


def build_query_text(title, body) -> str:
    return f"{title} {str(body)[:QUERY_BODY_CHARS]}"


def answer_doc_text(question_title, answer_body) -> str:
    return f"Q: {question_title}\nA: {answer_body}"


def truncate_doc_text(enc, doc_text: str, token_chunk_limit: int) -> str:
    token_ids = enc.encode(doc_text)
    if len(token_ids) > token_chunk_limit:
        return enc.decode(token_ids[:token_chunk_limit])
    return doc_text


def get_tokenizer():
    import tiktoken

    return tiktoken.get_encoding(TOKENIZER_NAME)

