# Pengisian data Bab V dan verifikasi Bab III/IV (P1–P20)

Ditulis untuk: penulis tesis (Anda) sebagai bahan isian Bab V; bukan teks yang langsung masuk bab.

**Cakupan.** Semua angka berasal dari artefak yang sudah ada (rekaman run, putusan judge, manifest, log, KG). Tidak ada Kondisi A/B/C/D yang dijalankan ulang dan tidak ada panggilan ke API generator atau judge. Sampel uji = 384 kueri beku (`llm/sample_ids/test_ids_v1.json`). Kondisi C = c_retrieval v5, α\*=0,25, yaitu sel post-hoc R10 (`results/c_v2_posthoc_test`, putusan panel `results/posthoc_cv2_panel`); A, B, D = run official. Penilaian: `panel-v2` / `judge-v2.3`, ABSTAIN bila ≥2 judge ABSTAIN, selain itu median ordinal (ABSTAIN/FAKTUAL=0, SEBAGIAN=1, PENUH=2); kode `judge_panel_aggregate._aggregate_three` cocok dengan aturan itu. Tanpa p95, tanpa koreksi multiplisitas, uji berpasangan = McNemar tepat dua sisi (dan Wilcoxon untuk cosine, P9).

**Selisih antara instruksi dan kode/artefak yang perlu Anda ketahui**
1. **Status C.** C v5 α=0,25 adalah *post-hoc* (Amendment 19), bukan run official; kolom/baris "official" di `official_report.*` hanya memuat C lama. Semua angka C di sini berasal dari sel R10.
2. **Penanganan label `HALUSINASI_SEVERITY_UNSPECIFIED`.** Kode panel menambah satu kasus yang tidak ada di instruksi (label suara hallu dengan severity tak diketahui; mencoba kedua nilai). Pada test: 0 kasus (kolom "tak terspesifikasi" di P3 = 0), sehingga tidak berpengaruh.
3. **Hash parameter beku berbeda** antara A/B/D (`fcbee86cbb25`) dan C (`6d06a0618fef`) (P1, P13).
4. **Bab V (`Bab V - Evaluasi.tex`) masih kerangka berisi "todo…"; tidak ada angka hasil di dalamnya**, sehingga "Selisih dengan Bab V" di bawah hanya bisa membandingkan dengan angka yang disebut di instruksi Anda dan dengan keluaran lama.
5. **Hanya satu pembulatan yang konsisten** dengan instruksi: persen satu desimal dihitung dari pembilang/penyebut (tanpa membulatkan dulu). Tabel P9–P12 memakai titik desimal (keluaran skrip); P3–P7 dan P11 memakai koma.
6. **Pembacaan KG.** P13, P15, P19 memakai query Cypher *read-only* (agregat saja) ke Neo4j lokal untuk versi server, jumlah null, dan distribusi bobot/skor; ini bukan artefak berkas tetapi KG yang dipakai run. Ditandai di tiap butir.
7. **Python.** Skrip memakai `~/.pyenv/versions/3.10.9/bin/python` (butuh ≥3.10; Python sistem 3.9 tidak bisa mengimpor kode repo).

Reproduksi: `~/.pyenv/versions/3.10.9/bin/python results/bab5_fill_in_v2.py && python3 results/bab5_assemble.py`. Berkas: `results/bab5_fill_in_v2.py`, `bab5_common.py`, `bab5_manual_sections.md`, `bab5_assemble.py`, keluaran `bab5_per_item.csv`, `bab5_numbers.json`.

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

## P13. Manifest, tanggal, hash, versi

Sumber: `*.manifest.json` dan `*.invocations.jsonl` per run, field `response_model`/`system_fingerprint`/`request_params` pada tiap rekaman, `docs/DECISION_C_SCORING.md`, `git log`, dan satu query read-only ke Neo4j yang sedang berjalan (versi server).

| | A | B | C (v5, α\*=0,25) | D | C dev-large (α=0,25) |
|---|---|---|---|---|---|
| Status registry | official | official | **post-hoc** (bukan official) | official | dev-stage2 |
| Mulai (UTC) | 2026-10-26 08:16:20 | 2026-10-26 09:08:07 | 2026-10-31 07:57:12 | 2026-10-26 10:46:10 | 2026-10-31 05:56:12 |
| Selesai (UTC) | 2026-10-26 09:07:36 | 2026-10-26 09:50:22 | 2026-10-31 08:35:08 | 2026-10-26 11:31:12 | 2026-10-31 06:09:30 |
| `config_hash` | 24bf2a629b | 4313f6c578 | dc94ff58f6 | 5ae879c9c0 | a1c5494fee |
| Hash sampel beku | 49c61fe3d393… (test_ids_v1) | sama | sama | sama | 60def1ae7160… (devlarge_ids_v1) |
| `response_model` | gpt-4o-mini-2024-07-18 (384/384) | idem | idem | idem | idem (150/150) |
| Snapshot tercatat? | ya, lewat `response_model` per rekaman; `system_fingerprint` berganti-ganti (nilai berbeda: A 58, B 61, C 36, D 49) | | | | |
| `temperature` dikirim | tidak dikirim (`request_params.temperature = null`, 384/384) → default API | idem | idem | idem | idem |
| `max_tokens` dikirim | tidak dikirim (null) | idem | idem | idem | idem |
| Commit kode (`git.commit_sha`) / tree | e1dd047 / dirty | e1dd047 / dirty | 206f081 / dirty (hanya berkas log/docs tak terlacak) | e1dd047 / dirty | a79a2b7 |
| `frozen_params_hash` | fcbee86cbb25 | fcbee86cbb25 | **6d06a0618fef** | fcbee86cbb25 | – |
| `trustScoreVersion` (manifest `graph`) | tidak dicatat | tidak dicatat | v3-logscore | v3-logscore | v3-logscore |

- **Versi Neo4j:** query `CALL dbms.components()` read-only (2026-11-01) → `Neo4j Kernel 2026.07.0 (enterprise)`, Cypher 5 dan 25: "2026.07.0" **terverifikasi**. Namun **manifest tidak mencatat versi server**, hanya driver Python (`neo4j 5.23.1`); catatan versi server hanya ada di `IMPLEMENTATION_STATUS.md:226`.
- **Versi skema trustScore:** semua 725.795 Answer saat ini bertanda `trustScoreVersion = "v3-logscore"` (query read-only); manifest C dan D memuatnya, manifest A dan B tidak (A tanpa graf, B tanpa trustScore).
- **Paket (identik semua run):** Python 3.10.9, openai 3.8.0 (sebagaimana tercatat di manifest), sentence-transformers 2.2.2, faiss-cpu 1.12.0, neo4j 5.23.1, duckdb 1.5.5, pandas 2.2.2, anthropic 0.121.0.
- **Model embedding:** all-MiniLM-L6-v2 (kolom `corpus_cache_key`: `kg_answers_v1_tok400_all-MiniLM-L6-v2_358aaed6804d`; korpus 725.795 vektor jawaban, indeks pertanyaan fingerprint `14b9876d…`).
- **Judge:** panel-v2 / judge-v2.3 (Llama-3.3-70B-Instruct-Turbo, DeepSeek-V3.2, Qwen3-235B-A22B-Instruct-2507), suhu 0,0, `max_tokens` 2000; sel judge A: 2026-10-26 12:51–15:44 UTC, B: 2026-10-26 23:11 – 2026-10-27 02:43, D: 2026-10-27 03:15–05:20, C: 2026-10-31 11:15–12:44 UTC. Metrik sekunder (answer/context relevance): registry 2026-10-28 s.d. 2026-10-31.
- **Tanggal Amendment 19 vs penilaian dev-large:** Amendment 19 lebih dulu. Amendment 19 dikonfirmasi pada commit `c87e940` (2026-10-31 10:05:46 +07 = 03:05:46 UTC; judul "Amendment 19 (2026-10-31)"). Generasi dev-large α=0,1 dimulai 05:17 UTC dan α=0,25 05:56–06:09 UTC; penilaian dev-large (`panel_devlarge_stage2`) 06:22 UTC (registry); catatan pemilihan α\* (`docs/DEVLARGE_ALPHA_SELECTION.md`, commit `e6775ba`) 07:38 UTC; run test C v5 dimulai 07:57 UTC. Urutan: Amendment 19 → generasi & penilaian dev-large → pemilihan α\*=0,25 → test C v5 → penilaian test C (11:15 UTC).
- Catatan kehati-hatian: `git.dirty = true` pada semua manifest generasi (hanya berkas keluaran/log/docs tak terlacak; kode tidak berubah, menurut `IMPLEMENTATION_STATUS.md`). Hash tabel parameter beku sekarang `6d06a0618fef` (Amendment 19), sedangkan A/B/D dijalankan di bawah `fcbee86cbb25`.

## P14. Validasi kontrol instrumen relevansi konteks

- **Dijalankan dengan judge apa?** Kontrol ctxrel-v2 (94 % / 100 % / 100 %) dijalankan 2026-10-07 (HEAD `1138eb8`, tree bersih) dengan **dua judge registri lama**: *primary* = Llama-3.3-70B-Instruct (DeepInfra, Turbo) dan *secondary* = **gpt-4o-mini** (OpenAI). Bukan DeepSeek dan bukan Qwen (sumber: `.../controls/ctxrel_v2_controls_positive-easy_negative-hard_negative_20261007T165007Z_summary.json`, field `judge_ids`, `per_judge`; `docs/DECISION_C_SCORING.md` Amendment 2/3, baris 170–175).
- **Hasil (n = 50 positif, 50 negatif mudah, 47 negatif sulit):**

| Judge | Positif dinilai RELEVANT | Negatif mudah IRRELEVANT | Negatif sulit bukan RELEVANT |
|---|---|---|---|
| primary (Llama) | 94 % (47/50) | 100 % (50/50) | 100 % (47/47; IRRELEVANT 83 %, PARTIAL 17 %) |
| secondary (gpt-4o-mini) | 96 % | 100 % | 97,9 % |

Keputusan lulus berdasarkan judge primary. **Hasil untuk DeepSeek-V3.2 dan Qwen3-235B pada item kontrol: `TIDAK ADA`** (tidak pernah dijalankan; tidak ada di log mana pun). Panel resmi `panel-v2` (tiga judge) tidak pernah divalidasi pada item kontrol.
- **Kelayakan pengulangan tanpa generator:** **layak**. Seluruh item kontrol (147 item: 50 + 50 + 47) tersimpan beserta `chunk_text`, `question_id`, `answer_id`, `expected` di berkas JSONL kontrol (di `results/_archive/2026-10-19_pre-official/llm/c_graphrag/results/controls/`), sehingga tidak perlu retrieval maupun generator. Prompt `ctxrel-v2` sama dengan yang dipakai panel (`prompt_version = ctxrel-v2` pada rekaman panel). Yang belum ada: skrip kecil yang membaca item kontrol itu lalu memanggil `judge_panel_config.PANEL_JUDGES` (kode kontrol lama memakai registri `primary`/`secondary` di `judge_clients.py`).
- **Estimasi (tidak dijalankan):** DeepSeek + Qwen3-235B = 2 × 147 = **294 panggilan** (441 bila Llama-Turbo diulang dengan jalur panel). Rata-rata ≈ 1.011 token masuk + 50 token keluar per panggilan (rekaman kontrol). Harga `judge_panel_config`: DeepSeek 0,26 / 0,38 USD per juta token, Qwen3-235B 0,09 / 0,55. Biaya ≈ 147 × (1.011×0,26 + 50×0,38)/10⁶ = **0,041 USD** (DeepSeek) + 147 × (1.011×0,09 + 50×0,55)/10⁶ = **0,017 USD** (Qwen) ≈ **0,06 USD** (≈ 0,08 USD termasuk Llama). Waktu ≈ 294 panggilan × ~4 s / konkurensi 6 ≈ beberapa menit.

## P15. Verifikasi Listing Cypher terhadap c_retrieval v5

Kode: `llm/c_graphrag/c_graphrag.py`, `traverse_graph()` (baris 532–616) dan `_qa_weight_cypher` (baris 223–224). Run C pada test memakai `c_retrieval_version = "v5"` (`trust_weights=True`).

**Listing 1-hop di Bab IV (v4, bobot sisi tersimpan)** vs **kode v5** (kutipan asli, dipersingkat dari baris ±575–586):

```cypher
-- Bab IV:   r.weight AS edge_weight,
-- v5 kode:  {w1} AS edge_weight   dengan  w1 = _qa_weight_cypher("r") =
CASE WHEN type(r) = 'HAS_ACCEPTED_ANSWER' THEN 1.0 ELSE coalesce(a.trustScore, 0.0) END
-- dan kolom tambahan:  , a.score AS answer_score      (V5_SCORE_COL, untuk filter net-score)
UNWIND $anchor_ids AS anchor_id
MATCH (anchor:Question {id: anchor_id})-[r:HAS_ACCEPTED_ANSWER|HAS_ANSWER]->(a:Answer)
WHERE NOT a.id IN $exclude_a
RETURN anchor_id AS via_question_id, anchor.title AS via_question_title,
       a.id AS answer_id, a.body AS answer_body, a.trustScore AS answer_trust_score,
       a.isAccepted AS is_accepted, a.score AS answer_score, {w1} AS edge_weight, 1 AS hop, type(r) AS rel_type
ORDER BY a.id ASC
```

**Listing 2-hop** (kode baris 596–611):

```cypher
UNWIND $anchor_ids AS anchor_id
MATCH (anchor:Question {id: anchor_id})-[r2:IS_RELATED_TO|TAG_COOCCUR|EMBED_SIM]->(q2:Question)
WHERE NOT q2.id IN $exclude_q
MATCH (q2)-[r3:HAS_ACCEPTED_ANSWER|HAS_ANSWER]->(a:Answer)
WHERE NOT a.id IN $exclude_a
WITH anchor_id, q2, a, r2, r3, (r2.weight * {w3}) AS edge_weight     -- Bab IV: (r2.weight * r3.weight)
ORDER BY edge_weight DESC, a.id ASC
LIMIT 50
RETURN q2.id AS via_question_id, ..., a.score AS answer_score, edge_weight, 2 AS hop,
       (type(r2) + '->' + type(r3)) AS rel_type, anchor_id
```

1. **Nama field/parameter sama?** Parameter dan alias sama (`$anchor_ids`, `$exclude_a`, `$exclude_q`, `via_question_id`, `answer_id`, `edge_weight`, `hop`, `rel_type`). **Selisih:** Bab IV menulis `r.weight AS edge_weight` dan `r2.weight * r3.weight`; v5 memakai bobot jawaban `w_ans` = `CASE … END` (1,0 untuk `HAS_ACCEPTED_ANSWER`, `coalesce(a.trustScore, 0.0)` selain itu) menggantikan `r.weight`/`r3.weight`, dan menambah kolom `a.score AS answer_score`. Listing Bab IV adalah teks v4; **tidak cocok dengan v5** (kecuali jika Bab IV sudah diperbarui, yang belum terjadi pada berkas yang saya baca).
2. **Bobot jalur w_qq'·w_ans dihitung di mana?** **Di Cypher** (klausa `WITH … (r2.weight * {w3}) AS edge_weight`); Python hanya menormalkan sim, menggabungkan (dedup menurut `combined_score` tertinggi), dan menghitung `final_score = (1−α)·sim_norm + α·trust`. Pada 1-hop, w_qq' = 1 (tidak ada sisi antar-pertanyaan) sehingga `edge_weight` = w_ans saja.
3. **NULL pada ORDER BY … DESC?** Cypher menaruh null *lebih dulu* pada DESC, jadi risikonya nyata, tetapi dari KG saat ini (query read-only, 2026-11-01): `trustScore` null = **0 dari 725.795** Answer (`count(a.trustScore)` = 725.795); `score` null = 0 (249.542 sama dengan 0, 11.925 negatif; cocok dengan Amendment 5). Bobot sisi: `HAS_ANSWER` 454.807 sisi, semuanya bernilai (0 null); `HAS_ACCEPTED_ANSWER` 270.988 sisi semuanya 1,0; `IS_RELATED_TO` 151.094 sisi tanpa null (min 0,0, maks 1,0000001); `TAG_COOCCUR` 11.841.429 sisi tanpa null (semua 0,6); `EMBED_SIM` 10.141.497 sisi tanpa null (semua 0,4). Jadi **tidak ada null yang bisa naik ke atas ranking pada data saat ini**. `COALESCE`: **ada** untuk `a.trustScore` pada `_qa_weight_cypher` (`coalesce(a.trustScore, 0.0)`), **tidak ada** untuk `r2.weight`. Pada pembangunan KG, skor/tampilan yang hilang diubah jadi 0 (`trust_formulas._filled`: NaN → 0), itu sebabnya trustScore tidak pernah null.
4. **LIMIT 50: total atau per anchor?** **Total.** `UNWIND $anchor_ids` menghasilkan baris untuk ketiga anchor, lalu `WITH … ORDER BY edge_weight DESC, a.id ASC LIMIT 50` memotong himpunan gabungan sekali; tidak ada pengelompokan per anchor. Cocok dengan teks Bab IV ("dibatasi 50 kandidat secara total untuk ketiga seed node"). Pembatasan terjadi sebelum dedup. Satu-hop tidak dibatasi.
5. **Apakah D memakai kolom bobot?** **Tidak.** Kueri 1-hop D (`d_lightrag.py` baris 430–441) tidak mengembalikan `r.weight`, `a.trustScore`, maupun `edge_weight` (hanya `hop`, `rel_type`, `is_accepted`); kueri tetangga (baris 594–601) mengembalikan `qid, anchor_id, r2_type` tanpa bobot; docstring D v5: "Edge weights are neither returned nor used"; peringkat D memakai `relevance_score` (kosinus) saja; `trust_weight` D = `None` pada semua item (diverifikasi pada rekaman). Cocok dengan Listing `lst:cypher-d-tetangga` di Bab IV. (D v1–v3 memang pernah memakai `r2.weight`; run official memakai `d_retrieval_version = "v5"`.)

Bobot sisi relasi 2-hop konstan menurut jenis: `TAG_COOCCUR` = 0,6 pada seluruh 11.841.429 sisi, `EMBED_SIM` = 0,4 pada seluruh 10.141.497 sisi (cocok dengan konstanta 0,4 di docstring D), `IS_RELATED_TO` bervariasi 0,0–1,0 (151.094 sisi). Karena itu pada 2-hop, w_qq' hanya membedakan jenis sisi (dan `IS_RELATED_TO`), bukan kualitas pasangan pertanyaan.

## P16. Kasus tepi min-max

Kode (`llm/c_graphrag/c_graphrag.py:836–847`):

```python
def min_max_normalize(values: list[float]) -> list[float]:
    if not values:
        return []
    lo, hi = min(values), max(values)
    if hi - lo == 0:
        return [1.0 for _ in values]
    return [(v - lo) / (hi - lo) for v in values]
```

Bila `max == min` (pool satu item atau semua sim sama) **semua `sim_norm` = 1,0** (bukan 0 atau NaN); `final_score` lalu ditentukan oleh suku α·trust saja. Dipanggil di `fuse_and_rank` pada seluruh pool (`candidate_pool_size`, sebelum filter kualitas v5).

**Berapa kueri test yang mengalami?** **0 dari 384** (C v5, α=0,25). Bukti dari rekaman C: `candidate_pool_size` minimum = 18 (median 28), jadi tidak ada pool satu item; tidak ada kueri yang kelima item konteksnya seluruhnya memiliki `sim_norm` = 1,0 (0/384), `sim_norm` minimum item konteks = 0,4992, dan 309/384 kueri punya item dengan `sim_norm` = 1,0 yang wajar (item paling mirip). Batas bukti: pool penuh tidak disimpan, hanya lima item akhir dan ukuran pool; kesimpulan "semua sim sama" tidak mungkin pada pool ≥ 18 dengan lima item berbeda `sim_norm`, tetapi seri persis pada pool penuh tidak dapat dikesampingkan secara formal dari rekaman saja.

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

## P18. Provenance: `alt_paths`

- Yang dicatat pada rekaman C v5: **jalur pemenang disimpan di `path`, dan jalur yang kalah pada dedup disimpan di `alt_paths`** (`llm/common/item_provenance.py::alt_paths_for`; `provenance_version = "v3"`). Jadi Bab IV benar (ada `alt_paths`), sedangkan klaim Bab III bahwa "hanya jalur tertinggi yang dicatat per item" hanya benar untuk `path`; jalur lain tetap ada di `alt_paths`. Pada test C: **75 dari 1.920 item** memiliki `alt_paths` yang memuat jalur ekspansi semantik, dan sebagian lain memuat jalur lain (angka total item ber-`alt_paths` tidak dihitung terpisah di sini). Rekaman juga memuat `not_selected` (id yang tidak terpilih, maks 100 per jenis) dan `below_cutoff` (maks 20 `[answer_id, rank, score]`).
- **Daftar field per item (C):** `owner_question_id, via_question_id, rank, anchor_id, path, alt_paths, seed_similarity, question_id, answer_id, chunk_text, trust_weight, combined_score, hop, rel_type, source_stage, is_accepted, sim, sim_norm, trust, final_score, alpha`. Langkah `path`: `{node_type, node_id, edge_type_to_next}` (tanpa bobot sisi); isi `alt_paths`: `{path, source_stage, hop, rel_type, combined_score}`.
- **Contoh** (item rank 2 pada rekaman qid 56612920; id Stack Overflow asli, `chunk_text` dibuang):

```json
{"owner_question_id": 28089638, "via_question_id": 28089638, "rank": 2, "anchor_id": 28089638,
 "path": [{"node_type": "Question", "node_id": 28089638, "edge_type_to_next": "HAS_ACCEPTED_ANSWER"},
          {"node_type": "Answer", "node_id": 28091153, "edge_type_to_next": null}],
 "alt_paths": [{"path": [{"node_type": "Question", "node_id": 13284489, "edge_type_to_next": "SEMANTIC_SIM"},
                         {"node_type": "Question", "node_id": 28089638, "edge_type_to_next": "HAS_ACCEPTED_ANSWER"},
                         {"node_type": "Answer", "node_id": 28091153, "edge_type_to_next": null}],
                "source_stage": "semantic_expansion", "hop": "semantic",
                "rel_type": "HAS_ACCEPTED_ANSWER", "combined_score": 0.4}],
 "seed_similarity": null, "question_id": 28089638, "answer_id": 28091153,
 "trust_weight": 1.0, "combined_score": 1.0, "hop": 1, "rel_type": "HAS_ACCEPTED_ANSWER",
 "source_stage": "graph_traversal", "is_accepted": true,
 "sim": 0.6282, "sim_norm": 0.9233, "trust": 1.0, "final_score": 0.9424, "alpha": 0.25}
```
- Versi skema: `provenance_version = "v3"` (rekaman) dan `record_schema_version = "r3"`. Tie-break dedup: kemunculan dengan `combined_score` tertinggi, seri → yang ditemukan lebih dulu (kode `c["combined_score"] > best[...]`, cocok dengan Bab IV baris 343).

## P19. Pemeriksaan data

(a) **`Answer.score` = upvote − downvote?** **Tidak dihitung di skrip ingest.** `01_data_cleaning/7_build_knowledge_graph.py` memuat kolom `Score` dari data SORD/Stack Exchange apa adanya (`ANY_VALUE(a.Score) AS Score`, baris 254/306, lalu `a.score = row.score`, baris 425, `answers.rename(columns={…"Score": "score"…})`, baris 749). Tidak ada baris `upvote − downvote` di `01_data_cleaning/` atau `llm/` (hanya label sumbu "Score (upvote - downvote)" di `5_eda_trust_signals.py:296`). Skor itu net score dari sumber data; rumus pengurangan tidak ada di kode. Verifikasi bahwa kolom sumber memang net-score tidak dapat dilakukan dari artefak (data mentah di `00_datasource/` tidak diperiksa baris demi baris).

(b) **"74 % HAS_ANSWER ≥ 0,5"**: kalimat sumbernya ada di `docs/DECISION_C_SCORING.md:1177` ("74% of the HAS_ANSWER edge weights equal the 0.5 fallback of the per-thread min-max"). Skrip yang menghasilkannya **tidak ada**; angkanya tidak bisa direproduksi. Hitung ulang dari KG (query read-only, 2026-11-01): `HAS_ANSWER` = 454.807 sisi; bobot persis 0,5 = **324.299 (71,3 %)**; bobot ≥ 0,5 = 366.959 (80,7 %); bobot 0 = 71.408; bobot 1 = 40.048. Pada konteks C versi lama (pengukuran sampingan, tidak dilaporkan sebagai hasil), 375/583 item `HAS_ANSWER` (64,3 %) berbobot 0,5. Filter: hanya sisi `HAS_ANSWER` (jawaban tidak-accepted); sisi `HAS_ACCEPTED_ANSWER` (270.988) semuanya 1,0 dan tidak masuk penyebut. Jadi: **74 % tidak terverifikasi; nilai terdekat yang bisa dibuktikan 71,3 % (324.299/454.807)**; angka "74 %" sebaiknya diganti atau dijelaskan filternya. Perhatikan juga bahwa bobot 0,5 itu ber-semantik "fallback" (thread dengan skor sama / satu jawaban), ditetapkan oleh `fillna(0.5)` pada `7_build_knowledge_graph.py:334`.

(c) **Puncak memori (RSS) saat kedua indeks dimuat pada mesin 8 GB:** **`TIDAK ADA`**. Tidak ada log RSS/`ru_maxrss`/psutil pada run atau log; hanya catatan prosa `IMPLEMENTATION_STATUS.md:263` ("Apple M2 dengan RAM 8 GB… indeks FAISS dimuat sekali ke RAM"). Ukuran berkas indeks pertanyaan (dari manifest): `question_embeddings_ivf.faiss` 4.151.955.099 B (≈ 3,9 GiB), `question_embeddings.f32` 4.125.410.304 B (≈ 3,8 GiB), ids 21.486.640 B; indeks jawaban B: korpus 725.795 vektor × 384 dimensi float32 ≈ 1,04 GiB (perhitungan, bukan pengukuran). Puncak RSS riil tidak terukur.

(d) **`Answer.score` None vs 0 vs negatif di KG** (query read-only atas 725.795 Answer): **None = 0**, **= 0: 249.542**, **negatif: 11.925** (cocok dengan Amendment 5). Pada filter v5: `_is_negative_unaccepted` hanya membuang jawaban **tak-accepted bernet-score < 0**; skor 0 dan None diperlakukan sama (tidak dibuang; `None` tidak ada). Pada rumus trust, skor None/NaN dibuat 0 (`trust_formulas._filled`). Di antara 454.807 jawaban `HAS_ANSWER` (tidak-accepted): score 0 = 195.933, negatif = 10.711, None = 0. Pada test, 192 jawaban tak-accepted bernet-score negatif dibuang oleh filter v5 (`v5_n_filtered` total).

## P20. Ablasi α = 0 pada test: kelayakan saja

- **Apakah kode v5 mendukung α = 0 tanpa perubahan kode?** Logika ranking **ya**: `final_score = (1 − α)·sim_norm + α·trust` dengan `alpha_val = 1.0 if alpha is None else alpha` (`c_graphrag.py:1096–1099`), sehingga α = 0 → peringkat murni `sim_norm`, dengan pool, filter net-score negatif, dan refill yang sama (docstring baris 972: "alpha=0 ranks purely by sim_norm"). Bukti: ada run v5 α = 0 pada dev-large (retrieval saja, `results/c_v5_devlarge_retrieval_alpha0/…alpha0-0_devlarge…jsonl`). **Tetapi pada split test, gerbang kode menolaknya:** `official_params.check_cv2_posthoc_run` hanya menerima `alpha == alpha_c_v2` (0,25) dan memberi `OfficialParamsError` untuk nilai lain (baris 89–98); run test α = 0 membutuhkan perubahan kecil pada gerbang/`c_v2_params.json` (atau flag baru), dan amandemen baru karena Amendment 19 menyatakan α = 0 "tidak eligible".
- **Run α = 0 pada dev-large sudah ada?** Hanya **retrieval + context relevance** (stage 1, 150 pertanyaan, 750 item): α=0 → 75/150 kueri dengan ≥ 1 item RELEVANT (50,0 %), skor ctxrel rata-rata 0,345 (α=0,1: 76/150, 0,345; α=0,25: 75/150, 0,335; α=0,5: 74/150, 0,323) — `docs/DEVLARGE_ALPHA_SELECTION.md`. **Generasi dan penilaian halusinasi α=0 pada dev-large tidak ada** (hanya α = 0,1 dan 0,25: 29/124 vs 22/129 halusinasi tanpa ABSTAIN). Run dev-50 lama α=0 (versi retrieval sebelumnya) tidak setara.
- **Perkiraan beban (tidak dijalankan), dengan basis rekaman R10 (α = 0,25):** generator 384 panggilan gpt-4o-mini ≈ 888.572 token masuk + 133.433 keluar ≈ **0,21 USD**, ≈ 38 menit (07:57–08:35). Judge halusinasi 3 × 384 = **1.152 panggilan**, ≈ **1,37 USD** (jumlah `estimated_cost_usd` R10), ≈ 89 menit (11:15–12:44). Answer relevance 3 × 384 = **1.152 panggilan**, ≈ **0,20 USD**. Context relevance: item unik ≤ 5 × 384 = 1.920 × 3 judge = **≤ 5.760 panggilan** (R10 hanya membayar 1.776 dari 5.760 karena 3.984 diambil dari cache; α=0 dan α=0,25 berbagi banyak item sehingga sebagian besar kemungkinan juga ter-cache), ≈ 0,32 USD pada R10, batas atas ≈ 1,0 USD tanpa cache. **Total ≈ 1,8–2,9 USD, ≈ 3–4 jam** (jalur halusinasi saja: ≈ 1,6 USD). Saldo DeepInfra: registri mencatat deposit +5 USD (kredit dashboard 7,73 USD per 2026-10-30), jadi dana tampaknya cukup, tetapi saldo terbaru tidak saya verifikasi.
- **Catatan keputusan:** hasil dev-large menunjukkan perbedaan α=0 vs α=0,25 pada retrieval hampir nol (75 vs 75 kueri). Jika tujuannya mengisolasi efek sinyal kepercayaan pada test, α = 0 pada test adalah satu-satunya kontras langsung; perbandingan dev-large tidak cukup karena tidak ada α=0 pada tahap halusinasi.

## Selisih dengan Bab V

`Bab V - Evaluasi.tex` (thesis_v3, 179 baris) berisi kerangka dan "todo…" tanpa satu pun angka hasil; tidak ada angka di bab itu yang bisa dibandingkan. Perbandingan yang bisa dilakukan, dengan angka dari instruksi Anda dan keluaran lama:

| Angka yang dikutip | Angka hasil hitung ulang | Butir | Keterangan |
|---|---|---|---|
| D rata-rata 4,91 item/kueri | 4,9062 (358×5 + 16×4 + 10×3)/384, min 3, maks 5, 26/384 (6,8 %) < 5 item | P11 | Terkonfirmasi |
| Hitungan A/B/D diturunkan dari persentase (A 25,8 %, B 24,8 %, D 17,7 %; gagal 25,8/39,8/37,2 %) | A 99/384; B 76/307; D 52/293; dengan ABSTAIN gagal: 99, 153, 143 dari 384 | P3 | Terkonfirmasi. Catatan pembulatan: `official_report` membulatkan rate ke 4 desimal dulu (0,1775) sehingga D tampil 17,8 %; dari pembilang/penyebut 52/293 = 17,747 % → **17,7 %** (pakai ini) |
| Validasi kontrol ctxrel 94/100/100 % | 94 % (47/50) / 100 % (50/50) / 100 % (47/47, 83 % IRRELEVANT + 17 % PARTIAL); judge primary Llama saja (secondary = gpt-4o-mini: 96/100/97,9 %) | P14 | Terkonfirmasi, tetapi **hanya Llama** (+ gpt-4o-mini lama); DeepSeek/Qwen tidak pernah dijalankan |
| "74 % HAS_ANSWER ≥ 0,5" (Bab IV; sumber `DECISION_C_SCORING.md:1177` menyebut "sama dengan 0,5") | Tidak direproduksi. KG: 324.299/454.807 = **71,3 %** persis 0,5; ≥ 0,5: 366.959 (80,7 %) | P19(b) | **Berbeda**; teks sumber dan teks Bab IV juga berbeda (sama dengan 0,5 vs ≥ 0,5) |
| ρ = −0,949 (keparahan/rate) | Tidak ditemukan di kode, berkas, maupun riwayat git (kedua repositori) | P4 | Memang dihapus; asalnya tidak dapat dilacak |
| Listing Cypher 1-hop/2-hop Bab IV | Cocok dengan v4 tetapi **bukan v5** (bobot `r.weight`/`r3.weight` vs `CASE…coalesce(a.trustScore)`; kolom `answer_score`) | P15 | **Berbeda**: perbarui listing atau jelaskan bahwa itu v4 |
| Bab III: "hanya jalur tertinggi dicatat" | Rekaman v5 mencatat `path` (pemenang) **dan** `alt_paths` (yang kalah) | P18 | **Berbeda** sebagian; Bab IV benar |
| NF3 "p95 = 13,70 s" (catatan lama untuk C yang lama) | Sudah tidak relevan: p95 dilarang oleh instruksi; rata-rata end-to-end C v5 = 5,414 s (median 5,333; maks 11,717) | P12 | Ganti dengan rata-rata/median |
| Klaim "jawaban C bersumber dari 2-hop/semantik" (studi kasus) | Hanya 10/384 kueri C punya item hop-2/semantik di konteks (8 + 2); 3 memenuhi syarat keberhasilan, 1 mengutipnya | P11, P17 | **Perlu dikoreksi** bila Bab V menyiratkan hop-2 berperan besar: 99,5 % item C adalah 1-hop |
| C: refill, ekspansi semantik | `v5_n_refilled` = 0 pada test; 2 item semantik, 8 item hop-2 dari 1.920 | P11 | Perlu dinyatakan di Bab V |
| `IMPLEMENTATION_STATUS.md:15` hash tabel parameter `3e29586bf910` | Nilai berlaku: `fcbee86cbb25` (A/B/D), `6d06a0618fef` (C, Amendment 19) | P1 | Dokumen usang |

## Tidak dapat dikerjakan

| Butir | Status | Berkas yang kurang |
|---|---|---|
| P4 asal ρ = −0,949 | `TIDAK ADA` | Tidak ada skrip/berkas/riwayat git yang memuatnya (pencarian `0,949`/`0.949`, `git log -S`, repositori proyek dan `thesis_v3`; pencarian riwayat thesis hanya untuk `0,949`) |
| P5 kecukupan konteks (sufficiency) | `TIDAK ADA` | Keluaran judge sufficiency B/C/D (belum pernah dijalankan; modul `llm_judge_context_relevance_v1.py` tidak memilikinya) |
| P11 trustScore rata-rata item B dan D | `TIDAK ADA` di rekaman (B/D menyimpan `trust_weight = None`) | Perlu query Neo4j atas `answer_id` item B/D (bisa dihitung read-only, tidak dikerjakan di sini) |
| P12 status cache hangat/dingin, pemeriksaan log retry A/B/D | `TIDAK ADA` / sebagian | Tidak ada field/log status cache; log retry hanya diperiksa untuk C |
| P19(c) puncak RSS saat dua indeks dimuat | `TIDAK ADA` | Log RSS/`ru_maxrss` tidak pernah direkam |
| P19(b) skrip penghasil "74 %" | `TIDAK ADA` | Skrip/log penghitung angka itu |
| P19(a) verifikasi bahwa kolom sumber `Score` adalah net-score | `TIDAK ADA` | Pemeriksaan data mentah SORD di `00_datasource/` tidak dilakukan |
| P14 kontrol ctxrel untuk DeepSeek dan Qwen | `TIDAK ADA` hasilnya (kelayakan dilaporkan) | Skrip kecil + 294 panggilan (≈ 0,06 USD), tidak dijalankan |
| P16 kepastian formal pool penuh `max == min` | Sebagian | Pool penuh sim tidak disimpan; hanya `candidate_pool_size` dan 5 item akhir |
| P20 | Hanya kelayakan; α=0 pada test ditolak gerbang `check_cv2_posthoc_run` | Perubahan kode kecil + amandemen bila ingin dijalankan |
