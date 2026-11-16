# laporan_hasil
Jalankan dari akar repo (hanya-baca terhadap data mentah; tidak memanggil LLM):

    python3 -I laporan_hasil/hitung_ulang.py     # menulis laporan_hasil/csv/*.csv
    python3 -I laporan_hasil/laporan_tulis.py    # menulis konfirmasi_angka.csv dan LAPORAN_HASIL.md
    python3 -I laporan_hasil/verifikasi_angka.py # setiap angka di laporan harus ada di salah satu CSV

Butuh pandas dan dependensi repo (registri run `results/run_registry.json`). Sumber angka: `LAPORAN_HASIL.md`; jejak angka: `csv/` dan `konfirmasi_angka.csv`.
