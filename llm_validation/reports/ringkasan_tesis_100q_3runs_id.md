# Ringkasan Validasi LLM-as-a-Judge (100 Pertanyaan, 3 Pengulangan)

*Validasi ini merupakan bukti pendukung bagi instrumen penilaian pada eksperimen utama (penurunan halusinasi melalui GraphRAG berbobot kepercayaan), bukan kontribusi penelitian tersendiri.*

## Konfigurasi Validasi
Tiga juri LLM (Llama-3.3-70B-Instruct-Turbo, DeepSeek-V3.2 tanpa mode penalaran, Qwen3-235B-A22B-Instruct-2507) dan panel resmi (median dua dari tiga) menilai 400 varian jawaban dari 100 pertanyaan SORD (200 benar, 100 halusinasi parsial, 100 halusinasi penuh; setiap fakta diverifikasi independen). Setiap varian dinilai tiga kali oleh setiap juri (3.600 prediksi individual, 1.200 keputusan panel) dengan prompt judge-v2.3, suhu 0, dan agregasi panel yang tidak berubah. Pengulangan ketiga bersifat final dan diputuskan setelah hasil dua pengulangan diketahui. Seluruh prediksi selesai (0 kegagalan teknis, 0 ABSTAIN). Selang kepercayaan 95% memakai bootstrap klaster tingkat pertanyaan karena varian dan pengulangan tidak independen.

## Hasil Validasi
**Validitas deteksi.** Spesifisitas panel 0.98 [0.96, 1.00], sensitivitas 0.50 [0.45, 0.56], akurasi 0.74 [0.71, 0.77], F1 0.66. Sensitivitas juri: Llama 0.30, DeepSeek 0.59, Qwen 0.56. Kesalahan parsial jarang terdeteksi (panel 0.21), kesalahan penuh lebih sering (0.80). Akurasi tertinggi: DeepSeek-V3.2 (0.77); panel tidak otomatis paling akurat.

**Kesepakatan antarjuri (per pengulangan).** Kappa berpasangan 0.50-0.75; alfa Krippendorff tiga juri 0.59-0.62; kesepakatan penuh 76.5%-78.5%. Kesepakatan tinggi tidak membuktikan ketepatan.

**Konsistensi uji-ulang.** Kesepakatan biner berpasangan antar pengulangan 94.2%-98.5%; label biner identik pada ketiga pengulangan: Llama-3.3-70B 97.5%, DeepSeek-V3.2 94.5%, Qwen3-235B 92.8%, Panel 96.0%. Konsistensi bukan akurasi.

**Sensitivitas juri.** Tingkat halusinasi terdeteksi (rata-rata 3 pengulangan) terhadap kebenaran dasar 50%: Llama-3.3-70B 15.2% (-34.8 pp), DeepSeek-V3.2 32.0% (-18.0 pp), Qwen3-235B 30.0% (-20.0 pp), Panel 26.1% (-23.9 pp). Seluruh juri berada di bawah kebenaran dasar.

## Implikasi Hasil Validasi
Instrumen penilaian bersifat konservatif: jawaban yang ditandai hampir pasti keliru, tetapi sekitar separuh kesalahan sisipan (terutama parsial) tidak terdeteksi, sehingga tingkat halusinasi absolut kemungkinan lebih rendah daripada tingkat sebenarnya. Perbandingan antar-kondisi bermakna hanya bila kegagalan deteksi serupa antar kondisi, yang tidak dapat dipastikan di sini. Tingkat halusinasi resmi tidak dikoreksi. Keterbatasan: perluasan data dan pengulangan ketiga diputuskan post hoc; sampel condong ke pertanyaan dengan klaim yang dapat diverifikasi dan tidak mewakili seluruh SORD; halusinasi bersifat sintetis dengan prevalensi 50%; satu penyedia dan satu snapshot model; pengulangan tambahan tidak meningkatkan akurasi maupun menghilangkan bias, hanya memperjelas stabilitas.
