# Demo sidang: panduan dan checklist

Dashboard demo memperlihatkan lima kondisi tesis: **A, B-vec, B-Acc, C-Acc, C-Acc+Vote**.
Menu: *Ringkasan kondisi* · *Jalankan (single)* · *Record & evaluasi* · *Bandingkan kondisi*.
Varian eksploratif dan Kondisi D tidak ada di menu.

## 1. Menjalankan

```bash
# terminal 1 (dari akar repo)
cd backend && uvicorn app.main:app --port 8000
# terminal 2
cd frontend && npm run dev        # buka http://localhost:5173 -> halaman Ringkasan kondisi
```

## 2. Checklist sebelum sidang (H-1 dan 30 menit sebelum mulai)

- [ ] Drive **T7 Shield** terpasang (`ls /Volumes` menampilkan `T7 Shield`). Parquet dan KG workspace ada di drive ini (`.env`: `QUESTIONS_PARQUET`, `ANSWERS_PARQUET`, `KG_WORKSPACE_DIR`).
- [ ] Neo4j berjalan (dibutuhkan B-Acc, C-Acc, C-Acc+Vote).
- [ ] API key aktif: OpenAI (generasi gpt-4o-mini) dan DeepInfra (judge).
- [ ] Pemanasan: jalankan satu soal di **C-Acc+Vote** dan satu di **B-vec**. Run pertama memuat indeks FAISS dan model embedding (sekitar 1 menit); run berikutnya beberapa detik.
- [ ] `cd backend && python -m pytest tests -q` lulus.
- [ ] Laptop tidak sleep, charger terpasang, Wi-Fi tersedia (API).

## 3. Alur demo yang disarankan (sekitar 10 menit)

1. **Ringkasan kondisi**: HR per kondisi (metrik utama), FR, ABSTAIN, sitasi valid, latensi.
2. **Bandingkan kondisi** dengan salah satu soal di bawah: lima jawaban berdampingan beserta label panel.
3. Klik **Detail mekanisme** pada C-Acc+Vote:
   - urutan pertanyaan → anchor → traversal 1-hop → 2-hop → semantic expansion;
   - badge bobot (`sim`, `sim_norm`, `trust`, `accepted`, `final`) dan perhitungan `final = (1 − α)·sim_norm + α·trust`;
   - kandidat di bawah cutoff, prompt verbatim, jawaban dengan sitasi yang disorot, evaluasi tiap judge (klaim, alasan).
4. **Jalankan (single)**: soal yang sama di C-Acc+Vote secara langsung, lalu **Evaluasi** dengan 1–3 judge (estimasi biaya tampil sebelum konfirmasi).

### Soal contoh (dari run official)

| Question ID | Judul | A | B-vec | B-Acc | C-Acc | C-Acc+Vote | Konteks C |
|---|---|---|---|---|---|---|---|
| 42729059 | multi-region deployment in Azure using ARM | PENUH | ABSTAIN | ABSTAIN | FAKTUAL | FAKTUAL | 1-hop + 2-hop |
| 59157364 | How to support both kinds of URLs | PENUH | PENUH | PENUH | PENUH | FAKTUAL | 1-hop + 2-hop |
| 10825926 | Why does Python 3 round half to even? | SEBAGIAN | FAKTUAL | FAKTUAL | FAKTUAL | FAKTUAL | 1-hop + semantic expansion |
| 73272235 | Multicast datagrams filtered when routed back to the origin | PENUH | PENUH | PENUH | FAKTUAL | FAKTUAL | 1-hop |
| 63497365 | Detect touch move event on mobile divices | FAKTUAL | PENUH | SEBAGIAN | SEBAGIAN | FAKTUAL | 1-hop + 2-hop |

PENUH = HALUSINASI_PENUH, SEBAGIAN = HALUSINASI_SEBAGIAN. Jawaban run langsung bisa berbeda dari run official
(generator gpt-4o-mini tidak deterministik); retrieval dan prompt-nya identik.

## 4. Kalau ada masalah saat sidang

| Gejala | Tindakan |
|---|---|
| Run gagal: "No files found ... parquet" | Drive T7 Shield belum terpasang. Pasang, lalu restart backend. |
| Run C/B-Acc gagal koneksi Neo4j | Tampilkan record **official** soal yang sama (semua detail dan evaluasi sudah tersimpan). |
| API error / tidak ada internet | Tampilkan record official; tombol Evaluasi tidak dibutuhkan karena record official sudah dinilai 3 judge. |
| Run pertama lambat | Wajar (memuat indeks); itulah alasan pemanasan. |

## 5. Yang dijamin oleh kode

- Run demo memakai preset beku (`backend/app/demo/presets.py`). Runner menolak berjalan jika config hasil `build_config` tidak sama persis dengan run official (`config_hash`).
- Hanya 384 soal uji yang bisa dijalankan; output ke `results/demo/`, tidak pernah ke file official.
- Evaluasi memakai kode judge tesis (judge-v2.3, ansrel-v1, ctxrel-v2) tanpa perubahan; hasil ke `results/demo/judge/`. Pasangan (item, judge) yang sudah punya hasil tidak dipanggil ulang.
- Agregasi: 1 judge → label judge; 2 judge → sepakat = label, berbeda = *tidak sepakat*; 3 judge → 2-dari-3 (panel tesis).
- Uji kesetaraan: `cd backend && python -m app.demo.check_equivalence --question-id 38118194` (berbayar, sekitar $0.003).
