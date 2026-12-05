"""Assemble results/bab5_fill_in_v2.md from bab5_auto_sections.md (computed) and bab5_manual_sections.md (code/KG reading)."""
import re
from pathlib import Path

R = Path(__file__).resolve().parent
parts = {}
for f in ("bab5_auto_sections.md", "bab5_manual_sections.md"):
    txt = (R / f).read_text(encoding="utf-8")
    for chunk in re.split(r"(?m)^(?=## P\d+\.)", txt):
        m = re.match(r"## P(\d+)\.", chunk)
        if m:
            parts[int(m.group(1))] = chunk.strip() + "\n"
assert sorted(parts) == list(range(1, 21)), sorted(parts)

HEAD = """# Pengisian data Bab V dan verifikasi Bab III/IV (P1–P20)

Ditulis untuk: penulis tesis (Anda) sebagai bahan isian Bab V; bukan teks yang langsung masuk bab.

**Cakupan.** Semua angka berasal dari artefak yang sudah ada (rekaman run, putusan judge, manifest, log, KG). Tidak ada Kondisi A/B/C/D yang dijalankan ulang dan tidak ada panggilan ke API generator atau judge. Sampel uji = 384 kueri beku (`llm/sample_ids/test_ids_v1.json`). Kondisi C = c_retrieval v5, α\\*=0,25, yaitu sel post-hoc R10 (`results/c_v2_posthoc_test`, putusan panel `results/posthoc_cv2_panel`); A, B, D = run official. Penilaian: `panel-v2` / `judge-v2.3`, ABSTAIN bila ≥2 judge ABSTAIN, selain itu median ordinal (ABSTAIN/FAKTUAL=0, SEBAGIAN=1, PENUH=2); kode `judge_panel_aggregate._aggregate_three` cocok dengan aturan itu. Tanpa p95, tanpa koreksi multiplisitas, uji berpasangan = McNemar tepat dua sisi (dan Wilcoxon untuk cosine, P9).

**Selisih antara instruksi dan kode/artefak yang perlu Anda ketahui**
1. **Status C.** C v5 α=0,25 adalah *post-hoc* (Amendment 19), bukan run official; kolom/baris "official" di `official_report.*` hanya memuat C lama. Semua angka C di sini berasal dari sel R10.
2. **Penanganan label `HALUSINASI_SEVERITY_UNSPECIFIED`.** Kode panel menambah satu kasus yang tidak ada di instruksi (label suara hallu dengan severity tak diketahui; mencoba kedua nilai). Pada test: 0 kasus (kolom "tak terspesifikasi" di P3 = 0), sehingga tidak berpengaruh.
3. **Hash parameter beku berbeda** antara A/B/D (`fcbee86cbb25`) dan C (`6d06a0618fef`) (P1, P13).
4. **Bab V (`Bab V - Evaluasi.tex`) masih kerangka berisi "todo…"; tidak ada angka hasil di dalamnya**, sehingga "Selisih dengan Bab V" di bawah hanya bisa membandingkan dengan angka yang disebut di instruksi Anda dan dengan keluaran lama.
5. **Hanya satu pembulatan yang konsisten** dengan instruksi: persen satu desimal dihitung dari pembilang/penyebut (tanpa membulatkan dulu). Tabel P9–P12 memakai titik desimal (keluaran skrip); P3–P7 dan P11 memakai koma.
6. **Pembacaan KG.** P13, P15, P19 memakai query Cypher *read-only* (agregat saja) ke Neo4j lokal untuk versi server, jumlah null, dan distribusi bobot/skor; ini bukan artefak berkas tetapi KG yang dipakai run. Ditandai di tiap butir.
7. **Python.** Skrip memakai `~/.pyenv/versions/3.10.9/bin/python` (butuh ≥3.10; Python sistem 3.9 tidak bisa mengimpor kode repo).

Reproduksi: `~/.pyenv/versions/3.10.9/bin/python results/bab5_fill_in_v2.py && python3 results/bab5_assemble.py`. Berkas: `results/bab5_fill_in_v2.py`, `bab5_common.py`, `bab5_manual_sections.md`, `bab5_assemble.py`, keluaran `bab5_per_item.csv`, `bab5_numbers.json`.

"""

TAIL = """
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
"""

body = "\n".join(parts[i] for i in range(1, 21))
(R / "bab5_fill_in_v2.md").write_text(HEAD + body + TAIL, encoding="utf-8")
print("written", len(HEAD + body + TAIL))
