# sumber: 01_data_cleaning/10_densify_tag_cooccurrence.py, baris 94-100, commit 7da6fae; 01_data_cleaning/10_densify_tag_cooccurrence.py, baris 217-319, commit 7da6fae; 01_data_cleaning/10_densify_tag_cooccurrence.py, baris 390-402, commit 7da6fae; 01_data_cleaning/11_densify_embedding_similarity.py, baris 100-107, commit cc29b33; 01_data_cleaning/11_densify_embedding_similarity.py, baris 310-418, commit cc29b33
LOG_DIR = Path("logs")
DEFAULT_MAX_DF = 200  # the value of the final graph (run 20260830T073110Z); earlier tuning runs used 10000/1000/500
DEFAULT_JACCARD_THRESHOLD = 0.6  # the value of the final graph (earlier tuning runs: 0.3 / 0.5)
DEFAULT_TOP_K = 20
DEFAULT_TRUST_WEIGHT = 0.6  # "menengah" -- di antara IS_RELATED_TO (1.0/cosine) dan EMBED_SIM (rencana lebih rendah)
DEFAULT_MAX_CANDIDATE_PAIRS = 500_000_000
BATCH_SIZE_DEFAULT = 2000

def compute_tag_cooccurrence(con: duckdb.DuckDBPyConnection, tagged_with: pd.DataFrame,
                              max_df: int, jaccard_threshold: float, top_k: int,
                              max_candidate_pairs: int, confirm_large_join: bool,
                              logger) -> pd.DataFrame:
    con.register("tagged_with_raw", tagged_with)

    step_local = "[tag-freq]"
    con.execute("""
        CREATE OR REPLACE TABLE tag_freq AS
        SELECT tag_name, COUNT(DISTINCT question_id) AS df
        FROM tagged_with_raw
        GROUP BY tag_name
    """)
    n_tags_total = con.execute("SELECT COUNT(*) FROM tag_freq").fetchone()[0]
    n_tags_informative = con.execute(f"SELECT COUNT(*) FROM tag_freq WHERE df <= {max_df}").fetchone()[0]
    logger.info(f"{step_local} Tag total: {n_tags_total:,} | Tag informatif (df<={max_df:,}): "
                f"{n_tags_informative:,} ({n_tags_informative / n_tags_total * 100:.1f}%)")

    con.execute(f"""
        CREATE OR REPLACE TABLE informative_question_tags AS
        SELECT tw.question_id, tw.tag_name
        FROM tagged_with_raw tw
        JOIN tag_freq tf ON tw.tag_name = tf.tag_name
        WHERE tf.df <= {max_df}
    """)
    con.execute("""
        CREATE OR REPLACE TABLE question_tag_count AS
        SELECT question_id, COUNT(*) AS n_tags
        FROM informative_question_tags
        GROUP BY question_id
    """)
    n_q_eligible = con.execute("SELECT COUNT(*) FROM question_tag_count").fetchone()[0]
    logger.info(f"{step_local} Question dengan >=1 tag informatif: {n_q_eligible:,}")

    # --- Safety check: estimasi upper-bound jumlah directed candidate pair ---
    est = con.execute("""
        SELECT SUM(cnt * (cnt - 1))
        FROM (
            SELECT tag_name, COUNT(*) AS cnt
            FROM informative_question_tags
            GROUP BY tag_name
        )
    """).fetchone()[0] or 0
    logger.info(f"[safety-check] Estimasi upper-bound directed candidate pair: {int(est):,} "
                f"(SUM(df*(df-1)) per tag informatif -- overcount kalau ada tag ganda, aman sbg batas atas)")

    if est > max_candidate_pairs and not confirm_large_join:
        raise SystemExit(
            f"[ABORT] Estimasi candidate pair ({int(est):,}) melebihi --max-candidate-pairs "
            f"({max_candidate_pairs:,}). Self-join sebesar ini berisiko OOM/berjam-jam di RAM 8GB.\n"
            f"  -> SARAN: turunkan --max-df (saat ini {max_df:,}) supaya tag lebih ketat difilter, "
            f"lalu coba lagi dengan --dry-run.\n"
            f"  -> Kalau memang mau lanjut apa adanya, pakai --confirm-large-join (TIDAK disarankan "
            f"untuk percobaan pertama)."
        )

    step_local = "[candidate-pairs]"
    logger.info(f"{step_local} Menjalankan self-join (bisa lama tergantung ukuran estimasi di atas)...")
    t0 = time.time()
    con.execute("""
        CREATE OR REPLACE TABLE tag_pairs AS
        SELECT a.question_id AS src, b.question_id AS dst, COUNT(*) AS intersection
        FROM informative_question_tags a
        JOIN informative_question_tags b
          ON a.tag_name = b.tag_name AND a.question_id != b.question_id
        GROUP BY a.question_id, b.question_id
    """)
    n_pairs = con.execute("SELECT COUNT(*) FROM tag_pairs").fetchone()[0]
    logger.info(f"{step_local} Selesai dalam {time.time() - t0:.1f}s -- {n_pairs:,} pasangan directed "
                f"(sebelum filter Jaccard)")

    step_local = "[jaccard]"
    con.execute(f"""
        CREATE OR REPLACE TABLE tag_jaccard AS
        SELECT tp.src, tp.dst, tp.intersection,
               (c1.n_tags + c2.n_tags - tp.intersection) AS union_size,
               CAST(tp.intersection AS DOUBLE) / (c1.n_tags + c2.n_tags - tp.intersection) AS jaccard
        FROM tag_pairs tp
        JOIN question_tag_count c1 ON tp.src = c1.question_id
        JOIN question_tag_count c2 ON tp.dst = c2.question_id
        WHERE CAST(tp.intersection AS DOUBLE) / (c1.n_tags + c2.n_tags - tp.intersection) >= {jaccard_threshold}
    """)
    n_above_threshold = con.execute("SELECT COUNT(*) FROM tag_jaccard").fetchone()[0]
    logger.info(f"{step_local} Pasangan dengan Jaccard >= {jaccard_threshold}: {n_above_threshold:,}")

    step_local = "[top-k]"
    con.execute(f"""
        CREATE OR REPLACE TABLE tag_cooccur_edges AS
        SELECT src AS question_id, dst AS related_question_id, jaccard
        FROM (
            SELECT src, dst, jaccard,
                   ROW_NUMBER() OVER (PARTITION BY src ORDER BY jaccard DESC, dst) AS rnk
            FROM tag_jaccard
        )
        WHERE rnk <= {top_k}
    """)
    n_final = con.execute("SELECT COUNT(*) FROM tag_cooccur_edges").fetchone()[0]
    n_src_with_edge = con.execute("SELECT COUNT(DISTINCT question_id) FROM tag_cooccur_edges").fetchone()[0]
    logger.info(f"{step_local} Edge TAG_COOCCUR final (cap top-{top_k}/node): {n_final:,} "
                f"dari {n_src_with_edge:,} Question sumber unik")

    result = con.execute("SELECT question_id, related_question_id, jaccard FROM tag_cooccur_edges").fetchdf()
    return result

        step(logger, 4, "Tulis edge TAG_COOCCUR ke Neo4j")
        edges = edges.assign(trust_weight=args.trust_weight)
        write_batched(
            driver, database,
            """
            UNWIND $rows AS row
            MATCH (q1:Question {id: row.question_id}), (q2:Question {id: row.related_question_id})
            MERGE (q1)-[r:TAG_COOCCUR]->(q2)
            SET r.weight = row.trust_weight, r.jaccard = row.jaccard
            """,
            edges, args.batch_size, logger, "TAG_COOCCUR",
        )


EMBED_DIM = 384  # all-MiniLM-L6-v2
DEFAULT_TOP_K = 10
DEFAULT_COSINE_THRESHOLD = 0.7
DEFAULT_TRUST_WEIGHT = 0.4  # "terendah" -- di bawah TAG_COOCCUR (0.6) dan IS_RELATED_TO (1.0/cosine)
BATCH_SIZE_DEFAULT = 2000
PULL_BATCH_SIZE = 5000
ENCODE_BATCH_SIZE = 64
ENCODE_LOG_CHUNK = 20_000

def stage_edges(driver, database, args, logger):
    import faiss

    emb_path = WORKSPACE_DIR / "question_embeddings.f32"
    ids_path = WORKSPACE_DIR / "question_embedding_ids.npy"
    ckpt_path = WORKSPACE_DIR / "embed_checkpoint.json"

    if not (emb_path.exists() and ids_path.exists() and ckpt_path.exists()):
        raise SystemExit(
            "[ABORT] Belum ada embedding tersimpan. Jalankan dulu dengan --stage encode "
            "(atau --stage all)."
        )

    ckpt = json.loads(ckpt_path.read_text())
    n_total = ckpt["next_row"]
    ids_arr = np.load(ids_path)[:n_total]
    embeddings = np.memmap(emb_path, dtype="float32", mode="r", shape=(len(ids_arr), EMBED_DIM))[:n_total]
    embeddings = np.ascontiguousarray(embeddings)
    logger.info(f"Embedding dimuat: {n_total:,} vektor (dim={EMBED_DIM})")

    faiss_index_path = WORKSPACE_DIR / "question_embeddings_ivf.faiss"
    faiss_ids_path = WORKSPACE_DIR / "question_embeddings_ivf_ids.npy"

    if faiss_index_path.exists() and not args.rebuild_index:
        logger.info(f"[faiss] Memuat index dari cache -> {faiss_index_path}")
        index = faiss.read_index(str(faiss_index_path))
        index.nprobe = args.nprobe
        logger.info(f"[faiss] Index dimuat: {index.ntotal:,} vektor, nprobe={args.nprobe} "
                     f"(pakai --rebuild-index kalau embedding berubah)")
    else:
        nlist = max(1, min(4096, int(math.sqrt(n_total)) * 2))
        logger.info(f"[faiss] Membangun IndexIVFFlat (nlist={nlist}, metric=inner-product/cosine "
                    f"krn embedding sudah dinormalisasi)...")
        quantizer = faiss.IndexFlatIP(EMBED_DIM)
        index = faiss.IndexIVFFlat(quantizer, EMBED_DIM, nlist, faiss.METRIC_INNER_PRODUCT)

        train_size = min(n_total, max(nlist * 40, 100_000))
        train_idx = np.random.default_rng(42).choice(n_total, size=train_size, replace=False)
        t0 = time.time()
        index.train(embeddings[train_idx])
        logger.info(f"[faiss] Index trained pada {train_size:,} sampel dalam {time.time() - t0:.1f}s")

        index.add(embeddings)
        index.nprobe = args.nprobe
        logger.info(f"[faiss] Index terisi {index.ntotal:,} vektor, nprobe={args.nprobe}")

        faiss.write_index(index, str(faiss_index_path))
        np.save(faiss_ids_path, ids_arr)
        logger.info(f"[faiss] Index di-cache -> {faiss_index_path} (dipakai ulang oleh "
                     f"12_validate_densification.py & nanti pipeline retrieval Kondisi C)")

    # top_k+1 karena hasil pertama biasanya diri sendiri (exclude di post-processing)
    step_local = "[search]"
    logger.info(f"{step_local} Mencari top-{args.top_k} tetangga per node (cosine >= {args.cosine_threshold})...")
    t0 = time.time()
    search_batch = 10_000
    edge_rows = []
    for i in range(0, n_total, search_batch):
        q_emb = embeddings[i:i + search_batch]
        scores, indices = index.search(q_emb, args.top_k + 1)
        for local_row, (score_row, idx_row) in enumerate(zip(scores, indices)):
            src_id = ids_arr[i + local_row]
            kept = 0
            for score, idx in zip(score_row, idx_row):
                if idx == -1 or idx == i + local_row:
                    continue  # exclude self / hasil kosong
                if score < args.cosine_threshold:
                    continue
                edge_rows.append((int(src_id), int(ids_arr[idx]), float(score)))
                kept += 1
                if kept >= args.top_k:
                    break
        if (i // search_batch) % 20 == 0:
            elapsed = time.time() - t0
            done = min(i + search_batch, n_total)
            rate = done / elapsed if elapsed > 0 else 0
            eta = (n_total - done) / rate if rate > 0 else float("nan")
            logger.info(f"  ... {done:,}/{n_total:,} query selesai ({rate:,.0f}/detik, "
                        f"ETA ~{eta / 60:.1f} menit)")

    edges = pd.DataFrame(edge_rows, columns=["question_id", "related_question_id", "cosine_sim"])
    n_src_with_edge = edges["question_id"].nunique()
    logger.info(f"{step_local} Edge EMBED_SIM ditemukan: {len(edges):,} dari "
                f"{n_src_with_edge:,} Question sumber unik")

    if args.dry_run:
        logger.info("--dry-run aktif: TIDAK menulis ke Neo4j.")
        if len(edges):
            logger.info(f"Contoh 10 edge teratas by cosine_sim:\n"
                        f"{edges.sort_values('cosine_sim', ascending=False).head(10).to_string(index=False)}")
        return

    step(None, 0, "") if False else None
    logger.info("Menulis edge EMBED_SIM ke Neo4j...")
    edges = edges.assign(trust_weight=args.trust_weight)
    write_batched(
        driver, database,
        """
        UNWIND $rows AS row
        MATCH (q1:Question {id: row.question_id}), (q2:Question {id: row.related_question_id})
        MERGE (q1)-[r:EMBED_SIM]->(q2)
        SET r.weight = row.trust_weight, r.cosine_sim = row.cosine_sim
        """,
        edges, args.batch_size, logger, "EMBED_SIM",
    )

    with driver.session(database=database) as session:
        n = session.run("MATCH ()-[r:EMBED_SIM]->() RETURN count(r) AS n").single()["n"]
        logger.info(f"  Neo4j EMBED_SIM: {n:,}")
