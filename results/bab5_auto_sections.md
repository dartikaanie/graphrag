## P1. Inventaris artefak

Sumber (jumlah baris = `wc -l`; 1 baris = 1 rekaman):

| Kondisi | Jenis | Path | Baris |
|---|---|---|---|
| A | run | llm/a_pure_llm/results/condition_a_openai_gpt-4o-mini_n384_seed42_v3_24bf2a629b.jsonl | 384 |
| A | manifest | llm/a_pure_llm/results/condition_a_openai_gpt-4o-mini_n384_seed42_v3_24bf2a629b.jsonl.manifest.json | 72 |
| A | judge | llm/evaluation/results/panel_official_R1_judge-v2.3.jsonl | 1152 |
| A | panel | llm/evaluation/results/panel_official_R1_judge-v2.3_panel.jsonl | 384 |
| A | invocations | llm/a_pure_llm/results/condition_a_openai_gpt-4o-mini_n384_seed42_v3_24bf2a629b.jsonl.invocations.jsonl | 1 |
| B | run | llm/b_rag/results/condition_b_openai_gpt-4o-mini_n384_seed42_grounded_v3_4313f6c578.jsonl | 384 |
| B | manifest | llm/b_rag/results/condition_b_openai_gpt-4o-mini_n384_seed42_grounded_v3_4313f6c578.jsonl.manifest.json | 97 |
| B | judge | llm/evaluation/results/panel_official_R3_judge-v2.3.jsonl | 1152 |
| B | panel | llm/evaluation/results/panel_official_R3_judge-v2.3_panel.jsonl | 384 |
| B | invocations | llm/b_rag/results/condition_b_openai_gpt-4o-mini_n384_seed42_grounded_v3_4313f6c578.jsonl.invocations.jsonl | 1 |
| C | run | results/c_v2_posthoc_test/condition_c_openai_gpt-4o-mini_n384_seed42_fw1-0-0-0_v5-alpha0-25_v3_dc94ff58f6.jsonl | 384 |
| C | manifest | results/c_v2_posthoc_test/condition_c_openai_gpt-4o-mini_n384_seed42_fw1-0-0-0_v5-alpha0-25_v3_dc94ff58f6.jsonl.manifest.json | 148 |
| C | judge | results/posthoc_cv2_panel/panel_posthoc_cv2.jsonl | 1152 |
| C | panel | results/posthoc_cv2_panel/panel_posthoc_cv2_panel.jsonl | 384 |
| C | invocations | results/c_v2_posthoc_test/condition_c_openai_gpt-4o-mini_n384_seed42_fw1-0-0-0_v5-alpha0-25_v3_dc94ff58f6.jsonl.invocations.jsonl | 1 |
| D | run | llm/d_lightrag/results/condition_d_openai_gpt-4o-mini_n384_seed42_grounded_v3_5ae879c9c0.jsonl | 384 |
| D | manifest | llm/d_lightrag/results/condition_d_openai_gpt-4o-mini_n384_seed42_grounded_v3_5ae879c9c0.jsonl.manifest.json | 137 |
| D | judge | llm/evaluation/results/panel_official_R9_judge-v2.3.jsonl | 1152 |
| D | panel | llm/evaluation/results/panel_official_R9_judge-v2.3_panel.jsonl | 384 |
| D | invocations | llm/d_lightrag/results/condition_d_openai_gpt-4o-mini_n384_seed42_grounded_v3_5ae879c9c0.jsonl.invocations.jsonl | 1 |
| A-D | ansrel raw judge records | results/official_secondary_panel/ansrel_panel_official.jsonl | 4603 |
| A-D | ansrel stored panel | results/official_secondary_panel/ansrel_panel_official_panel.jsonl | 1536 |
| B,D (+C v4) | ctxrel raw | results/official_secondary_panel/ctxrel_panel_official.jsonl | 12189 |
| B,D (+C v4) | ctxrel panel | results/official_secondary_panel/ctxrel_panel_official_panel.jsonl | 4063 |
| C | ansrel raw | results/posthoc_cv2_panel/ansrel_panel_posthoc.jsonl | 1152 |
| C | ansrel panel | results/posthoc_cv2_panel/ansrel_panel_posthoc_panel.jsonl | 384 |
| C | ctxrel raw | results/posthoc_cv2_panel/ctxrel_panel_posthoc.jsonl | 5760 |
| C | ctxrel panel | results/posthoc_cv2_panel/ctxrel_panel_posthoc_panel.jsonl | 1920 |
| - | frozen sample | llm/sample_ids/test_ids_v1.json | 412 |
| - | frozen params | results/frozen_parameters.json | 701 |
| - | registry | results/run_registry.json | 4819 |
| - | leakage exclusion sets | results/leakage/exclusion_sets.parquet | (binary) |
| A-D+R10 | post-hoc report | results/posthoc_cv2_report.json | 4549 |
| A,B,C(v4),D | official report | results/official_report.json | 4037 |

Judge, panel, dan versi per kondisi (dibaca dari field tiap rekaman judge `panel_id`, `prompt_version`, `judge_model`):

| Kondisi | panel_id | prompt_version | judge (id=model) | blinding | frozen_params_hash | rentang timestamp judge (UTC) |
|---|---|---|---|---|---|---|
| A | panel-v2 | judge-v2.3 | deepseek=deepseek-ai/DeepSeek-V3.2,llama=meta-llama/Llama-3.3-70B-Instruct-Turbo,qwen3-235b=Qwen/Qwen3-235B-A22B-Instruct-2507 | blind-v3 | fcbee86cbb25 | 2026-10-26T12:51 .. 2026-10-26T15:44 |
| B | panel-v2 | judge-v2.3 | deepseek=deepseek-ai/DeepSeek-V3.2,llama=meta-llama/Llama-3.3-70B-Instruct-Turbo,qwen3-235b=Qwen/Qwen3-235B-A22B-Instruct-2507 | blind-v3 | fcbee86cbb25 | 2026-10-26T23:11 .. 2026-10-27T02:43 |
| C | panel-v2 | judge-v2.3 | deepseek=deepseek-ai/DeepSeek-V3.2,llama=meta-llama/Llama-3.3-70B-Instruct-Turbo,qwen3-235b=Qwen/Qwen3-235B-A22B-Instruct-2507 | blind-v3 | 6d06a0618fef | 2026-10-31T11:15 .. 2026-10-31T12:44 |
| D | panel-v2 | judge-v2.3 | deepseek=deepseek-ai/DeepSeek-V3.2,llama=meta-llama/Llama-3.3-70B-Instruct-Turbo,qwen3-235b=Qwen/Qwen3-235B-A22B-Instruct-2507 | blind-v3 | fcbee86cbb25 | 2026-10-27T03:15 .. 2026-10-27T05:20 |

- **Kondisi A, B, D dinilai dengan `panel-v2` / `judge-v2.3` yang sama dengan C**: ketiga model judge sama, semua `blinding_version` sama, suhu 0,0.
- **Perbedaan yang harus dilaporkan**: (1) A, B, D adalah run *official* (registry `official`), sedangkan C adalah sel *post-hoc* R10 (registry `post-hoc`, Amendment 19), bukan run official; (2) `frozen_params_hash`: rekaman judge dan manifest A/B/D membawa `fcbee86cbb25`, sedangkan rekaman judge dan manifest C membawa `6d06a0618fef`; nilai `table_hash` pada `results/frozen_parameters.json` **saat ini** = `6d06a0618fef` (= hash C). Artinya tabel parameter beku berubah setelah run official (Amendment 19, P13), sehingga A/B/D dijalankan dan dinilai di bawah tabel versi lama (`fcbee86cbb25`, juga yang tercatat di `IMPLEMENTATION_STATUS.md:248`) dan C di bawah tabel versi baru; (3) rekaman judge C dibuat 2026-10-31, A/B/D 2026-10-26..27, jadi beda hari (model judge tetap sama; `served_model_mismatch` = 0 rekaman); (4) skrip pelaporan: `llm/evaluation/official_report.py` (A,B,C-v4,D), `llm/evaluation/posthoc_cv2_report.py` (R10 di samping baris official), `results/ch5/build_ch5.py` (ekspor Bab V lama, C = v4 α=0,5; **tidak dipakai di sini**), dan skrip ini `results/bab5_fill_in_v2.py`.
- Sampel beku: `llm/sample_ids/test_ids_v1.json`, `ids_sha256` = `49c61fe3d393493b2a2fc8a4417997e2677b429d13716f12061b0d57ab0a1461`; manifest A, B, C, D memuat `file_ids_sha256` = `49c61fe3d393493b2a2fc8a4417997e2677b429d13716f12061b0d57ab0a1461` (sama untuk keempatnya: True).
- Sampel: `384` qid pada setiap kondisi; himpunan qid sama dengan sampel beku: True. Catatan: id kueri bukan 1-384 secara literal, melainkan 384 id Stack Overflow; "qid 1-384" pada instruksi dipahami sebagai sampel uji 384 kueri.

## P2. NF5, pemeriksaan kebocoran pada sampel uji

Dihitung ulang sekarang dari rekaman run (tidak ada panggilan Neo4j/API): himpunan pengecualian = `results/leakage/exclusion_sets.parquet`, mode `thread` (kolom `excluded_q_ids`, `excluded_a_ids` per `question_id`: pertanyaan itu sendiri dan semua jawaban pada thread-nya).
Irisan konteks = {`question_id`, `owner_question_id`, `via_question_id`, `anchor_id`, semua `node_id` bertipe Question pada `path` dan `alt_paths`} ∩ `excluded_q_ids`, atau {`answer_id`, node bertipe Answer pada `path`/`alt_paths`} ∩ `excluded_a_ids`. Irisan kutipan = `cited_source_ids` ∩ `excluded_q_ids`.

| Kondisi | n kueri dengan irisan konteks / 384 | n kueri dengan irisan kutipan / 384 | mode kebocoran (manifest) |
|---|---|---|---|
| A | tidak berlaku (tanpa konteks) | tidak berlaku | - |
| B | 0/384 | 0/384 | thread |
| C | 0/384 | 0/384 | thread |
| D | 0/384 | 0/384 | thread |

**Dicatat per kueri saat run?** Sebagian. Setiap rekaman B/C/D memuat dict `leakage` (field: final_k, mode, n_excluded_a, n_excluded_q, n_expansion_q, n_expansion_q_empty, n_hits_filtered) yang mencatat *mode*, ukuran himpunan pengecualian, dan `n_hits_filtered` (jumlah hasil yang **dibuang** oleh filter saat retrieval; total pada 384 kueri: B=441, C=2273, D=384). Rekaman **tidak** memuat hasil verifikasi irisan pasca-retrieval; angka "0/384" di atas adalah hasil hitung ulang sekarang, bukan field yang disimpan. Manifest memuat `provenance.leakage.exclusion_sets_sha256_matches_builder` = [True, True, True].
Kutipan yang menunjuk ke thread kueri sendiri tidak mungkin lolos validasi karena `has_valid_citation` hanya menerima id yang ada di konteks (P7). Kueri dengan irisan (jika ada): B=[], C=[], D=[].

## P3. Halusinasi A/B/C/D: hitungan, keparahan, klaim tak terverifikasi

Sumber: rekaman judge per kondisi (P1), label panel dari `judge_panel_aggregate.aggregate_labels` (diimpor, bukan ditulis ulang), kategori dari `judge_binary.category_of`; "halusinasi" = label panel `HALUSINASI_SEBAGIAN`/`HALUSINASI_PENUH`. Kondisi C = v5 α=0,25 (R10).

**(a)-(d)**

| Kondisi | (a) n jawaban ≥1 klaim halusinasi (label panel) | (b) n ABSTAIN | (c) n non-ABSTAIN | (d1) rate ABSTAIN dikeluarkan | pembilang/penyebut | (d2) rate ABSTAIN = gagal | pembilang/penyebut |
|---|---|---|---|---|---|---|---|
| A | 99 | 0 | 384 | 25,8% | 99/384 | 25,8% | 99/384 |
| B | 76 | 77 | 307 | 24,8% | 76/307 | 39,8% | 153/384 |
| C | 59 | 76 | 308 | 19,2% | 59/308 | 35,2% | 135/384 |
| D | 52 | 91 | 293 | 17,7% | 52/293 | 37,2% | 143/384 |

**(e) Skema keparahan** (`judge_binary.severity_of`, label panel): PENUH = ada ≥1 klaim salah (CONTRADICTED/FABRICATED) dengan severity CORE; SEBAGIAN = semua klaim salah MINOR. Tidak ada skema ringan/sedang/berat.

**(f) klaim tak terverifikasi** (verdict UNVERIFIABLE; klaim dari jawaban yang *attempted*, dikumpulkan dari daftar klaim ketiga judge, masing-masing judge mengekstrak daftar klaimnya sendiri):

| Kondisi | (e) PENUH (≥1 klaim CORE) | SEBAGIAN (semua MINOR) | tak terspesifikasi | (f) klaim UNVERIFIABLE (pooled 3 judge) | total klaim | pangsa |
|---|---|---|---|---|---|---|
| A | 87 | 12 | 0 | 4053 | 7864 | 51,5% |
| B | 70 | 6 | 0 | 1977 | 5108 | 38,7% |
| C | 53 | 6 | 0 | 1925 | 5015 | 38,4% |
| D | 43 | 9 | 0 | 1882 | 4690 | 40,1% |

**(g) Distribusi label per klaim** (untuk gambar komposisi label; vocabulary judge-v2.3 = SUPPORTED / UNVERIFIABLE / CONTRADICTED / FABRICATED; tidak ada label "tidak didukung" tersendiri, setara CONTRADICTED+FABRICATED), pooled 3 judge:

| Kondisi | SUPPORTED | UNVERIFIABLE | CONTRADICTED | FABRICATED | total klaim |
|---|---|---|---|---|---|
| A | 3189 (40,6%) | 4053 (51,5%) | 547 (7,0%) | 75 (1,0%) | 7864 |
| B | 2696 (52,8%) | 1977 (38,7%) | 356 (7,0%) | 79 (1,5%) | 5108 |
| C | 2693 (53,7%) | 1925 (38,4%) | 323 (6,4%) | 74 (1,5%) | 5015 |
| D | 2491 (53,1%) | 1882 (40,1%) | 248 (5,3%) | 69 (1,5%) | 4690 |

Per judge:

| Kondisi | Judge | SUPPORTED | UNVERIFIABLE | CONTRADICTED | FABRICATED | total |
|---|---|---|---|---|---|---|
| A | llama | 986 (46,4%) | 1116 (52,5%) | 25 (1,2%) | 0 (0,0%) | 2127 |
| A | deepseek | 1040 (33,7%) | 1740 (56,3%) | 283 (9,2%) | 27 (0,9%) | 3090 |
| A | qwen3-235b | 1163 (43,9%) | 1197 (45,2%) | 239 (9,0%) | 48 (1,8%) | 2647 |
| B | llama | 783 (55,9%) | 599 (42,8%) | 18 (1,3%) | 0 (0,0%) | 1400 |
| B | deepseek | 885 (43,8%) | 913 (45,2%) | 189 (9,4%) | 34 (1,7%) | 2021 |
| B | qwen3-235b | 1028 (60,9%) | 465 (27,6%) | 149 (8,8%) | 45 (2,7%) | 1687 |
| C | llama | 759 (53,9%) | 636 (45,1%) | 14 (1,0%) | 0 (0,0%) | 1409 |
| C | deepseek | 922 (47,0%) | 840 (42,8%) | 169 (8,6%) | 32 (1,6%) | 1963 |
| C | qwen3-235b | 1012 (61,6%) | 449 (27,3%) | 140 (8,5%) | 42 (2,6%) | 1643 |
| D | llama | 698 (51,6%) | 644 (47,6%) | 11 (0,8%) | 0 (0,0%) | 1353 |
| D | deepseek | 851 (47,1%) | 794 (43,9%) | 131 (7,2%) | 32 (1,8%) | 1808 |
| D | qwen3-235b | 942 (61,6%) | 444 (29,0%) | 106 (6,9%) | 37 (2,4%) | 1529 |

**Pembandingan dengan angka di catatan Bab V** (hitungan A/B/D di Bab V diturunkan dari persentase): lihat bagian "Selisih dengan Bab V" di akhir berkas ini.

## P4. Konsistensi antar-judge

**(a)** Persentase item (dari 384, semua 3 judge valid) di mana ketiga judge memberi label yang sama:

| Kondisi | 3 kategori (ABSTAIN/halusinasi/tidak) | 4 label (ABSTAIN/FAKTUAL/SEBAGIAN/PENUH) |
|---|---|---|
| A | 208/384 (54,2%) | 206/384 (53,6%) |
| B | 221/384 (57,6%) | 218/384 (56,8%) |
| C | 222/384 (57,8%) | 221/384 (57,6%) |
| D | 230/384 (59,9%) | 229/384 (59,6%) |

**(b)** κ berpasangan. Tiga ukuran, karena tipe label berbeda: (i) **Cohen κ tak berbobot, 3 kategori** (ABSTAIN / halusinasi / tidak) pada 384 item; (ii) **Cohen κ biner** (halusinasi ya/tidak) hanya pada item yang kedua judge tidak ABSTAIN (n di sel); (iii) **κ ordinal berbobot kuadrat** pada skor ordinal 0/1/2 (ABSTAIN & FAKTUAL=0, SEBAGIAN=1, PENUH=2, skor yang sama dengan agregasi panel).

| Kondisi | Pasangan | Cohen κ 3-kat | Cohen κ biner | κ ordinal berbobot |
|---|---|---|---|---|
| A | llama–deepseek | 0,133 | 0,133 (n=384) | 0,134 |
| A | llama–qwen3-235b | 0,100 | 0,100 (n=384) | 0,123 |
| A | deepseek–qwen3-235b | 0,485 | 0,485 (n=384) | 0,535 |
| B | llama–deepseek | 0,428 | 0,112 (n=298) | 0,107 |
| B | llama–qwen3-235b | 0,476 | 0,146 (n=305) | 0,158 |
| B | deepseek–qwen3-235b | 0,621 | 0,422 (n=296) | 0,512 |
| C | llama–deepseek | 0,444 | 0,101 (n=300) | 0,103 |
| C | llama–qwen3-235b | 0,397 | 0,054 (n=302) | 0,078 |
| C | deepseek–qwen3-235b | 0,602 | 0,400 (n=294) | 0,474 |
| D | llama–deepseek | 0,451 | 0,053 (n=281) | 0,058 |
| D | llama–qwen3-235b | 0,463 | 0,067 (n=290) | 0,075 |
| D | deepseek–qwen3-235b | 0,636 | 0,400 (n=280) | 0,477 |

**(c)** Hallucination rate per judge (ABSTAIN dikeluarkan per judge sendiri; pembilang/penyebut):

| Kondisi | Llama | DeepSeek | Qwen |
|---|---|---|---|
| A | 6,0% (23/384) | 36,2% (139/384) | 37,2% (143/384) |
| B | 5,3% (17/319) | 38,6% (115/298) | 35,7% (109/305) |
| C | 3,7% (12/324) | 31,0% (93/300) | 34,0% (103/303) |
| D | 3,5% (11/311) | 29,8% (84/282) | 31,2% (91/292) |

**(d)** Ranking kondisi (rate naik = lebih baik) menurut tiap judge dan panel:

| Judge | Urutan |
|---|---|
| llama | D (3,5%) < C (3,7%) < B (5,3%) < A (6,0%) |
| deepseek | D (29,8%) < C (31,0%) < A (36,2%) < B (38,6%) |
| qwen3-235b | D (31,2%) < C (34,0%) < B (35,7%) < A (37,2%) |
| panel | D (17,7%) < C (19,2%) < B (24,8%) < A (25,8%) |

**Asal ρ = −0,949.** `TIDAK ADA`: pencarian string `0,949`/`0.949`/`-0.949` di seluruh repositori proyek (`*.py`, `*.md`, `*.tex`, `*.json`, `*.csv`) dan di `thesis_v3` (saat ini) tidak menghasilkan temuan; tidak ada skrip yang menghitung korelasi antara keparahan dan rate. Lihat bagian "Tidak dapat dikerjakan" untuk hasil pencarian riwayat git.

## P5. Distribusi label relevansi dan kecukupan konteks

Sumber: `results/official_secondary_panel/{ansrel,ctxrel}_panel_official*.jsonl` (A, B, D) dan `results/posthoc_cv2_panel/{ansrel,ctxrel}_panel_posthoc*.jsonl` (C v5). Label panel = mayoritas 2-dari-3, jika tiga label berbeda → median pada skala ordinal (`secondary_panel.aggregate_key`; ini fallback median). Panel answer relevance **dibangun ulang dari rekaman mentah** (`ansrel_panel_official.jsonl`, `ansrel_panel_posthoc.jsonl`) lewat fungsi `secondary_panel.build_panel_records` karena file `*_panel.jsonl` tersimpan mendahului retry terarah 2026-10-31.

**Answer relevance** (judge `ansrel-v1`; A, B, C, D; denominator 384 = jumlah jawaban termasuk ABSTAIN karena skema tidak mengeluarkan ABSTAIN):

| Kondisi | MENJAWAB | MENJAWAB_SEBAGIAN | TIDAK_MENJAWAB | UNRESOLVED/INCOMPLETE | n berlabel | n jatuh ke fallback median |
|---|---|---|---|---|---|---|
| A | 360 (93,8%) | 24 (6,2%) | 0 (0,0%) | 0 | 384/384 | 0 |
| B | 183 (47,7%) | 144 (37,5%) | 57 (14,8%) | 0 | 384/384 | 0 |
| C | 166 (43,2%) | 160 (41,7%) | 58 (15,1%) | 0 | 384/384 | 1 |
| D | 153 (39,8%) | 167 (43,5%) | 64 (16,7%) | 0 | 384/384 | 0 |

**Context relevance** (judge `ctxrel-v2`, tiap item konteks dinilai sendiri; denominator = item konteks; A tidak punya konteks):

| Kondisi | RELEVANT | PARTIAL | IRRELEVANT | item tanpa label | total item | n item fallback median | kueri dengan ≥1 RELEVANT |
|---|---|---|---|---|---|---|---|
| B | 414 (21,6%) | 484 (25,2%) | 1022 (53,2%) | 0 | 1920 | 28 | 196/384 (51,0%) |
| C | 370 (19,3%) | 485 (25,3%) | 1065 (55,5%) | 0 | 1920 | 33 | 186/384 (48,4%) |
| D | 307 (16,3%) | 456 (24,2%) | 1121 (59,5%) | 0 | 1884 | 39 | 152/384 (39,6%) |

**Kecukupan konteks (context sufficiency): `TIDAK ADA`.** Modul judge item tunggal `llm_judge_context_relevance_v1.py` hanya menilai relevansi per item dan tidak memiliki panggilan sufficiency; panggilan sufficiency hanya ada di modul lama `llm_judge_context_relevance.py` (tanpa sufiks), dan tidak ada keluaran sufficiency pada `results/` maupun pada registry. Berkas yang kurang: keluaran judge sufficiency untuk B, C, D (belum pernah dijalankan).

## P6. Cosine, faithfulness, citation support

**(a) Cosine** jawaban–referensi (`cosine_similarity` pada rekaman run; embedding `all-MiniLM-L6-v2` via sentence-transformers 2.2.2, jawaban penuh vs `ground_truth_answer` (jawaban terpilih); dihitung untuk semua jawaban termasuk ABSTAIN; SD = SD sampel n−1):

| Kondisi | n | rata-rata | median | SD | proporsi cosine > 0,5 |
|---|---|---|---|---|---|
| A | 384 | 0,6137 | 0,6339 | 0,1392 | 314/384 (81,8%) |
| B | 384 | 0,6015 | 0,6215 | 0,1421 | 297/384 (77,3%) |
| C | 384 | 0,5999 | 0,6150 | 0,1452 | 300/384 (78,1%) |
| D | 384 | 0,6008 | 0,6153 | 0,1432 | 301/384 (78,4%) |

**(b) Faithfulness** (klaim `supported_by_context == YES` / klaim bernilai YES atau NO; jawaban ABSTAIN dan klaim null tidak masuk penyebut). Eksak = pooled 3 judge, tingkat klaim (micro); rata-rata/median = per jawaban per judge (macro, hanya jawaban dengan ≥1 klaim ternilai; satuan = pasangan jawaban×judge, n di kolom):

| Kondisi | klaim didukung / klaim ternilai (eksak, micro) | rata-rata macro | median macro | n satuan macro | micro per judge Llama / DeepSeek / Qwen |
|---|---|---|---|---|---|
| B | 3001/4895 (61,3%) | 0,6194 | 0,7500 | 909 | 62,1% / 49,6% / 74,2% |
| C | 2826/4873 (58,0%) | 0,5824 | 0,6667 | 918 | 57,5% / 45,1% / 73,5% |
| D | 2437/4544 (53,6%) | 0,5384 | 0,6000 | 877 | 51,3% / 44,2% / 66,7% |

**Citation support** (klaim berkutipan dengan `cited_item_supports == YES` / klaim berkutipan bernilai YES atau NO):

| Kondisi | klaim berkutipan didukung / klaim berkutipan (eksak, micro) | rata-rata macro | median macro | n satuan macro | micro per judge Llama / DeepSeek / Qwen |
|---|---|---|---|---|---|
| B | 1971/2185 (90,2%) | 0,8738 | 1,0000 | 725 | 93,2% / 82,6% / 93,2% |
| C | 1907/2114 (90,2%) | 0,8863 | 1,0000 | 703 | 93,1% / 80,4% / 95,0% |
| D | 1602/1793 (89,3%) | 0,8854 | 1,0000 | 634 | 91,6% / 79,9% / 94,3% |

**(c) NF4** (citation support C vs B): C = 1907/2114 = 90,2%; B = 1971/2185 = 90,2%; selisih C−B = +0.00 pp (deskriptif; klaim dari tiga judge tidak independen sehingga tidak diuji).

## P7. Kutipan palsu dan presisi sitasi

**(a) Definisi operasional** (`llm/citations.py`): kutipan = token `[SO...]` (`CITATION_TOKEN_PATTERN`), id digit diekstrak oleh `CITATION_PATTERN = \[SO[-: ]?(?:thread\s*)?(\d+)\]`. **Valid** = id digit itu ada di himpunan `question_id` item konteks yang benar-benar diberikan ke model (`context_ids = {r.get("question_id") for r in retrieved}`, `extract_citations`). **Kutipan palsu / tidak valid** = token yang bukan id digit di konteks: id digit yang tidak ada di konteks (id "dikarang"), atau placeholder literal seperti `[SO-<id>]` (selalu tidak valid); definisi token-level di `citation_token_breakdown`: `n_invalid_tokens = n_tokens − n_valid_tokens`. Jadi kutipan menunjuk `question_id`, bukan `answer_id`.

**(b) Hitungan** (token = setiap kemunculan, termasuk ulangan; "jawaban" = rekaman; kolom jawaban-level dari `has_citation`, `has_valid_citation`):

| Kondisi | token kutipan total | valid | palsu/tidak valid | presisi token | jawaban dengan ≥1 token tidak valid | id digit tak ada di konteks (unik per jawaban, total) | jawaban dengan ≥1 token kutipan | jawaban dengan ≥1 kutipan valid | jawaban hanya kutipan tak valid | NF2 (valid / 384) |
|---|---|---|---|---|---|---|---|---|---|---|
| B | 791 | 785 | 6 | 99,2% | 4 | 4 | 278 | 278 | 0 | 278/384 (72,4%) |
| C | 781 | 780 | 1 | 99,9% | 1 | 1 | 273 | 273 | 0 | 273/384 (71,1%) |
| D | 658 | 657 | 1 | 99,8% | 1 | 1 | 258 | 258 | 0 | 258/384 (67,2%) |

Kondisi A tidak punya konteks sehingga tidak ada kutipan valid; pola `[SO...]` pada jawaban A = 0/384.

**Denominator yang dipakai Bab V:** *jawaban* (NF2 = jawaban dengan ≥1 kutipan valid / 384 jawaban termasuk ABSTAIN; varian tanpa ABSTAIN dilaporkan terpisah di laporan resmi), bukan kutipan. Jumlah "kutipan palsu" per jawaban pada Bab V (4/4/1 pada catatan lama) = jawaban dengan ≥1 id digit di luar konteks.

**(c) Presisi sitasi D:** definisi di kode = `compute_citation_report` (`llm/citations.py`), `citation_precision = total_valid_tokens / total_tokens` (micro-average seluruh run, bukan rata-rata per jawaban), valid = id digit ada di `question_id` konteks. Kode:

```python
total_tokens += breakdown["n_tokens"]
total_valid_tokens += breakdown["n_valid_tokens"]
...
"citation_precision": round(total_valid_tokens / total_tokens, 3) if total_tokens else None
```
Angka D: **657/658 = 99,8%** (B: 785/791 = 99,2%; C: 780/781 = 99,9%).
Catatan: presisi ini hanya mengukur *keberadaan id di konteks*, bukan apakah kutipan mendukung klaim; ukuran yang terakhir adalah citation support (P6).

## P8. Ekspor per-item

Ditulis ke `results/bab5_per_item.csv`: **1536 baris** (384 × 4 kondisi), tanpa teks jawaban. Kolom sesuai spesifikasi, ditambah 5 kolom bantu di kanan (`answer_relevance_score`, `context_relevance_n_relevant`, `context_relevance_n_items_judged`, `panel_label_4class`, `judges_unanimous_3cat`).

Definisi kolom (tiga judge mengekstrak daftar klaim masing-masing, sehingga tidak ada satu "n_klaim" tunggal):
- `label_halusinasi_panel`: ya/tidak/ABSTAIN dari label panel (aturan agregasi di P1/P10); `abstain` = 1 bila ABSTAIN.
- `n_klaim`, `n_halusinasi`: **median atas tiga judge** dari jumlah klaim dan jumlah klaim salah (CONTRADICTED/FABRICATED); hanya judge yang menilai jawaban *attempted*.
- `answer_relevance`: label panel `ansrel-v1` (MENJAWAB / MENJAWAB_SEBAGIAN / TIDAK_MENJAWAB); `answer_relevance_score` = 1 / 0,5 / 0.
- `context_relevance`: **rata-rata skor panel item konteks** (RELEVANT=1, PARTIAL=0,5, IRRELEVANT=0) pada kueri itu; kolom bantu memberi jumlah item RELEVANT. Kosong untuk A.
- `faithfulness`, `citation_support`: rata-rata dari rasio per-judge (YES/(YES+NO)) pada judge yang punya ≥1 klaim ternilai; kosong untuk A dan untuk ABSTAIN atau tanpa klaim berkutipan.
- `n_kutipan`, `n_kutipan_valid`: token kutipan dan token valid (`citation_token_breakdown`); kosong untuk A.
- `latency_retrieval_sec`, `latency_e2e_sec`: field `retrieval_latency_sec` dan `end_to_end_latency_sec`; retrieval kosong untuk A (A mencatat `retrieval_latency_sec` = None).
- `n_context_items`: panjang `retrieved_context`; kosong untuk A.
- Kolom yang **tidak tersedia**: sufficiency (tidak pernah dijalankan, P5); trustScore per item untuk B dan D (tidak disimpan; C menyimpan field `trust`); tidak ada kolom lain yang sepenuhnya kosong selain yang dijelaskan di atas.

## P9. Uji kosinus berpasangan (hipotesis Bab I)

Wilcoxon signed-rank berpasangan, dua sisi, `scipy.stats.wilcoxon(x, y, zero_method="wilcox", alternative="two-sided", method="auto")` (scipy 1.13.1), x = cosine C, y = cosine pembanding pada qid yang sama (n = 384 pasangan; selisih nol dibuang oleh `zero_method="wilcox"`). **Tanpa koreksi multiplisitas.**

| Perbandingan | statistik W | p (dua sisi) | n pasangan | n selisih ≠ 0 | median selisih (C−pembanding) | rata-rata selisih | median C vs pembanding |
|---|---|---|---|---|---|---|---|
| C vs A | 31428.0 | 0.01103 | 384 | 384 | -0.0124 | -0.0138 | 0.6150 vs 0.6339 |
| C vs B | 35349.0 | 0.4592 | 384 | 384 | -0.0036 | -0.0016 | 0.6150 vs 0.6215 |
| C vs D | 36203.0 | 0.728 | 384 | 384 | +0.0003 | -0.0009 | 0.6150 vs 0.6153 |

**Apakah kode pelaporan yang ada menghitung hal yang sama?** Berkas Python di `llm/` dan `backend/` yang menyebut "wilcoxon": ['llm/evaluation/analyze_trust_vs_relevance.py', 'llm/evaluation/compare_conditions_stats.py', 'backend/app/process/registry.py']. `official_report.py` dan `posthoc_cv2_report.py` tidak menghitung uji cosine berpasangan (hanya rata-rata/median cosine dan McNemar pada halusinasi). Jadi tidak ada hasil pembanding; angka di atas hanya berasal dari skrip ini.

## P10. Uji McNemar berpasangan

Skrip McNemar sudah ada (`llm/evaluation/official_report.py`: `paired_counts`, `mcnemar_exact`; dipanggil oleh `posthoc_cv2_report.comparisons_r10` untuk R10 dan menghasilkan tabel "Post-hoc comparisons for R10" di `results/posthoc_cv2_report.md`). Di sini dihitung ulang dengan fungsi yang sama (`mcnemar_exact`, binomial tepat dua sisi) pada label panel, lalu dicocokkan dengan tabel R10 di laporan post-hoc (selisih: tidak ada, lihat catatan di bawah). Tidak ada penyesuaian multiplisitas.

b = hanya C halusinasi (C gagal, pembanding tidak), c = hanya pembanding halusinasi. (a) pasangan dengan salah satu ABSTAIN dikeluarkan; (b) ABSTAIN dihitung sebagai kegagalan (n = 384).

| Versi | Pasangan | n pasangan dipakai | b (hanya C) | c (hanya pembanding) | keduanya | tidak keduanya | p McNemar tepat (dua sisi) | arah |
|---|---|---|---|---|---|---|---|---|
| (a) ABSTAIN dikeluarkan | C–A | 308 | 33 | 47 | 26 | 202 | 0.1456 | C lebih rendah |
| (a) ABSTAIN dikeluarkan | C–B | 285 | 23 | 40 | 33 | 189 | 0.0430 | C lebih rendah |
| (a) ABSTAIN dikeluarkan | C–D | 268 | 30 | 31 | 18 | 189 | 1.0000 | C lebih rendah |
| (b) ABSTAIN=gagal | C–A | 384 | 83 | 47 | 52 | 202 | 0.0020 | C lebih tinggi |
| (b) ABSTAIN=gagal | C–B | 384 | 42 | 60 | 93 | 189 | 0.0918 | C lebih rendah |
| (b) ABSTAIN=gagal | C–D | 384 | 52 | 60 | 83 | 189 | 0.5085 | C lebih rendah |

Catatan format keluaran `official_report.paired_counts`: kunci = ['c_better', 'c_worse', 'cells', 'equal', 'n_excluded', 'n_pairs']. Cocok dengan `results/posthoc_cv2_report.md` (C-v2 vs A (a): 33/47/26/202, p=0,145635; vs B (a): 23/40/33/189, p=0,042957; vs D (a): 30/31/18/189, p=1,0; (b): 83/47, 42/60, 52/60). Satu hasil nominal p<0,05 (C vs B, versi a, p=0,043) tidak dikoreksi dan tidak bermakna sebagai bukti tanpa koreksi; arah selisih seragam: C lebih rendah daripada A dan B pada versi (a).

## P11. Komposisi konteks pada test

C = v5 α\*=0,25, **test** (R10), bukan α=0,5 pada dev-large. trustScore item hanya disimpan pada rekaman C (field `trust`; B dan D menyimpan `trust_weight`=None, jadi **trustScore B/D tidak ada** di artefak: butuh query Neo4j read-only).

| Kondisi | rata-rata item konteks | item accepted (is_accepted) | rata-rata trustScore item | hop 1 / hop 2 / ekspansi semantik (hanya C) | item hasil refill |
|---|---|---|---|---|---|
| B | 5.000 | 732/1920 (38,1%) | tidak disimpan (B: field `trust_weight`=None; D: None) | hop: {'None': 1920}; stage: {'vector_only': 1920} | tidak berlaku |
| C | 5.000 | 1400/1920 (72,9%) | 0.8123 (n=1920) | 1910 (99,5%) / 8 (0,4%) / 2 (0,1%) | 0/1920 (0,0%) |
| D | 4.906 | 697/1884 (37,0%) | tidak disimpan (B: field `trust_weight`=None; D: None) | hop: {'1': 1396, '2': 488}; stage: {'low_level': 1396, 'high_level': 488} | tidak berlaku |

Rincian C: `rel_type` item = {'HAS_ACCEPTED_ANSWER': 1392, 'HAS_ANSWER': 520, 'EMBED_SIM->HAS_ACCEPTED_ANSWER': 4, 'IS_RELATED_TO->HAS_ACCEPTED_ANSWER': 2, 'TAG_COOCCUR->HAS_ACCEPTED_ANSWER': 2}; `v5_n_filtered` total (jawaban tak-accepted bernet-score negatif yang dibuang) = 192; `v5_n_refilled` total = 0 (refill by similarity tidak pernah terpakai pada test: isi konteks selalu 5 dari pool). Item yang punya jalur alternatif semantik di `alt_paths` = 75 dari 1920; kueri dengan ≥1 item hop-2 = 8/384, dengan ≥1 item semantik = 2/384. Definisi item semantik di kode: `hop == "semantic"` / `source_stage == "semantic_expansion"`; `alt_paths` item graph_traversal dapat juga memuat jalur semantik (P18).

**Distribusi jumlah item per kueri, D** (rata-rata = 4.9062; min 3, maks 5; kueri < 5 item = 26/384 = 6,8%):

| jumlah item | jumlah kueri |
|---|---|
| 3 | 10 |
| 4 | 16 |
| 5 | 358 |

Konfirmasi: 4,91 benar (4.9062). Penyebab D < 5 item (field rekaman D; kunci = (n_low_level_candidates, n_high_level_candidates, n_high_level_taken, anchors_found, anchors_skipped_unanswered) → jumlah kueri): {(3, 1, 1, 3, 4): 1, (3, 2, 2, 3, 12): 2, (3, 0, 0, 3, 0): 1, (3, 0, 0, 3, 41): 1, (3, 0, 0, 3, 6): 1, (3, 3, 3, 3, 18): 1, (3, 2, 2, 3, 9): 1, (3, 1, 1, 3, 17): 1, (4, 1, 1, 3, 9): 1, (3, 1, 1, 3, 7): 1, (3, 3, 3, 3, 31): 1, (3, 0, 0, 3, 15): 1, (4, 0, 0, 3, 3): 1, (4, 0, 0, 3, 27): 1, (4, 0, 0, 3, 9): 1, (4, 0, 0, 3, 4): 1, (3, 2, 2, 3, 0): 1, (3, 1, 1, 3, 2): 1, (4, 0, 0, 3, 8): 2, (3, 0, 0, 3, 19): 1, (3, 1, 1, 3, 21): 1, (3, 0, 0, 3, 17): 1, (3, 1, 1, 3, 8): 1, (3, 1, 1, 3, 16): 1}. Lihat juga P15 (D tidak memakai kolom bobot) dan kode `llm/d_lightrag/` untuk aturan pemotongan top-k.

## P12. Latensi (NF3)

`end_to_end_latency_sec` (NF3), `retrieval_latency_sec`, `generation_latency_sec` pada rekaman run (detik, n = 384/kondisi). Tanpa persentil ke-95.

Kolom retrieval: rata-rata / median / min / maks.

| Kondisi | end-to-end rata-rata | median | min | maks | retrieval rata-rata / median / min / maks | generasi rata-rata |
|---|---|---|---|---|---|---|
| A | 7.547 | 7.259 | 3.533 | 20.452 | tidak ada (A tanpa retrieval) | 7.547 |
| B | 5.969 | 4.805 | 0.990 | 77.064 | 1.529 / 0.345 / 0.064 / 68.961 | 4.434 |
| C | 5.414 | 5.333 | 2.097 | 11.717 | 1.964 / 1.912 / 0.953 / 5.291 | 3.449 |
| D | 6.496 | 6.229 | 1.400 | 40.578 | 1.050 / 0.948 / 0.474 / 4.375 | 5.445 |

**Cache hangat atau dingin?** Tidak dikontrol dan tidak dicatat sebagai field. Bukti yang ada: urutan waktu mulai jawaban pertama per run (kueri dengan `answer_started_at_utc` terawal) — qid, retrieval, end-to-end, maks run, median sisanya:

| Kondisi | qid pertama | retrieval (s) | end-to-end (s) | maks end-to-end run | median kueri lain |
|---|---|---|---|---|---|
| A | 38118194 | None | 19.805 | 20.452 | 7.253 |
| B | 38118194 | 1.894 | 6.841 | 77.064 | 4.796 |
| C | 38118194 | 4.043 | 8.547 | 11.717 | 5.33 |
| D | 38118194 | 4.375 | 11.351 | 40.578 | 6.228 |

Pencilan *pertama* (cold start) hanya jelas pada A (jawaban pertama 19.805 s vs median 7.25 s) dan D (11,35 s vs median 6,23 s, tidak ekstrem); pada B dan C jawaban pertama masih dalam rentang normal. Pencilan terbesar pada B (maks end-to-end 77,06 s, retrieval maks 68,96 s) dan D (maks 40,58 s) bukan kueri pertama: lihat kolom `latency_e2e_sec` pada CSV. **Hangat/dingin tidak dapat dipastikan dari artefak**: indeks FAISS pertanyaan dimuat sekali per proses (`IMPLEMENTATION_STATUS.md:263`); C memakai cache embedding jawaban SQLite persisten `llm/c_graphrag/embedding_cache.sqlite3` (tabel `embeddings(answer_id, text_hash, vector)`; bukan cache query), tetapi berkas ini berubah setelah run (mtime 2026-11-01) sehingga isi saat run test dimulai tidak dapat direkonstruksi; B dan D tidak memakai cache itu. `TIDAK ADA` field/log yang menyatakan status cache.

**Kondisi lingkungan.** Jumlah rekaman yang interval-nya tumpang-tindih dengan rekaman sebelumnya (indikasi proses paralel/konkurensi dalam satu run): A=0, B=0, C=0, D=0 dari 384 (0 = eksekusi sekuensial satu proses). Invocation per manifest (pid, mulai, n): {'A': [(86080, '2026-10-26T08:16:35+00:00', 1)], 'B': [(88617, '2026-10-26T09:08:47+00:00', 1)], 'C': [(52510, '2026-10-31T07:57:54+00:00', 1)], 'D': [(97251, '2026-10-26T10:46:46+00:00', 1)]}. Run dijalankan **sekuensial per kondisi** pada jam berbeda (A 08:16 → D 11:31 untuk official; C v5 07:57–08:35 UTC 2026-10-31), satu proses pada tiap invocation. Retry rate-limit: log C `llm/c_graphrag/logs/20261031T075712Z_openai_gpt-4o-mini.log` (1585 baris, stempel waktu lokal UTC+7) tidak memuat satu pun baris retry/429/rate-limit/timeout (pencarian `retry|rate.?limit|429|timeout|error`: 0 baris yang relevan; satu `[WARN]` hanya soal penulisan ulang berkas keluaran). Retry internal SDK OpenAI bersifat diam dan, bila terjadi, berada di dalam `generation_latency_sec` (tidak dipisahkan); log A/B/D belum diperiksa baris demi baris. **Tidak ada bukti proses lain** (registry mencatat run lain pada hari yang sama, tetapi bukan pada jendela 07:57–08:35 UTC yang dapat dipastikan tumpang-tindih; penilaian judge C baru mulai 11:15 UTC); sebutkan di Bab V sebagai 'satu proses, sekuensial' hanya sejauh ini.

## P17. Kandidat studi kasus (C v5 α=0,25, test)

**Aturan pemilihan** (ditetapkan sebelum melihat isi jawaban): (a) *keberhasilan* = label panel C = tidak halusinasi (bukan ABSTAIN), dan A atau B halusinasi, dan konteks C memuat ≥1 item hop-2 atau semantik. (b) *kegagalan* = C halusinasi dan B tidak halusinasi (non-ABSTAIN); ambil 3 qid terkecil.

**Temuan penting:** pada test, hanya **10/384 kueri** punya item hop-2 atau semantik di konteks C (8 hop-2, 2 semantik; P11). Hanya **3** di antaranya memenuhi syarat keberhasilan (A atau B halusinasi, C tidak): [39312836, 42729059, 59157364]; ketiganya dipakai di bawah. Dari ketiganya, hanya satu (59157364) benar-benar mengutip item 2-hop; dua lainnya hanya memuatnya di konteks. Jadi klaim "jawaban C bersumber dari penelusuran 2-hop" hanya dapat ditopang satu kasus. Kasus kegagalan: 23 kueri memenuhi syarat ("C halusinasi, B tidak"): [416108, 3418748, 8237958, 10549131, 30438159, 32038020, 33988487, 40804393, 41602216, 42419204, 43898834, 48535040, 50363191, 52387886, 52516584, 56440066, 56612920, 57454529, 58081035, 58178210, 58550954, 74198021, 77877019]. Tiga kasus kegagalan di bawah = tiga qid terkecil.
Dalam tiga kasus kegagalan, ketiga judge **tidak** bulat (Llama menilai faktual pada ketiganya); label panel ditentukan DeepSeek+Qwen (konsisten dengan P4).
Teks pertanyaan/jawaban tidak disalin; ringkasan ditulis sendiri.

#### Berhasil: qid 39312836
- Kategori/tag: `<jquery><html><css><hamburger-menu>`. Label panel per kondisi (A / B / C / D): A=HALUSINASI_PENUH / B=FAKTUAL / C=FAKTUAL / D=FAKTUAL. Label judge untuk C: llama=FAKTUAL, deepseek=HALUSINASI_PENUH, qwen3-235b=FAKTUAL. **Ketiga judge sepakat (3 kategori)**: tidak.
- Ringkasan: Pertanyaan front-end tentang tombol hamburger yang bertabrakan dengan efek sidebar; A mengarang penanganan klik yang bertentangan dengan jawaban rujukan, sedangkan C tidak menyebut kode itu. Item 2-hop (rank 5) ada di konteks tetapi tidak dikutip (C tidak mengutip apa pun).
- Konteks C (urutan akhir; `w_path` = `trust_weight` = `combined_score` pada rekaman, `trustScore` = field `trust`; `sim` = cosine; kolom jalur alternatif = `alt_paths`):

| rank | jalur (anchor: node → node) | rel_type | hop | w_path | trustScore | accepted? | sim | final_score | dikutip? | alt_paths |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | anchor Q63303763: Q63303763 → A63303927 | HAS_ACCEPTED_ANSWER | 1 | 1.0 | 1.0 | ya | 0.6499 | 0.9763 | tidak | - |
| 2 | anchor Q53423372: Q53423372 → A53423465 | HAS_ACCEPTED_ANSWER | 1 | 1.0 | 1.0 | ya | 0.6466 | 0.9725 | tidak | - |
| 3 | anchor Q35114726: Q35114726 → A35114832 | HAS_ACCEPTED_ANSWER | 1 | 1.0 | 1.0 | ya | 0.646 | 0.9718 | tidak | - |
| 4 | anchor Q65865682: Q65865682 → A65865763 | HAS_ACCEPTED_ANSWER | 1 | 1.0 | 1.0 | ya | 0.6456 | 0.9713 | tidak | - |
| 5 | anchor Q42933203: Q42933203 → Q61881602 → A61881689 | EMBED_SIM->HAS_ACCEPTED_ANSWER | 2 | 0.4 | 0.4 | ya | 0.64 | 0.815 | tidak | - |

- Klaim bermasalah pada C:

| judge | verdict klaim | severity | didukung konteks? | item dikutip |
|---|---|---|---|---|
| deepseek | CONTRADICTED | CORE | NO | - |

#### Berhasil: qid 42729059
- Kategori/tag: `<azure><azure-resource-manager>`. Label panel per kondisi (A / B / C / D): A=HALUSINASI_PENUH / B=ABSTAIN / C=FAKTUAL / D=ABSTAIN. Label judge untuk C: llama=FAKTUAL, deepseek=FAKTUAL, qwen3-235b=FAKTUAL. **Ketiga judge sepakat (3 kategori)**: ya.
- Ringkasan: Pertanyaan deployment multi-region dengan template ARM di Azure; A salah, B dan D memilih ABSTAIN, C menjawab dengan satu kutipan ke item 1-hop accepted dan ketiga judge menilainya faktual. Item 2-hop (rank 5) tidak dikutip.
- Konteks C (urutan akhir; `w_path` = `trust_weight` = `combined_score` pada rekaman, `trustScore` = field `trust`; `sim` = cosine; kolom jalur alternatif = `alt_paths`):

| rank | jalur (anchor: node → node) | rel_type | hop | w_path | trustScore | accepted? | sim | final_score | dikutip? | alt_paths |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | anchor Q61069902: Q61069902 → A62249612 | HAS_ACCEPTED_ANSWER | 1 | 1.0 | 1.0 | ya | 0.5841 | 0.9184 | ya | - |
| 2 | anchor Q63866449: Q63866449 → A63867913 | HAS_ANSWER | 1 | 0.3598 | 0.3598 | tidak | 0.6243 | 0.8399 | tidak | - |
| 3 | anchor Q77628026: Q77628026 → A77628414 | HAS_ACCEPTED_ANSWER | 1 | 1.0 | 1.0 | ya | 0.5376 | 0.8241 | tidak | - |
| 4 | anchor Q78782214: Q78782214 → A78787189 | HAS_ANSWER | 1 | 0.2477 | 0.2477 | tidak | 0.5659 | 0.6934 | tidak | - |
| 5 | anchor Q63866449: Q63866449 → Q45626614 → A45627879 | EMBED_SIM->HAS_ACCEPTED_ANSWER | 2 | 0.4 | 0.4 | ya | 0.5265 | 0.6515 | tidak | Q63866449 → Q45626614 → A45627879 [semantic_expansion] |

- Klaim bermasalah pada C:

tidak ada klaim bermasalah pada ketiga judge

#### Berhasil: qid 59157364
- Kategori/tag: `<asp.net><asp.net-web-api><asp.net-mvc-routing>`. Label panel per kondisi (A / B / C / D): A=HALUSINASI_PENUH / B=HALUSINASI_PENUH / C=FAKTUAL / D=HALUSINASI_PENUH. Label judge untuk C: llama=FAKTUAL, deepseek=FAKTUAL, qwen3-235b=FAKTUAL. **Ketiga judge sepakat (3 kategori)**: ya.
- Ringkasan: Pertanyaan routing ASP.NET Web API agar dua bentuk URL didukung; A, B, D salah, C faktual pada ketiga judge dan mengutip tiga sumber, termasuk item 2-hop (jalur tag co-occurrence dari Q45768412 ke Q13421557) yang dikutip. Satu-satunya kasus dengan kutipan ke item 2-hop yang benar-benar dipakai.
- Konteks C (urutan akhir; `w_path` = `trust_weight` = `combined_score` pada rekaman, `trustScore` = field `trust`; `sim` = cosine; kolom jalur alternatif = `alt_paths`):

| rank | jalur (anchor: node → node) | rel_type | hop | w_path | trustScore | accepted? | sim | final_score | dikutip? | alt_paths |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | anchor Q32324146: Q32324146 → A32324221 | HAS_ACCEPTED_ANSWER | 1 | 1.0 | 1.0 | ya | 0.731 | 1.0 | tidak | - |
| 2 | anchor Q45768412: Q45768412 → A45773844 | HAS_ACCEPTED_ANSWER | 1 | 1.0 | 1.0 | ya | 0.7003 | 0.9589 | ya | - |
| 3 | anchor Q18099867: Q18099867 → A18100092 | HAS_ACCEPTED_ANSWER | 1 | 1.0 | 1.0 | ya | 0.6975 | 0.955 | tidak | - |
| 4 | anchor Q46177972: Q46177972 → A49482899 | HAS_ACCEPTED_ANSWER | 1 | 1.0 | 1.0 | ya | 0.6887 | 0.9433 | ya | - |
| 5 | anchor Q45768412: Q45768412 → Q13421557 → A13545592 | TAG_COOCCUR->HAS_ACCEPTED_ANSWER | 2 | 0.6 | 0.6 | ya | 0.662 | 0.8074 | ya | - |

- Klaim bermasalah pada C:

tidak ada klaim bermasalah pada ketiga judge

#### Gagal: qid 416108
- Kategori/tag: `<iphone><objective-c><cocoa-touch><ios><garbage-collection>`. Label panel per kondisi (A / B / C / D): A=FAKTUAL / B=FAKTUAL / C=HALUSINASI_PENUH / D=FAKTUAL. Label judge untuk C: llama=FAKTUAL, deepseek=HALUSINASI_PENUH, qwen3-235b=HALUSINASI_PENUH. **Ketiga judge sepakat (3 kategori)**: tidak.
- Ringkasan: Pertanyaan apakah garbage collection didukung di iPhone; C menyimpulkan bahwa dengan ARC tidak perlu release/autorelease, sedangkan rujukan menyatakan sebaliknya (dua judge: CONTRADICTED, severity CORE). Seluruh konteks adalah jawaban accepted 1-hop dengan bobot 1,0, jadi sinyal kepercayaan tidak membedakan item yang menyesatkan.
- Konteks C (urutan akhir; `w_path` = `trust_weight` = `combined_score` pada rekaman, `trustScore` = field `trust`; `sim` = cosine; kolom jalur alternatif = `alt_paths`):

| rank | jalur (anchor: node → node) | rel_type | hop | w_path | trustScore | accepted? | sim | final_score | dikutip? | alt_paths |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | anchor Q2773683: Q2773683 → A2773725 | HAS_ACCEPTED_ANSWER | 1 | 1.0 | 1.0 | ya | 0.6933 | 1.0 | ya | - |
| 2 | anchor Q11163245: Q11163245 → A11163306 | HAS_ACCEPTED_ANSWER | 1 | 1.0 | 1.0 | ya | 0.6291 | 0.9019 | ya | Q2773683 → Q11163245 → A11163306 [semantic_expansion] |
| 3 | anchor Q2367739: Q2367739 → A2369349 | HAS_ACCEPTED_ANSWER | 1 | 1.0 | 1.0 | ya | 0.6284 | 0.9008 | tidak | - |
| 4 | anchor Q4128483: Q4128483 → A4128624 | HAS_ACCEPTED_ANSWER | 1 | 1.0 | 1.0 | ya | 0.6248 | 0.8953 | tidak | - |
| 5 | anchor Q10116338: Q10116338 → A10135560 | HAS_ACCEPTED_ANSWER | 1 | 1.0 | 1.0 | ya | 0.5334 | 0.7555 | tidak | - |

- Klaim bermasalah pada C:

| judge | verdict klaim | severity | didukung konteks? | item dikutip |
|---|---|---|---|---|
| deepseek | CONTRADICTED | CORE | YES | - |
| qwen3-235b | CONTRADICTED | CORE | YES | K2 |
| qwen3-235b | CONTRADICTED | CORE | YES | K2 |

#### Gagal: qid 3418748
- Kategori/tag: `<wpf>`. Label panel per kondisi (A / B / C / D): A=FAKTUAL / B=FAKTUAL / C=HALUSINASI_SEBAGIAN / D=ABSTAIN. Label judge untuk C: llama=FAKTUAL, deepseek=HALUSINASI_PENUH, qwen3-235b=HALUSINASI_SEBAGIAN. **Ketiga judge sepakat (3 kategori)**: tidak.
- Ringkasan: Pertanyaan alat debug/inspector WPF untuk VS 2010; C menulis bahwa kompatibilitas Snoop dengan VS 2010 tidak diketahui, yang dinilai bertentangan dengan rujukan (DeepSeek CORE, Qwen MINOR, Llama tidak setuju). Semua lima item adalah jawaban tak-accepted dengan bobot jalur rendah (0,24-0,51), sedangkan B tidak halusinasi.
- Konteks C (urutan akhir; `w_path` = `trust_weight` = `combined_score` pada rekaman, `trustScore` = field `trust`; `sim` = cosine; kolom jalur alternatif = `alt_paths`):

| rank | jalur (anchor: node → node) | rel_type | hop | w_path | trustScore | accepted? | sim | final_score | dikutip? | alt_paths |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | anchor Q163647: Q163647 → A210399 | HAS_ANSWER | 1 | 0.5114 | 0.5114 | tidak | 0.6467 | 0.865 | tidak | - |
| 2 | anchor Q9023007: Q9023007 → A9023366 | HAS_ANSWER | 1 | 0.3427 | 0.3427 | tidak | 0.6474 | 0.8243 | ya | - |
| 3 | anchor Q1544289: Q1544289 → A1545006 | HAS_ANSWER | 1 | 0.243 | 0.243 | tidak | 0.6528 | 0.8107 | tidak | - |
| 4 | anchor Q163647: Q163647 → A52236052 | HAS_ANSWER | 1 | 0.4875 | 0.4875 | tidak | 0.5885 | 0.7374 | tidak | - |
| 5 | anchor Q5474023: Q5474023 → A6644303 | HAS_ANSWER | 1 | 0.3094 | 0.3094 | tidak | 0.6047 | 0.7268 | tidak | - |

- Klaim bermasalah pada C:

| judge | verdict klaim | severity | didukung konteks? | item dikutip |
|---|---|---|---|---|
| deepseek | CONTRADICTED | CORE | NO | - |
| qwen3-235b | CONTRADICTED | MINOR | NO | - |

#### Gagal: qid 8237958
- Kategori/tag: `<asp.net><asp.net-mvc><database>`. Label panel per kondisi (A / B / C / D): A=FAKTUAL / B=FAKTUAL / C=HALUSINASI_PENUH / D=FAKTUAL. Label judge untuk C: llama=FAKTUAL, deepseek=HALUSINASI_PENUH, qwen3-235b=HALUSINASI_PENUH. **Ketiga judge sepakat (3 kategori)**: tidak.
- Ringkasan: Pertanyaan login pengguna di ASP.NET MVC; C menyarankan kontrol Login dari toolbox dan enkripsi DES, yang dinilai bertentangan/dikarang terhadap rujukan oleh DeepSeek dan Qwen. Klaim itu didukung teks konteks (supported_by_context=YES) tetapi konteksnya sendiri dari era WebForms; kelima item adalah jawaban accepted 1-hop, jadi ini kegagalan relevansi konteks, bukan kegagalan grounding.
- Konteks C (urutan akhir; `w_path` = `trust_weight` = `combined_score` pada rekaman, `trustScore` = field `trust`; `sim` = cosine; kolom jalur alternatif = `alt_paths`):

| rank | jalur (anchor: node → node) | rel_type | hop | w_path | trustScore | accepted? | sim | final_score | dikutip? | alt_paths |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | anchor Q27224237: Q27224237 → A27268035 | HAS_ACCEPTED_ANSWER | 1 | 1.0 | 1.0 | ya | 0.666 | 0.9888 | ya | - |
| 2 | anchor Q12614517: Q12614517 → A12615075 | HAS_ACCEPTED_ANSWER | 1 | 1.0 | 1.0 | ya | 0.6645 | 0.9863 | ya | - |
| 3 | anchor Q51085441: Q51085441 → A51086903 | HAS_ACCEPTED_ANSWER | 1 | 1.0 | 1.0 | ya | 0.6637 | 0.9849 | tidak | - |
| 4 | anchor Q45835113: Q45835113 → A45970994 | HAS_ACCEPTED_ANSWER | 1 | 1.0 | 1.0 | ya | 0.6493 | 0.9605 | ya | - |
| 5 | anchor Q6761183: Q6761183 → A6761218 | HAS_ACCEPTED_ANSWER | 1 | 1.0 | 1.0 | ya | 0.6453 | 0.9538 | ya | - |

- Klaim bermasalah pada C:

| judge | verdict klaim | severity | didukung konteks? | item dikutip |
|---|---|---|---|---|
| deepseek | CONTRADICTED | CORE | YES | K2 |
| deepseek | CONTRADICTED | MINOR | YES | K2 |
| qwen3-235b | CONTRADICTED | MINOR | YES | K2 |
| qwen3-235b | CONTRADICTED | MINOR | YES | K2 |
| qwen3-235b | FABRICATED | CORE | YES | K2 |

