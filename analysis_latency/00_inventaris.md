# 00 — Inventaris data latensi

Semua path relatif terhadap root repositori. Data hanya dibaca; tidak ada file hasil, kode, atau konfigurasi yang diubah. Angka baris/null di bawah dihasilkan `analisis_latensi.py` → `00_inventaris_angka.csv`.

## Pemetaan kondisi → run (384 pertanyaan, `seed42`, model `gpt-4o-mini`)

| Kondisi | File hasil per pertanyaan | Format | Baris | config_hash | Mulai run (UTC, `run_history.jsonl`) | duration_sec |
|---|---|---|---|---|---|---|
| A | `llm/a_pure_llm/results/condition_a_openai_gpt-4o-mini_n384_seed42_v3_24bf2a629b.jsonl` | JSONL | 384 | 24bf2a629b | 2026-10-26 08:16:20 | 3075,9 |
| B | `llm/b_rag/results/condition_b_openai_gpt-4o-mini_n384_seed42_grounded_v3_4313f6c578.jsonl` | JSONL | 384 | 4313f6c578 | 2026-10-26 09:08:07 | 2534,9 |
| C-Acc | `llm/c_graphrag/results/ablation_cv2_binarytrust_test/condition_c_..._v5-alpha0-25_binarytrust_v3_7048606315.jsonl` | JSONL | 384 | 7048606315 | 2026-11-04 03:06:05 | 2161,0 |
| C-Acc+Vote | `llm/c_graphrag/results/main_cells/cacc_vote/condition_c_..._v5-alpha0-25_votetrust_v3_b71a886f71.jsonl` | JSONL | 384 | b71a886f71 | 2026-11-04 15:13:23 | 2463,7 |

Catatan pemetaan C-Acc: file C-Acc utama berada di folder `ablation_cv2_binarytrust_test` (bukan `main_cells/`); `docs/DECISION_C_SCORING.md` (Amendment 20) menyebut C-Acc = run `C-92b3dad87c` dengan `config_hash` 7048606315, dan `llm/c_graphrag/logs/run_history.jsonl` mencatat run 384 pertanyaan dengan hash itu mulai 2026-11-04 03:06:05 (durasi 2161,0 detik = 36m01s, cocok dengan tabel laporan). Ada run 384 pertanyaan lain dengan hash sama yang hanya retrieval (tanpa LLM, 2026-11-03); dipakai hanya sebagai pembanding di `07_run_c_lain_retrieval.csv`.

## Sumber lain

| File | Format | Isi waktu | Dipakai untuk |
|---|---|---|---|
| `llm/{a_pure_llm,b_rag,c_graphrag}/logs/20261026T081620Z…log`, `…/20261026T090807Z…log`, `llm/c_graphrag/logs/20261104T030605Z…log`, `…/20261104T151323Z…log` | log teks (A 797, B 1195, C-Acc 1585, C-Acc+Vote 1585 baris) | 384 baris `[latency] cond=X Id=… retrieval_sec=… total_sec=…` per run | silang-cek record (identik dalam toleransi 0,001 detik, lihat `01_rekonstruksi.csv`) |
| `llm/{a_pure_llm,b_rag,c_graphrag,d_lightrag}/logs/run_history.jsonl` | JSONL | `run_started_at`, `duration_sec`, `avg_retrieval_latency_sec` (B/C) | total waktu run, kronologi, deteksi run tumpang-tindih |
| `*.invocations.jsonl`, `*.manifest.json` | JSONL/JSON | `started_at_utc` per invocation | bukan sumber angka; tidak dipakai |

## Field waktu per pertanyaan (sama di keempat file hasil, skema `r3`)

| Field | Satuan | A | B | C-Acc | C-Acc+Vote | Catatan |
|---|---|---|---|---|---|---|
| `retrieval_latency_sec` | detik | `null` (384 null) | ada | ada | ada | timer berbeda B vs C, lihat `04_cakupan_timer.md` |
| `generation_latency_sec` | detik | ada | ada | ada | ada | hanya panggilan LLM |
| `end_to_end_latency_sec` | detik | ada | ada | ada | ada | awal pertanyaan → generator kembali; **inilah yang cocok dengan angka laporan** |
| `total_latency_sec` | detik | ada | ada | ada | ada | sama + sitasi + cosine similarity; **bukan** yang dilaporkan |
| `answer_started_at_utc`, `answer_finished_at_utc` | ISO 8601 UTC | ada | ada | ada | ada | monoton naik di keempat file (record = urutan proses) |
| `usage_full.completion_tokens`, `usage_full.prompt_tokens` | token | ada | ada | ada | ada | dipakai di Langkah 6 |
| `n_tokens` | token | ada | ada | ada | ada | panjang pertanyaan; dipakai untuk uji sensitivitas |

Tidak ada nilai null selain `retrieval_latency_sec` kondisi A. Tidak ada pertanyaan yang gagal/dikeluarkan: `n_processed` = 384 dan 384 baris di tiap file, `status` = success, daftar `question_id` identik dan berurutan sama di keempat kondisi.

## Field yang TIDAK ada (tidak ditebak)

- Sub-timer di dalam retrieval (embedding kueri, pencarian FAISS, pengambilan teks DuckDB/Neo4j, traversal, ekspansi, fusi) — tidak dicatat di kondisi mana pun.
- Latensi sisi penyedia API (header pemrosesan, waktu antre) dan beban CPU/disk/jaringan selama run.
- Penanda hangat/dingin (cache FAISS, page cache Neo4j, cache embedding) per pertanyaan.
- Run A/B/C-Acc/C-Acc+Vote hanya dijalankan **sekali** masing-masing; tidak ada ulangan antar-run untuk kondisi yang sama.
