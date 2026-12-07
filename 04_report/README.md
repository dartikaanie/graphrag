# 04 Report

Hasil semua run, analisis hasil, dan bahan Bab 5 serta lampiran.
Isi folder ini adalah **symlink** ke lokasi asli.

| Isi | Lokasi asli | Keterangan |
|---|---|---|
| `hasil_run/` | `results/` | output evaluasi, registry run (`run_registry.json`), angka Bab 5 |
| `log_run/` | `logs/` | log run dan riwayat panel judge |
| `analisis/` | `reports/` | audit leakage, analisis error, draft amandemen |
| `laporan_hasil/` | `laporan_hasil/` | hitung ulang dan verifikasi setiap angka laporan (tanpa API) |
| `analisis_abstain/`, `analisis_latensi/`, `benchmark_latensi/` | `analysis_abstain/`, `analysis_latency/`, `bench_latency/` | analisis tambahan |
| `lampiran/`, `listings/` | `lampiran/`, `listings/` | lampiran tesis dan potongan code |
| `docs/` | `docs/` | ringkasan perbandingan trust, analisis tanpa accepted answer |

## Bahan utama Bab 5

| Bahan | File |
|---|---|
| Perbandingan A, B, C-Acc, C-Acc+Vote | `results/main_cells_report.md` |
| Angka dan uji berpasangan Bab 5 | `results/bab5_fill_in_v2.md` (`bab5_fill_in_v2.py`, `bab5_common.py`) |
| Studi kasus dan statistik konteks | `results/ch5/REPORT.md` (`build_ch5.py`) |
| Verifikasi angka | `laporan_hasil/LAPORAN_HASIL.md`, `laporan_hasil/konfirmasi_angka.csv` |

Catatan: `results/official_report.md`, `results/posthoc_cv2_report.md`, dan `results/bab5_*` masih memuat baris Kondisi D. Rencana pengeluarannya ada di `docs/AMENDMENT21_DRAFT_D_REMOVED.md`.

## Arsip

Hasil sebelum run resmi: `results/_archive/`, `results/archive/`, `logs/_archive/`, dan `archived/`.
