# Verifikasi listing Cypher Kondisi C terhadap c_retrieval v5

Sumber kode: `llm/c_graphrag/c_graphrag.py` (tidak berubah sejak commit `206f081` yang tercatat di manifest run uji; `git diff 206f081 -- llm/c_graphrag/c_graphrag.py llm/common/anchors.py` kosong). Tidak ada kondisi dijalankan ulang, tidak ada API generator/judge. Neo4j hanya dibaca (`default_access_mode="READ"`), untuk V2e dan satu pemeriksaan tambahan.

## Fakta run

- Run uji: `results/c_v2_posthoc_test/condition_c_…_n384_…_v5-alpha0-25_v3_dc94ff58f6.jsonl`. Pada baris rekaman: `config.c_retrieval_version = "v5"`, `config.alpha = 0.25`, `config.v5 = {n_b_answers: 10, answer_scan_max: 50, answer_weight: "accepted=1.0 else trustScore", filter: "unaccepted_net_score<0+refill_by_sim", b_only_w_qq: 1.0}`. Manifest: `git.commit_sha = 206f0818…`, `config_hash = dc94ff58f6`.
- Pada v5, `traverse_graph()` dipanggil dengan `trust_weights=v5` = `True` (`c_graphrag.py:1294-1296`). Jadi yang dijalankan adalah cabang v5 (`w1`/`w3` dari `_qa_weight_cypher`, plus `V5_SCORE_COL`), bukan cabang `r.weight`/`r3.weight` milik v4.

Kode pembantu (`c_graphrag.py:223-227`):
```python
def _qa_weight_cypher(rel_var: str) -> str:
    return f"CASE WHEN type({rel_var}) = 'HAS_ACCEPTED_ANSWER' THEN 1.0 ELSE coalesce(a.trustScore, 0.0) END"

V5_SCORE_COL = ", a.score AS answer_score"
```
Penyusunan (`c_graphrag.py:569-571`): `w1, w3, sc = (_qa_weight_cypher("r"), _qa_weight_cypher("r3"), V5_SCORE_COL) if trust_weights else ("r.weight", "r3.weight", "")`. Pola relasi: `fetch_pattern = "|".join(fetch_types)`, default `HAS_ACCEPTED_ANSWER|HAS_ANSWER`; `relation_pattern` default `IS_RELATED_TO|TAG_COOCCUR|EMBED_SIM` (`DEFAULT_EDGE_TYPES`, baris 269).

## 1. Tabel ringkas

| Baris listing | Status | Catatan |
|---|---|---|
| L1 `UNWIND $anchor_ids AS anchor_id`, `MATCH (anchor:Question {id: anchor_id})-[r:…]->(a:Answer)`, `WHERE NOT a.id IN $exclude_a` | sama | `c_graphrag.py:575-577`. Pola relasi dibangun dari `fetch_pattern`. |
| L1 `RETURN anchor_id AS via_question_id, anchor.title AS via_question_title` | sama | baris 578 |
| L1 `a.id AS answer_id, a.body AS answer_body` | sama | baris 579 |
| L1 `a.score AS answer_score` | beda (urutan) | Ada di kode (via `{sc}`) tetapi **setelah** `is_accepted`, bukan sebelum `answer_trust_score`. Urutan kolom tidak mempengaruhi hasil. |
| L1 `a.trustScore AS answer_trust_score`, `a.isAccepted AS is_accepted` | sama | baris 579-580 |
| L1 `edge_weight` | **TIDAK ADA di listing** | Kode mengembalikan `{w1} AS edge_weight` (baris 580). |
| L1 `1 AS hop`, `type(r) AS rel_type` | sama | baris 580-581 |
| L1 `ORDER BY a.id ASC` | sama | baris 582 |
| L1 kolom `anchor_id` | **TIDAK ADA di listing** | Tidak dikembalikan Cypher; ditambahkan di Python: `c["anchor_id"] = c["via_question_id"]` (baris 588). |
| L2 `UNWIND`, `MATCH … -[r2:IS_RELATED_TO\|TAG_COOCCUR\|EMBED_SIM]->(q2:Question)`, `WHERE NOT q2.id IN $exclude_q` | sama | baris 598-600 |
| L2 `MATCH (q2)-[r3:HAS_ACCEPTED_ANSWER\|HAS_ANSWER]->(a:Answer)`, `WHERE NOT a.id IN $exclude_a` | sama | baris 601-602 |
| L2 `WITH … CASE WHEN a.isAccepted THEN 1.0 ELSE a.trustScore END AS w_ans` | **beda** | Kode memakai `CASE WHEN type(r3) = 'HAS_ACCEPTED_ANSWER' THEN 1.0 ELSE coalesce(a.trustScore, 0.0) END`, bukan `a.isAccepted`, dan memakai `coalesce`. |
| L2 `WITH … w_ans` lalu `WITH … (r2.weight * w_ans) AS edge_weight` (dua `WITH`) | **beda** | Kode hanya satu `WITH anchor_id, q2, a, r2, r3, (r2.weight * {w3}) AS edge_weight` (baris 603); tidak ada alias `w_ans`. |
| L2 `ORDER BY edge_weight DESC, a.id ASC` / `LIMIT 50` | sama | baris 604-605 |
| L2 `RETURN … a.score AS answer_score` | sama (urutan beda) | Dari `{sc}`, setelah `is_accepted`. |
| L2 `r2.weight AS w_qq, w_ans, edge_weight` | **beda** | Kode hanya mengembalikan `edge_weight`. `w_qq` dan `w_ans` **tidak** dikembalikan. |
| L2 `2 AS hop`, `(type(r2) + '->' + type(r3)) AS rel_type`, `anchor_id` | sama | baris 607-609 |
| Parameter `$anchor_ids`, `$exclude_a`, `$exclude_q` | sama | `anchor_ids=`, `exclude_a=`, `exclude_q=` (baris 584, ~611); `exclude_q`/`exclude_a` berisi `[-1]` bila kosong (baris 563-564). |

## Jawaban per pertanyaan

### V1
a. Kolom RETURN dan alias sama, dengan dua selisih: (i) kode menambah `edge_weight`, (ii) `answer_score` bergeser ke setelah `is_accepted`. `ORDER BY a.id ASC` sama. `anchor_id` pada satu hop ditambahkan di Python.

b. **Ya**, kode mengembalikan `edge_weight` pada satu hop (baris 580): `CASE WHEN type(r) = 'HAS_ACCEPTED_ANSWER' THEN 1.0 ELSE coalesce(a.trustScore, 0.0) END AS edge_weight`.

c. Dua hal berbeda. Untuk **bobot** (`edge_weight`), kode memakai `type(r)`/`type(r3)`; untuk **kolom `is_accepted`** (yang dipakai profil dan filter Python `_is_negative_unaccepted`, baris 926-930), kode mengembalikan `a.isAccepted`. Pemeriksaan data (read-only): relasi `HAS_ACCEPTED_ANSWER` 270.988, seluruhnya menuju jawaban dengan `isAccepted = true`; relasi `HAS_ANSWER` 454.807, tidak satu pun menuju jawaban `isAccepted = true`; `isAccepted` tidak pernah null (0 dari 725.795 jawaban). Jadi kedua kriteria setara di graf ini, tetapi yang tertulis di kode untuk bobot adalah `type(...)`.

### V2
a. Kode memakai `CASE WHEN type(r3) = 'HAS_ACCEPTED_ANSWER' THEN 1.0 ELSE coalesce(a.trustScore, 0.0) END` (baris 223-224), bukan `a.isAccepted`. `coalesce(a.trustScore, 0.0)` **ada**, sehingga `edge_weight` tidak menjadi null karena trustScore. Pengecekan data: `trustScore` null = 0 dari 725.795 jawaban, jadi `coalesce` tidak pernah aktif di data ini.

b. Hanya `edge_weight` yang dikembalikan; `w_qq` dan `w_ans` tidak ada sebagai kolom maupun alias (baris 603, 606-609). Listing yang ditulis apa adanya memang bermasalah: `RETURN … r2.weight AS w_qq, w_ans, edge_weight` merujuk `w_ans` dan `w_qq` yang tidak didefinisikan di kode asli.

c. `LIMIT 50` berlaku **total** untuk seluruh hasil kueri (semua anchor digabung), setelah `UNWIND` atas ketiga anchor, bukan per anchor (tidak ada partisi per `anchor_id`). Pemotongan terjadi di Cypher, **sebelum** deduplikasi apa pun; deduplikasi (jawaban sama dari beberapa jalur) dilakukan belakangan di Python pada tahap fusi (lihat `alt_paths` / `alt_paths_for`, baris ~1022). Rincian fungsi dedup tidak saya telusuri baris demi baris, lihat bagian "Tidak dapat dipastikan".

d. Tidak ada `DISTINCT` maupun agregasi di kedua kueri (baris 573-612). Kolom tambahan dibanding listing: `edge_weight` pada L1; `answer_score` pada keduanya (di listing L1 tidak ada, di L2 ada); `anchor_id` pada L1 ditambahkan di Python. `author_weight` ditambahkan di Python hanya bila `use_author_trust` aktif.

e. **Tidak pernah null.** Query agregat read-only atas seluruh graf:

| Relasi | Jumlah | `r.weight` null | min | maks |
|---|---|---|---|---|
| IS_RELATED_TO | 151.094 | 0 | 0,0 | 1,0000001 |
| TAG_COOCCUR | 11.841.429 | 0 | 0,6 | 0,6 |
| EMBED_SIM | 10.141.497 | 0 | 0,4 | 0,4 |

(Bobot IS_RELATED_TO bernilai 0,0 pada sebagian relasi; itu bukan null dan menghasilkan `edge_weight` 0.)

### V3
a. **Tidak ada** filter jawaban negatif di Cypher. Kedua kueri hanya memfilter `NOT a.id IN $exclude_a` dan `NOT q2.id IN $exclude_q` (kebocoran). Filter net-score dilakukan di Python pada `fuse_and_rank`: `_is_negative_unaccepted` (baris 926-930: non-accepted dan `answer_score < 0`; skor hilang tidak disaring), dipakai di baris 1107-1108, dengan refill berdasarkan kemiripan. Ini sesuai pernyataan Bab IV (filter setelah penggabungan, di Python).

b. Run uji memakai **v5** (`c_retrieval_version = "v5"`, α = 0,25). Listing yang diberikan, dengan `edge_weight` dan `answer_score` yang disesuaikan, mewakili v5 jalur `traverse_graph`. Catatan penting: pada v5, kandidat jalur pertama berasal juga dari `fetch_answer_pool` (kueri ketiga, baris 619-645, untuk 10 jawaban hasil pencarian B) yang **tidak ada** di kedua listing.

c. Nama parameter sama: `$anchor_ids`, `$exclude_a`, `$exclude_q`.

## 2. Versi listing yang benar menurut kode (siap salin; gaya `lstlisting` tidak diubah)

Listing 1 (satu hop; `{fetch}` = `HAS_ACCEPTED_ANSWER|HAS_ANSWER`):
```
UNWIND $anchor_ids AS anchor_id
MATCH (anchor:Question {id: anchor_id})
      -[r:HAS_ACCEPTED_ANSWER|HAS_ANSWER]->(a:Answer)
WHERE NOT a.id IN $exclude_a
RETURN anchor_id AS via_question_id,
       anchor.title AS via_question_title,
       a.id AS answer_id,
       a.body AS answer_body,
       a.trustScore AS answer_trust_score,
       a.isAccepted AS is_accepted,
       a.score AS answer_score,
       CASE WHEN type(r) = 'HAS_ACCEPTED_ANSWER' THEN 1.0
            ELSE coalesce(a.trustScore, 0.0) END AS edge_weight,
       1 AS hop,
       type(r) AS rel_type
ORDER BY a.id ASC
```

Listing 2 (dua hop):
```
UNWIND $anchor_ids AS anchor_id
MATCH (anchor:Question {id: anchor_id})
      -[r2:IS_RELATED_TO|TAG_COOCCUR|EMBED_SIM]->(q2:Question)
WHERE NOT q2.id IN $exclude_q
MATCH (q2)-[r3:HAS_ACCEPTED_ANSWER|HAS_ANSWER]->(a:Answer)
WHERE NOT a.id IN $exclude_a
WITH anchor_id, q2, a, r2, r3,
     (r2.weight * CASE WHEN type(r3) = 'HAS_ACCEPTED_ANSWER' THEN 1.0
                       ELSE coalesce(a.trustScore, 0.0) END) AS edge_weight
ORDER BY edge_weight DESC, a.id ASC
LIMIT 50
RETURN q2.id AS via_question_id,
       q2.title AS via_question_title,
       a.id AS answer_id,
       a.body AS answer_body,
       a.trustScore AS answer_trust_score,
       a.isAccepted AS is_accepted,
       a.score AS answer_score,
       edge_weight,
       2 AS hop,
       (type(r2) + '->' + type(r3)) AS rel_type,
       anchor_id
```

Penjelasan teks yang selaras dengan kode: bobot jawaban 1,0 bila relasi `HAS_ACCEPTED_ANSWER`, selain itu `trustScore` (0,0 bila hilang); pada dua hop bobot jalur = bobot relasi Question–Question `r2.weight` × bobot jawaban; `LIMIT 50` berlaku total atas ketiga anchor.

## 3. Tidak dapat dipastikan

- Titik dan cara persis deduplikasi jawaban kembar antar-jalur (fungsi `alt_paths_for` / tahap fusi di `fuse_and_rank`, ~baris 1022 dan sekitarnya) tidak saya baca baris demi baris; yang pasti hanyalah bahwa Cypher tidak memakai `DISTINCT` dan `LIMIT 50` mendahului dedup Python.
- Nomor baris `ORDER BY`/`RETURN` listing 2 saya sebut dari grep dan pembacaan sebagian (573-614); selisih ±1 baris mungkin ada.
- Graf Neo4j yang diquery saat ini adalah keadaan sekarang, bukan snapshot saat run (31 Okt 2026); manifest hanya mencatat `trustScoreVersion = v3-logscore`. Jawaban V1c/V2a/V2e menggambarkan graf sekarang.
- Nilai `r2.weight` maksimum 1,0000001 (artefak float); tidak berdampak pada perhitungan.
