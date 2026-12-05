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
