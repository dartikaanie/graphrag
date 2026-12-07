# Panduan Code Inti: Fitur, Lokasi, dan Tanya-Jawab

Dokumen belajar untuk menjawab pertanyaan penguji tentang code. Setiap fitur ditulis dengan **lokasi** (`file:baris`), **apa yang dilakukan**, dan **rumusnya** bila ada.
Nomor baris diperiksa pada commit `072d385` (2026-12-08). Kalau code berubah, cari nama fungsinya; nama fungsi lebih stabil daripada nomor baris.

Kondisi yang dilaporkan di tesis: **A**, **B-vec**, **B-Acc**, **C-Acc**, **C-Acc+Vote**. Kondisi D tidak termasuk tesis.

---

## Bagian 1. Peta besar dalam satu halaman

```
Pertanyaan evaluasi (384, ID beku)
  │
  ├─ A : prompt dasar ───────────────────────────────────────────────► LLM (gpt-4o-mini)
  │
  ├─ B-vec : FAISS atas jawaban KG → top-5 ─────────────────────────► prompt grounded ► LLM
  ├─ B-Acc : FAISS top-10 → rerank (1-α)·sim + α·w_acc → top-5 ────► prompt grounded ► LLM
  │
  └─ C-Acc / C-Acc+Vote (C retrieval v5):
       a. anchoring    : pencarian jawaban B → 3 Question anchor + 10 jawaban B
       b. traversal    : 1-hop (jawaban anchor) + 2-hop (anchor → Question terkait → jawaban), berbobot
       c. ekspansi     : judul Question hasil traversal → FAISS → Question tetangga → jawabannya
       d. fusi/ranking : final = (1-α)·sim_norm + α·trust, α = 0,25 → top-5
                                                                    ► prompt grounded ► LLM
  ▼
Jawaban → cek sitasi [SO-id] → cosine vs accepted answer → disimpan (.jsonl + manifest)
  ▼
Panel 3 judge (judge-v2.3, blind) → label per judge → agregasi 2-dari-3 → hallucination rate
```

---

## Bagian 2. Daftar fitur dan lokasi code

### 2.1 Preparation: data dan knowledge graph

| Fitur | Lokasi | Inti |
|---|---|---|
| Merge sumber SORD ke parquet | `01_data_cleaning/3_merge_sord_sources.py`, `3b_dedup_merged_sources.py` | gabung sumber, dedup per `Id` |
| Bangun KG di Neo4j | `01_data_cleaning/7_build_knowledge_graph.py` | node `Question`, `Answer`, `Tag`, `User`; edge ditulis mulai baris ~780 |
| Bobot edge `HAS_ACCEPTED_ANSWER` | `7_build_knowledge_graph.py:787-788` | `r.weight = 1.0` |
| Bobot edge `HAS_ANSWER` | `7_build_knowledge_graph.py:317-334` (`compute_answer_weights`) | min-max skor jawaban per pertanyaan, kosong → 0,5, clip [0,1] |
| Bobot edge `IS_RELATED_TO` (PostLinks) | `7_build_knowledge_graph.py:495-581` (`compute_related_to_weights`) | Duplicate = 1,0; Linked = cosine embedding kedua pertanyaan |
| Edge `TAG_COOCCUR` | `01_data_cleaning/10_densify_tag_cooccurrence.py:95-98, 397-398` | Jaccard tag ≥ 0,6, top-20 per Question, `max_df` 200, bobot tetap **0,6** |
| Edge `EMBED_SIM` | `01_data_cleaning/11_densify_embedding_similarity.py:101-103` | cosine ≥ 0,7, top-10, bobot tetap **0,4** (paling rendah) |
| Validasi densifikasi | `12_validate_densification.py` | log di `logs/*validate_densification.log` |
| Rumus trust (versi `v3-logscore`) | `01_data_cleaning/trust_formulas.py:28-87` | lihat rumus di bawah |
| Menulis `trustScore` ke Neo4j | `01_data_cleaning/14_apply_logscore_trust.py:111-119` (`compute_new_trust`) | memakai `trust_formulas.trust_answer` |
| Bobot `AUTHOR_TRUST` (reputasi) | `trust_formulas.py:76` (`author_weight`), `7_build_knowledge_graph.py:590-599` | `clip(log1p(rep) / log1p(P99_rep), 0, 1)` |

Rumus trust (`trust_formulas.py`):
- `norm_log(s; P99) = clip(log1p(max(s,0)) / log1p(P99), 0, 1)` (baris 57)
- `trustScore_Answer = 0,5·norm_log(score) + 0,3·accepted + 0,2·w_auth` (baris 35-37, 85)
- `trust_Question = 0,7·norm_log(score) + 0,3·minmax(log1p(views))` (baris 33-34, 81)

### 2.2 Preparation: sampel, indeks, dan kebocoran

| Fitur | Lokasi | Inti |
|---|---|---|
| Kandidat pertanyaan dan batas token | `c_graphrag.py:348` (`get_candidate_questions`), `:369` (`filter_by_token_limit`), `TOKEN_LIMIT = 2048` (`:167`) | pertanyaan dengan accepted answer, ≤ 2048 token; blok yang sama ada di A dan B |
| Pembagian split | `llm/sample_split.py:17-23` | test posisi 1-384, dev 385-434, devlarge 435-584, confirm 585-968 |
| Verifikasi sampel beku | `llm/sample_split.py:135` (`verify_sample`), file `llm/sample_ids/*.json` | ID harus sama persis dengan daftar beku, kalau tidak run berhenti |
| Indeks jawaban KG (FAISS) | `llm/b_rag/build_kg_answer_index.py`, `llm/b_rag/kg_corpus.py:143` (`KGAnswerIndex`) | satu baris per Answer: `"Q: <judul>\nA: <isi>"` (`llm/common/text.py:27`), dipotong 400 token, `IndexFlatIP` (exact search) |
| Indeks pertanyaan (FAISS IVF) | `c_graphrag.py:498` (`load_faiss_cache`), `llm/common/question_index.py` | embedding judul+isi Question, dipakai untuk anchor dan ekspansi |
| Model embedding | `c_graphrag.py:168` | `all-MiniLM-L6-v2`, 384 dimensi |
| Himpunan eksklusi kebocoran | `llm/common/leakage.py:117` (`build_exclusion`) | {pertanyaan evaluasi} dan semua jawaban di thread-nya (mode `thread`, Amendment 15) |
| Filter eksklusi | `leakage.py:130` (`filter_excluded`); Cypher `WHERE NOT ... IN $exclude_q/$exclude_a` di setiap query `c_graphrag.py` | diterapkan di **setiap** langkah, bukan hanya di akhir |
| Pemeriksaan akhir kebocoran | `leakage.py:137` (`assert_no_leakage`), dipanggil `c_graphrag.py:1408-1409` | kalau ada item thread sendiri yang lolos, run berhenti dengan `LeakageError` |
| Audit kebocoran | `llm/leakage/audit.py` | laporan di `reports/leakage_audit.md` |

### 2.3 Implementasi: Kondisi A

| Fitur | Lokasi | Inti |
|---|---|---|
| Alur per pertanyaan | `llm/a_pure_llm/a_baseline_replication.py:340` (`process_sample`) | satu panggilan LLM, tanpa retrieval |
| Prompt | `llm/prompts.py:215` (`build_base_messages`), `BASE_SYSTEM_CONTENT` (`:107`) | replikasi Da Silva dkk. (2025) |

### 2.4 Implementasi: Kondisi B (B-vec, B-Acc)

| Fitur | Lokasi | Inti |
|---|---|---|
| Alur per pertanyaan | `llm/b_rag/b_condition_b_rag.py:590` (`process_sample`) | |
| Retrieval B-vec | `b_condition_b_rag.py:489` (`retrieve_context_kg`) → `kg_corpus.py` `KGAnswerIndex.search` | top-5 jawaban KG berdasarkan cosine, eksklusi diterapkan **sebelum** dipotong ke top-k |
| Retrieval B-Acc | `b_condition_b_rag.py:552` (`retrieve_context_kg_reranked`) | top-10 B → ambil bobot accepted dari Neo4j (`fetch_answer_pool`, binary) → rerank |
| Rumus rerank | `b_condition_b_rag.py:532` (`rerank_by_trust`) | `final = (1-α)·minmax(cosine) + α·w`, α = `MAIN_ALPHA` = 0,25 (`llm/c_graphrag/official_params.py:149`) |
| Pilihan varian | `--rerank {acc, acc_vote}` (`b_condition_b_rag.py:527-529, 939`) | tanpa flag = B-vec |
| Prompt | `llm/prompts.py:356` (`build_rag_messages`) | sama persis dengan C (lihat 2.6) |

### 2.5 Implementasi: Kondisi C (C-Acc, C-Acc+Vote), inti tesis

Semua di `llm/c_graphrag/c_graphrag.py`. Alur per pertanyaan ada di `process_sample` (`:1224`); tahap retrieval di baris **1324-1410**.

| Tahap | Fungsi (baris) | Yang dilakukan |
|---|---|---|
| Embedding kueri | `embed_query` (`:526`); atau vektor tersimpan (`:1324-1329`) | embedding dinormalisasi L2 |
| **a. Entity anchoring (v5)** | `select_answer_level_anchors` di `llm/common/anchors.py:103`, dipanggil `:1332-1339` | cari jawaban dengan indeks B → 10 jawaban teratas (`N_B_ANSWERS`, `anchors.py:88`) → 3 Question induk terbaik sebagai anchor (`n_anchor` = 3, `:1858`) |
| Kandidat dari jawaban B | `fetch_answer_pool` (`:656`) | 10 jawaban B ikut masuk pool kandidat dengan bobot jawabannya |
| **b. Penelusuran graf berbobot** | `traverse_graph` (`:565-653`) | 1-hop (`:609-626`) dan 2-hop (`:628-651`), lihat rumus |
| **c. Ekspansi semantik** | `semantic_expansion` (`:777-874`), `_select_answerable_expansion` (`:716`) | ambil s.d. 3 Question hasil traversal sebagai seed (`:811-817`), cari 3 Question tetangga per seed via FAISS (`--n-semantic-expansion` = 3, `:1860`), hanya Question yang punya jawaban (Amendment 9), ambil jawaban 1-hop-nya |
| **d. Fusi dan ranking** | `fuse_and_rank` (`:977-1192`) | dedup per `answer_id`, hitung skor, urutkan, potong top-5 (`--top-k`, `:1855`) |
| Normalisasi similarity | `min_max_normalize` (`:881`), `compute_candidate_similarities` (`:895`) | min-max di dalam pool kandidat; semua sama → 1 |
| Pemotongan teks | `_truncate_doc_text` (dipanggil `:1093, 1134`) | 400 token (`--token-chunk-limit`, `:1857`) |
| Prompt grounded | `llm/prompts.py:234` (`build_graphrag_messages`), dipanggil `:1465` | |
| Sitasi | `llm/citations.py:30` (`extract_citations`), dipanggil `:1480` | |
| Cosine vs accepted answer | `compute_similarity` (`:1209`), dipanggil `:1486` | `util.cos_sim` dengan model yang sama |

**Bobot jawaban per varian** (`_qa_weight_cypher`, `:236-244`; konstanta `:222-227`). Bobot ini dihitung saat query di Cypher; graf tidak diubah.

| Varian | Flag | Bobot jawaban `w(q→a)` |
|---|---|---|
| **C-Acc** | `--binary-trust` | 1,0 jika `HAS_ACCEPTED_ANSWER`, selain itu 0,0 (`:242-243`) |
| **C-Acc+Vote** | `--vote-trust` | `0,7·accepted + 0,3·norm_log(score; P99 = 46)` (`:226-241`) |
| C-v2 (eksploratif) | tanpa flag | 1,0 jika accepted, selain itu `trustScore` (`:244`) |
| C-0 (eksploratif) | `--uniform-trust` | 1,0 untuk semua (`:237-238`) |

**Rumus traversal** (`traverse_graph`):
- 1-hop: `edge_weight = w(anchor→a)` (`:617`).
- 2-hop: `edge_weight = r2.weight × w(q2→a)` (`:640`), dengan `r2` = `IS_RELATED_TO` / `TAG_COOCCUR` / `EMBED_SIM`. Kandidat diurutkan `edge_weight` menurun lalu `a.id`, dibatasi **50** (`:641-642`).

**Rumus fusi** (`fuse_and_rank`):
- `combined_score = w_path·min(edge_weight, 1) + w_intrinsic·trustScore` (`:1043-1044`).
- Untuk v5, pin `w_path = 1,0`, `w_intrinsic = 0,0`, `expansion_cap = 0,4` (`V5_FUSION_PINS`, `:214`), sehingga **trust = edge_weight**.
- Kandidat dari ekspansi: `edge_weight × 0,4` (`:1053`), karena tidak lewat edge graf eksplisit.
- Dedup: satu jawaban yang dicapai lewat beberapa jalur memakai skor tertinggi (`:1118-1122`).
- **Skor akhir: `final = (1 − α)·sim_norm + α·trust`**, α = 0,25 (`:1147`; nilai dari `c_v2_params.json` dan `official_params.MAIN_ALPHA`).
- `sim` = cosine kueri vs teks **yang sudah dipotong** (teks yang benar-benar dilihat LLM) (`:1131-1138`).
- Urutan seri dipecah dengan `answer_id` naik (`:1150`), sehingga hasilnya deterministik.
- Filter net-score v5 (`:1155-1165`) **tidak aktif** di C-Acc dan C-Acc+Vote (`net_score_filter = False` di manifest kedua run).

Konfigurasi run yang tercatat di manifest: retrieval `v5`, α 0,25, `n_anchor` 3, `top_k` 5, `fusion_w_path_trust` 1,0, `expansion_require_answer` true, leakage `thread`, `require_grounding` true, model `gpt-4o-mini`.

### 2.6 Prompt dan sitasi (B dan C sama)

| Fitur | Lokasi | Inti |
|---|---|---|
| Format konteks | `llm/prompts.py:153` (`_format_context_block`) | `[SO-<question_id>] <teks>`; bobot, hop, dan sumber **tidak** ditampilkan ke LLM |
| Instruksi grounding | `prompts.py:109-150` | wajib mengutip label; klaim tanpa dukungan konteks tidak boleh dibuat; konteks kosong → nyatakan tidak ada sumber |
| Versi prompt | `prompts.py:97` (`PROMPT_VERSION = "v3"`) | riwayat di `docs/PROMPT_PARITY_V3.md`, `docs/NF2_ROOT_CAUSE_PLACEHOLDER_CITATIONS.md` |
| Deteksi sitasi | `llm/citations.py:12, 27, 30` | `has_citation` = ada token `[SO...]`; `has_valid_citation` = ID yang dikutip benar-benar ada di konteks yang diberikan |

### 2.7 Evaluasi: LLM-as-Judge

| Fitur | Lokasi | Inti |
|---|---|---|
| Runner panel | `llm/evaluation/judge_panel.py` (`call_judge` `:291`, `judge_record` `:355`) | 3 judge, temperatur 0, JSON mode, retry terbatas |
| Daftar judge (panel-v2) | `llm/evaluation/judge_panel_config.py:115` (`PANEL_V2_JUDGES`) | Llama-3.3-70B-Instruct-Turbo, DeepSeek-V3.2, Qwen3-235B-A22B-Instruct-2507 (via DeepInfra) |
| Prompt dan parser | `llm/evaluation/judge_prompt_v2_3.py` (`build_messages` `:122`, `parse_judgment_v2_3` `:142`) | judge menerima pertanyaan, **accepted answer sebagai referensi**, jawaban kandidat, dan konteks |
| Blinding | `llm/evaluation/judge_blinding.py:95` (`blind_candidate_v3`) | frasa meta yang bisa membocorkan kondisi dinormalisasi |
| Agregasi panel | `llm/evaluation/judge_panel_aggregate.py` | skor ordinal ABSTAIN/FAKTUAL = 0, SEBAGIAN = 1, PENUH = 2; ≥ 2 ABSTAIN → ABSTAIN; selain itu median (= mayoritas 2-dari-3 untuk ya/tidak halusinasi) |
| Hallucination rate | `llm/evaluation/main_cells_report.py:74` (`hallucination_section`) | utama: ABSTAIN dikeluarkan dari penyebut; juga versi ABSTAIN dihitung gagal |
| Uji berpasangan | `results/bab5_fill_in_v2.py:526` (Wilcoxon cosine), `results/bab5_common.py:106` (McNemar eksak) | tanpa koreksi multiplisitas |
| Validasi judge | `llm_validation/` | controlled injection, inter-judge, sensitivitas, test-retest |

### 2.8 Reproduksibilitas

| Fitur | Lokasi | Inti |
|---|---|---|
| Registry run | `llm/run_registry.py`, `results/run_registry.json` | status: `official`, `main`, `post-hoc`, `ablation`, `archived` (`:31-35`) |
| Gate sel utama | `run_registry.py:262-300`, `llm/evaluation/main_cell_gate.py` | run C-Acc/C-Acc+Vote/B-Acc harus cocok dengan pin parameter |
| Manifest per run | `llm/manifest.py` | konfigurasi, commit git, hash, provenance di `.manifest.json` |
| `config_hash` di nama file | `c_graphrag.py:1616` (`build_config`), `:1714` (`build_output_path`) | hash 10 karakter di akhir nama file |
| Parameter beku | `llm/frozen_parameters.py` → `docs/FROZEN_PARAMETERS.md` | 77 parameter beserta lokasinya; test memastikan tetap sinkron |
| Tie-break deterministik | semua query Cypher `ORDER BY ..., a.id ASC`; sort Python `(-skor, answer_id)` | catatan versi v2 di `c_graphrag.py:194-201` |

---

## Bagian 3. Tanya-jawab yang mungkin muncul

### A. Knowledge graph dan trust

**1. Di mana knowledge graph dibangun?**
`01_data_cleaning/7_build_knowledge_graph.py`. Skrip ini membaca parquet SORD dengan DuckDB, menghitung bobot, lalu menulis node (`Question`, `Answer`, `Tag`, `User`) dan edge ke Neo4j dengan `MERGE` bertahap (batched `UNWIND`). Edge tambahan dibuat oleh `10_densify_tag_cooccurrence.py` (`TAG_COOCCUR`) dan `11_densify_embedding_similarity.py` (`EMBED_SIM`).

**2. Apa saja jenis edge dan bobotnya?**
- `HAS_ACCEPTED_ANSWER`: 1,0.
- `HAS_ANSWER`: skor jawaban di-min-max per pertanyaan.
- `IS_RELATED_TO`: Duplicate 1,0; Linked = cosine embedding.
- `TAG_COOCCUR`: 0,6.
- `EMBED_SIM`: 0,4.

Urutannya mencerminkan kekuatan bukti hubungan: link eksplisit dari komunitas > kesamaan tag > kesamaan embedding.

**3. Bagaimana `trustScore` dihitung?**
`trust_formulas.trust_answer` (`trust_formulas.py:85`): `0,5·norm_log(score) + 0,3·accepted + 0,2·w_auth`. `norm_log` memakai log dan dipotong pada persentil 99, supaya beberapa jawaban dengan skor sangat tinggi tidak mendominasi. Nilainya ditulis ke properti `a.trustScore` oleh `14_apply_logscore_trust.py`.

**4. Apakah `trustScore` dipakai di C-Acc dan C-Acc+Vote?**
Tidak secara langsung. C-Acc hanya membaca jenis edge (accepted atau tidak). C-Acc+Vote membaca accepted dan `a.score` (vote). `trustScore` dipakai oleh C-v2 dan C-primary, yang keduanya eksploratif. Fungsi `_trust_col` (`c_graphrag.py:255`) memastikan query mode biner tidak membaca `a.trustScore` sama sekali.

**5. Kenapa P99 = 46 di C-Acc+Vote?**
Itu persentil 99 skor jawaban di KG (Amendment 6), konstanta `VOTE_P99_A` (`c_graphrag.py:226`). Skor ≥ 46 dinormalisasi menjadi 1.

### B. Retrieval Kondisi C

**6. Di mana code penelusuran graf menggunakan bobot diimplementasikan?**
`traverse_graph` di `llm/c_graphrag/c_graphrag.py:565-653`. Ada dua query Cypher:
- **1-hop** (`:609-626`): `(anchor:Question)-[HAS_ACCEPTED_ANSWER|HAS_ANSWER]->(a:Answer)`. Bobotnya bobot jawaban `w(anchor→a)`.
- **2-hop** (`:628-651`): `(anchor)-[IS_RELATED_TO|TAG_COOCCUR|EMBED_SIM]->(q2)-[...]->(a)`. Bobotnya hasil kali `r2.weight × w(q2→a)` (`:640`); kandidat diurutkan dari bobot terbesar dan dibatasi 50.

Bobot jawaban `w` dibuat oleh `_qa_weight_cypher` (`:236`) sesuai varian (C-Acc biner, C-Acc+Vote accepted + vote).

**7. Bagaimana bobot jalur memengaruhi jawaban yang dipilih?**
Bobot jalur menjadi `trust` di `fuse_and_rank`. Dengan pin v5 (`w_path = 1`, `w_intrinsic = 0`), `trust = edge_weight`. Skor akhir `final = 0,75·sim_norm + 0,25·trust` (`:1147`). Jadi relevansi tetap dominan (75%), dan trust menjadi penentu di antara kandidat yang relevansinya mirip.

**8. Kenapa α = 0,25?**
α dipilih pada set dev-large (150 pertanyaan) sebelum run uji (Amendment 19, `docs/DEVLARGE_ALPHA_SELECTION.md`) dan disimpan di `llm/c_graphrag/c_v2_params.json`. C-Acc dan C-Acc+Vote mewarisi nilai ini tanpa dipilih ulang (`official_params.py:149`).

**9. Bagaimana anchor dipilih?**
`select_answer_level_anchors` (`llm/common/anchors.py:103`). Kueri dicari di indeks jawaban B; 10 jawaban teratas diambil; setiap Question induk diberi skor dari jawaban terbaiknya; 3 Question teratas menjadi anchor. Kalau 10 jawaban tidak menghasilkan 3 Question berbeda, pencarian diperdalam sampai 50 jawaban.

**10. Kenapa anchor diambil dari level jawaban, bukan level pertanyaan?**
Pada versi sebelumnya (v3), banyak anchor adalah Question tanpa jawaban, sehingga langkah 1-hop kosong (komentar di `c_graphrag.py:204-207`: hanya 28% anchor dev yang punya jawaban). Anchoring dari jawaban menjamin setiap anchor punya jawaban, dan 10 jawaban B ikut masuk pool kandidat.

**11. Apa itu ekspansi semantik dan di mana?**
`semantic_expansion` (`c_graphrag.py:777`). Judul s.d. 3 Question hasil traversal dipakai sebagai kueri baru ke indeks FAISS pertanyaan; untuk tiap seed diambil 3 Question tetangga yang belum pernah muncul dan masih punya jawaban (`_select_answerable_expansion`, `:716`); jawaban 1-hop-nya menjadi kandidat. Ekspansi tidak menelusuri lebih jauh, supaya latensi terkendali.

**12. Kenapa kandidat ekspansi diberi faktor 0,4?**
Kandidat ekspansi tidak terhubung lewat edge graf eksplisit, jadi trust-nya disamakan dengan tingkat `EMBED_SIM` (0,4), yaitu bukti hubungan paling lemah (`c_graphrag.py:259-263, 1053`).

**13. Bagaimana kalau satu jawaban ditemukan lewat beberapa jalur?**
Dedup per `answer_id`; yang dipakai skor tertinggi (`fuse_and_rank`, `:1118-1122`). Jalur lain tetap dicatat sebagai `alt_paths` di provenance (`llm/common/item_provenance.py`).

**14. Bagaimana similarity dihitung untuk ranking?**
Cosine antara embedding kueri dan teks kandidat yang **sudah dipotong ke 400 token**, yaitu teks yang benar-benar dilihat LLM (`:1131-1138`). Nilainya dinormalisasi min-max di dalam pool kandidat pertanyaan itu (`min_max_normalize`, `:881`). Embedding kandidat di-cache di SQLite (`llm/c_graphrag/embedding_cache.py`).

**15. Apa beda C-Acc dan C-Acc+Vote di code?**
Hanya bobot jawaban di `_qa_weight_cypher` (`:236-244`): C-Acc = accepted 1/0; C-Acc+Vote = 0,7·accepted + 0,3·vote ternormalisasi. Alur, anchor, traversal, ekspansi, α, dan prompt sama.

**16. Apa beda B-Acc dan C-Acc?**
Keduanya memakai bobot accepted yang sama dan rumus `(1-α)·sim_norm + α·w` dengan α = 0,25. B-Acc hanya me-rerank 10 hasil vektor B (`rerank_by_trust`, `b_condition_b_rag.py:532`). C-Acc menambah kandidat dari penelusuran graf dan ekspansi semantik. Selisih B-Acc vs C-Acc mengisolasi kontribusi **graf**; selisih B-vec vs B-Acc mengisolasi kontribusi **trust** tanpa graf.

**17. Apakah hasil retrieval deterministik?**
Ya. Semua query Cypher memakai `ORDER BY ... a.id ASC`; sort Python memakai `(-skor, answer_id)`; sampel memakai seed 42 dan daftar ID beku. Alasannya dicatat di `c_graphrag.py:183-201` (versi v1 sempat tidak stabil karena urutan return Neo4j).

### C. Kebocoran data

**18. Bagaimana mencegah jawaban asli bocor ke konteks?**
Untuk setiap pertanyaan evaluasi dibuat himpunan eksklusi berisi pertanyaan itu dan semua jawabannya (`build_exclusion`, `leakage.py:117`). Eksklusi diterapkan di setiap langkah: pencarian FAISS (`anchor_via_vector_search`, `KGAnswerIndex.search`), setiap query Cypher (`$exclude_q`, `$exclude_a`), dan ekspansi. Setelah ranking, `assert_no_leakage` (`leakage.py:137`) memeriksa ulang dan menghentikan run kalau ada yang lolos.

**19. Kenapa traversal tidak memakai variable-length path `[*1..N]`?**
Karena eksklusi harus diterapkan di setiap node yang dilewati, bukan hanya di titik akhir. Penjelasannya ada di docstring `traverse_graph` (`c_graphrag.py:575-580`).

### D. Prompt dan sitasi

**20. Apakah B dan C mendapat prompt yang sama?**
Ya. Keduanya memakai format konteks yang sama (`_format_context_block`, `prompts.py:153`) dan instruksi grounding yang sama. Bobot, hop, dan sumber kandidat tidak ditampilkan ke LLM, supaya perbedaan hasil berasal dari isi konteks, bukan dari metadata metode retrieval.

**21. Bagaimana sitasi dinilai valid?**
`extract_citations` (`citations.py:30`). Sitasi valid kalau ID `[SO-<id>]` yang ditulis model ada di `question_id` konteks yang benar-benar diberikan. Placeholder seperti `[SO-<id>]` dihitung sebagai percobaan mengutip yang tidak valid.

**22. Apa yang terjadi kalau konteks kosong?**
Prompt grounded meminta model menyatakan bahwa tidak ada sumber yang relevan dan tidak menjawab dari pengetahuan umum (`GROUNDED_EMPTY_CONTEXT`, `prompts.py:145`).

### E. Evaluasi

**23. Bagaimana halusinasi diukur?**
Panel tiga judge (`judge_panel.py`) dengan prompt judge-v2.3. Tiap judge memberi label FAKTUAL, HALUSINASI_SEBAGIAN, HALUSINASI_PENUH, atau ABSTAIN. Label panel dihitung `judge_panel_aggregate.py`: ≥ 2 ABSTAIN → ABSTAIN, selain itu median skor ordinal, setara mayoritas 2-dari-3 untuk ya/tidak halusinasi. Hallucination rate utama = jumlah halusinasi / jumlah jawaban non-ABSTAIN (`main_cells_report.py:74`).

**24. Kenapa memakai tiga judge dari keluarga model berbeda?**
Untuk mengurangi bias satu model, termasuk kemungkinan judge menilai lebih lunak jawaban yang gayanya mirip dengan dirinya. Agreement antar judge dilaporkan (Fleiss' kappa, Krippendorff's alpha) di `results/judge_consistency/` dan `llm_validation/reports/`.

**25. Apakah judge tahu jawaban berasal dari kondisi mana?**
Tidak. Jawaban di-blind (`judge_blinding.py:95`) dan setiap kondisi dinilai dengan prompt yang sama. Kunci pemetaan untuk judge Claude ada di `claude_judge/key.csv`.

**26. Apakah judge memakai referensi?**
Ya. Accepted answer diberikan sebagai referensi (`judge_prompt_v2_3.build_messages`). Ini disebutkan sebagai keterbatasan di `llm_validation/PLAN.md` (bagian 1).

**27. Bagaimana memastikan judge itu sendiri bisa dipercaya?**
`llm_validation/`:
- *controlled injection*: kesalahan disisipkan dengan sengaja ke jawaban, lalu diperiksa apakah judge mendeteksinya (sensitivitas dan spesifisitas).
- *test-retest*: penilaian diulang 3 kali.
- *inter-judge agreement*.
- *sensitivitas*: dibandingkan dengan judge Claude.

Ringkasannya di `llm_validation/reports/validation_summary_100q_3runs.md`.

**28. Uji statistik apa yang dipakai?**
McNemar eksak pada label panel (berpasangan per pertanyaan) dan Wilcoxon signed-rank pada cosine, keduanya tanpa koreksi multiplisitas (`results/bab5_fill_in_v2.py` bagian P9-P10). Laporan perbandingan utama A, B, C-Acc, C-Acc+Vote (`results/main_cells_report.md`) hanya deskriptif (Amendment 20).

### F. Reproduksibilitas

**29. Bagaimana tahu konfigurasi persis sebuah run?**
Setiap file hasil `.jsonl` punya `.manifest.json` berisi konfigurasi lengkap, commit git, hash sampel, dan provenance leakage. Hash konfigurasi juga ada di akhir nama file (`build_config` / `build_output_path`, `c_graphrag.py:1616, 1714`). Semua run tercatat di `results/run_registry.json` beserta statusnya.

**30. Bisakah angka di tesis dihitung ulang tanpa memanggil LLM lagi?**
Bisa. Semua laporan membaca hasil yang sudah tersimpan: `llm/evaluation/main_cells_report.py`, `results/bab5_fill_in_v2.py`, dan `laporan_hasil/hitung_ulang.py`. `laporan_hasil/verifikasi_angka.py` memeriksa bahwa setiap angka di laporan ada di CSV hasil hitung ulang.

---

## Bagian 4. Hal yang perlu kamu pastikan sebelum ujian

1. **C di Bab 5**: `results/bab5_common.py` saat ini memakai C-v2, sedangkan perbandingan utama memakai C-Acc dan C-Acc+Vote. Pastikan angka yang kamu kutip berasal dari run C-Acc (`..._binarytrust_v3_7048606315`).
2. **Kondisi D**: draft Amendment 21 (`docs/AMENDMENT21_DRAFT_D_REMOVED.md`) belum diterapkan.
3. **Nama "C-noTrust"**: run C-Acc semula bernama ablasi C-noTrust (`docs/ABLATION_CV2_BINARYTRUST.md`). Kalau penguji membaca dokumen lama, jelaskan bahwa run yang sama direklasifikasi menjadi C-Acc pada Amendment 20.
