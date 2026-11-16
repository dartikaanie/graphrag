# 04 — Cakupan timer latensi retrieval (B vs C)

Dibaca dari kode; nomor baris sesuai kondisi repositori saat audit.

## Batas timer

| | Mulai | Berhenti |
|---|---|---|
| **B** `llm/b_rag/b_condition_b_rag.py` | baris 604 `t_retrieval_start = time.time()` (baris 601 `t_query_start` untuk end-to-end, sebelum `leakage.exclusion_for` di baris 602) | baris 613 `retrieval_latency = time.time() - t_retrieval_start` |
| **C** `llm/c_graphrag/c_graphrag.py` | baris 1306 `t_query_start = time.time()` (satu timer dipakai untuk retrieval dan end-to-end) | baris 1401 `retrieval_latency = time.time() - t_query_start` |
| A `llm/a_pure_llm/a_baseline_replication.py` | tidak ada retrieval; end-to-end mulai baris 373 | — |

Akhir end-to-end ketiganya: `t_answer_end` tepat setelah `call_llm_fn` kembali (B baris 639, C baris 1466, A baris 378); sitasi dan cosine similarity sesudahnya tidak termasuk dalam `end_to_end_latency_sec`.

## Tabel langkah × kondisi

| Langkah | B (timer 604–613) | C (timer 1306–1401) | Kutipan / lokasi |
|---|---|---|---|
| Pembuatan teks kueri | **Termasuk** | Tidak (hanya jalur cadangan) | B 606 `query_text = build_query_text(row["Title"], row["Body"])`; C 1324–1325 hanya jika `qid not in id_to_row` |
| **Embedding kueri** (MiniLM, CPU) | **Termasuk** | **Tidak** | B 607 `query_emb = encode_query(embed_model, query_text)` (`kg_corpus.py:132`, `embed_model.encode(..., device="cpu")`); C 1322 `query_emb = query_vector(faiss_embeddings, id_to_row[qid])` = salinan satu baris memmap vektor yang sudah dihitung (`llm/common/question_index.py:32`) |
| Pencarian FAISS pada korpus jawaban | Termasuk | Termasuk | B 608 `retrieve_context_kg` → `kg.search` (`b_condition_b_rag.py:489–498`, `kg_corpus.py:179`); C 1330 `select_answer_level_anchors(kg_index, ...)` memanggil `kg.search` yang sama (`llm/common/anchors.py:103`) |
| Pengambilan teks jawaban | Termasuk, **DuckDB** dari parquet | Termasuk, **Neo4j** | B `kg.fetch_docs` (`kg_corpus.py:207`, `read_parquet`); C 1332 `fetch_answer_pool(driver, ...)` (Cypher, `c_graphrag.py:652`) |
| Graph traversal (1–2 hop) | Tidak ada | **Termasuk** | C 1350 `traverse_graph(...)` |
| Semantic expansion | Tidak ada | **Termasuk** | C 1359 `semantic_expansion(...)` (pencarian pada indeks FAISS pertanyaan + Neo4j) |
| Embedding teks kandidat (kesamaan terhadap kueri, alpha ranking) | Tidak ada | **Termasuk** (cache SQLite; encode hanya jika cache-miss) | C 1133 `compute_candidate_similarities(...)` di dalam `fuse_and_rank` (1382); encode di `c_graphrag.py:931` |
| Fusi / pemeringkatan | Tidak ada (urutan hasil pencarian) | **Termasuk** | C 1382 `fuse_and_rank(...)` |
| Packing konteks (chunk, cap top-K) | Tidak termasuk | **Termasuk** (komentar baris 1380 "Fusi + rerank + chunking + cap top-K") | B `build_rag_messages` baris 633 setelah timer; C `build_graphrag_messages` baris 1461 setelah timer (hanya prompt, bukan chunking) |
| Pembuatan exclusion set kebocoran (`leakage.exclusion_for`) | Tidak (baris 602 sebelum 604) | **Termasuk** (baris 1310 sesudah 1306) | selisih kecil, diperkirakan jauh di bawah 0,1 detik tetapi tidak terukur dari data |
| Panggilan LLM | Tidak | Tidak | di luar timer retrieval; masuk `generation_latency_sec` |

## Kesimpulan cakupan

- Cakupan **tidak sebanding**. B memasukkan embedding kueri; C tidak (vektor kueri diambil dari memmap). C memasukkan traversal, ekspansi, embedding kandidat, fusi dan pengambilan teks via Neo4j; B tidak.
- C melakukan pencarian `kg.search` yang sama dengan B, jadi secara desain kerja C ⊇ kerja B **kecuali embedding kueri**. Angka retrieval C seharusnya ≥ angka B pada kondisi mesin yang sama. Itu yang teramati pada median (`02_sebaran.csv`: B 0,345 detik; C-Acc 1,1955; C-Acc+Vote 0,943), bukan pada rata-rata.
- Penghitungan ulang yang menyamakan cakupan **tidak mungkin dari data yang ada**: tidak ada sub-timer (embedding kueri B, lama `kg.search`, `fetch_docs`, traversal, ekspansi) yang tersimpan. Perbandingan retrieval B vs C dinyatakan **tidak sebanding secara langsung**; yang dapat dibandingkan hanya cakupan penuh masing-masing apa adanya.
- Uji tidak langsung kepekaan terhadap panjang kueri (`08_generasi_token.csv`): korelasi Spearman retrieval vs `n_tokens` pertanyaan B 0,0260; C-Acc 0,0008; C-Acc+Vote 0,0031. Tidak memberi bukti biaya embedding yang bergantung panjang teks (kemungkinan karena MiniLM memotong input pada panjang maksimum, sehingga biayanya hampir konstan); uji ini **tidak informatif** untuk H-c.
- Catatan: apakah semua 384 pertanyaan memakai jalur memmap di C (bukan `embed_query`) tidak diperiksa per pertanyaan; kode (komentar baris 1315–1320) menyatakan jalur memmap adalah kasus normal.
