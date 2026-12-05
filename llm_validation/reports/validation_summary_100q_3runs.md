# LLM-as-a-Judge validation: consolidated report (100 questions x 3 runs)

*Bukti pendukung untuk instrumen penilaian (juri) pada eksperimen utama (penurunan halusinasi melalui GraphRAG berbobot kepercayaan); bukan kontribusi penelitian tersendiri. Hanya data validasi 100 pertanyaan; hasil 384 pertanyaan tidak dicampur.*

Laporan dua run historis dipertahankan (`validation_summary_100q.md`, dll.). Tabel rinci: `validation_tables_100q_3runs.md`, `inter_judge_agreement_100q_3runs.md`, `test_retest_100q_3runs.md`, `judge_sensitivity_validation_100q_3runs.md`, `api_usage_run3.md`.

## A. Configuration
Juri: Llama-3.3-70B-Instruct-Turbo (FP8), DeepSeek-V3.2 (reasoning off), Qwen3-235B-A22B-Instruct-2507; panel resmi (median 2-dari-3); judge-v2.3, suhu 0, kontrak jawaban-diterima, parser pv2.3-1, blinding blind-v3, tanpa seed/top_p; semua tidak berubah. Dataset beku 100 pertanyaan / 400 varian (200 benar, 100 parsial, 100 penuh), hash dataset `02f70204...`. 3 run: Run 1-2 (2.400 prediksi) dipakai ulang tanpa perubahan, Run 3 (1.200) dijalankan baru dengan inferensi segar dan run id pada cache key.

## B. Integrity checks
- Prediksi individual: **3600** (2.400 lama + 1.200 baru); keputusan panel 1.200. Pertanyaan 100, varian 400; kebenaran dasar benar/parsial/penuh = 200/100/100.
- Kegagalan teknis: **0**; ABSTAIN: **0**; cakupan 100%.
- Biaya Run 3: **1.13 USD** (1203 percobaan berbayar; cap 6 USD); ketidakcocokan model yang disajikan: 0; reasoning terdeteksi: 0.
- Regresi: perhitungan ulang Run 1-2 dengan kode tiga-run menghasilkan titik estimasi dan CI yang identik dengan hasil dua-run tersimpan (selisih absolut maksimum 0).

## C. Method 1: controlled injection (3 run digabung; CI 95% bootstrap klaster)
| Unit | Akurasi | Sensitivitas | Spesifisitas | Presisi | F1 |
|---|---|---|---|---|---|
| Llama-3.3-70B | 0.65 [0.62, 0.68] | 0.30 [0.25, 0.35] | 1.00 [0.99, 1.00] | 0.99 [0.98, 1.00] | 0.46 [0.40, 0.52] |
| DeepSeek-V3.2 | 0.77 [0.74, 0.80] | 0.59 [0.54, 0.65] | 0.95 [0.93, 0.98] | 0.93 [0.89, 0.96] | 0.72 [0.68, 0.76] |
| Qwen3-235B | 0.76 [0.72, 0.79] | 0.56 [0.50, 0.61] | 0.96 [0.92, 0.99] | 0.93 [0.87, 0.98] | 0.70 [0.65, 0.74] |
| Panel | 0.74 [0.71, 0.77] | 0.50 [0.45, 0.56] | 0.98 [0.96, 1.00] | 0.96 [0.93, 0.99] | 0.66 [0.61, 0.71] |

- Panel: akurasi 0.74 [0.71, 0.77], sensitivitas 0.50 [0.45, 0.56], spesifisitas 0.98 [0.96, 1.00]. Konfusi biner panel (3 run): TN 589, FP 11, FN 298, TP 302.
- Deteksi parsial vs penuh (panel): 0.21 [0.13, 0.28] vs 0.80 [0.73, 0.87].
- Akurasi tertinggi: DeepSeek-V3.2 (0.773). Panel vs juri tunggal (akurasi): Llama-3.3-70B +0.093 [+0.064, +0.121], DeepSeek-V3.2 -0.031 [-0.050, -0.011], Qwen3-235B -0.016 [-0.033, +0.003]; panel tidak lebih akurat daripada juri tunggal terbaik kecuali CI menunjukkan sebaliknya.
- V1 vs V2 (jawaban benar dikenali): panel 300/300 vs 289/300 (eksploratif).

## D. Method 2: inter-judge agreement (per run)
Kappa berpasangan 0.50-0.75; alfa Krippendorff tiga juri 0.59-0.62; Fleiss 0.59-0.62; kesepakatan penuh 76.5%-78.5%. Kesepakatan bukan akurasi.

## E. Method 3: test-retest
Kesepakatan biner berpasangan antar run 94.2%-98.5% (semua unit, semua pasangan). Konsistensi tiga run (label biner sama di ketiga run): Llama-3.3-70B 97.5%, DeepSeek-V3.2 94.5%, Qwen3-235B 92.8%, Panel 96.0%. Kesepakatan berpasangan lebih longgar daripada konsistensi tiga run. Repeatabilitas bukan akurasi.

## F. Method 4: judge sensitivity (set validasi, GT 50%)
| Juri | Run 1 HR | Run 2 HR | Run 3 HR | Rata-rata | SD | GT | Selisih (pp) [CI 95%] |
|---|---|---|---|---|---|---|---|
| Llama-3.3-70B | 15.5% | 15.0% | 15.0% | 15.2% | 0.29 pp | 50% | -34.8 [-37.6, -32.2] |
| DeepSeek-V3.2 | 31.5% | 32.2% | 32.2% | 32.0% | 0.43 pp | 50% | -18.0 [-21.2, -15.0] |
| Qwen3-235B | 29.2% | 31.0% | 29.8% | 30.0% | 0.90 pp | 50% | -20.0 [-23.1, -16.8] |
| Panel | 25.8% | 26.8% | 25.8% | 26.1% | 0.58 pp | 50% | -23.9 [-26.7, -21.3] |

Seluruh juri mendeteksi lebih sedikit halusinasi daripada kebenaran dasar (HR di bawah 50%), konsisten dengan sensitivitas terbatas; selisih terhadap GT dan CI di atas. Leave-one-judge-out (eksploratif): lihat laporan sensitivitas.

## G. Dua run vs tiga run (deskriptif)
| Unit | Metrik | 2 run | 3 run | Lebar CI 2 run | Lebar CI 3 run |
|---|---|---|---|---|---|
| Llama-3.3-70B | accuracy | 0.650 | 0.650 | 0.055 | 0.054 |
| Llama-3.3-70B | sensitivity | 0.302 | 0.302 | 0.112 | 0.107 |
| Llama-3.3-70B | specificity | 0.998 | 0.998 | 0.007 | 0.005 |
| DeepSeek-V3.2 | accuracy | 0.774 | 0.773 | 0.059 | 0.057 |
| DeepSeek-V3.2 | sensitivity | 0.593 | 0.593 | 0.110 | 0.107 |
| DeepSeek-V3.2 | specificity | 0.955 | 0.953 | 0.052 | 0.053 |
| Qwen3-235B | accuracy | 0.759 | 0.758 | 0.069 | 0.066 |
| Qwen3-235B | sensitivity | 0.560 | 0.558 | 0.115 | 0.110 |
| Qwen3-235B | specificity | 0.958 | 0.958 | 0.068 | 0.067 |
| Panel | accuracy | 0.745 | 0.743 | 0.059 | 0.058 |
| Panel | sensitivity | 0.507 | 0.503 | 0.110 | 0.105 |
| Panel | specificity | 0.983 | 0.982 | 0.035 | 0.035 |

Run 3 mempersempit CI sedikit tetapi tidak mengubah gambaran utama; tambahan run tidak meningkatkan akurasi juri dan tidak menghilangkan bias, hanya mengurangi variasi pengulangan. Pengulangan bukan sampel independen: unit independen tetap 100 pertanyaan, sehingga lebar CI terutama ditentukan jumlah pertanyaan.

## H. Overall assessment
Panel bersifat konservatif: spesifisitas 0.98 dengan sensitivitas 0.50, sehingga jawaban yang ditandai hampir pasti keliru tetapi sekitar separuh kesalahan sisipan, terutama yang parsial, tidak terdeteksi. Tingkat halusinasi absolut dari juri ini kemungkinan lebih rendah daripada tingkat sebenarnya; validasi ini tidak menunjukkan apakah kekurangan deteksi sama di semua kondisi. Tingkat halusinasi resmi tidak dikoreksi.

## I. Limitations
- Run 3 diputuskan setelah hasil dua run diketahui (post hoc); target tiga run ditetapkan sebelum melihat Run 3. Run 3 final; tidak ada run tambahan.
- Perluasan 30 ke 100 pertanyaan juga post hoc; penyaringan condong ke pertanyaan dengan klaim yang dapat diverifikasi objektif; sampel tidak mewakili seluruh SORD; tingkat penerimaan sampel (5,6% awal vs 15,7% tambahan) mencerminkan upaya pemeriksaan yang berbeda.
- Halusinasi sintetis; prevalensi 50% sehingga presisi tidak dapat dialihkan ke data utama.
- Varian per pertanyaan dan pengulangan saling bergantung; CI bootstrap klaster tingkat pertanyaan.
- Rubrik berbasis referensi mungkin tidak menandai kesalahan terverifikasi yang tidak dibantah referensi (dugaan, belum terbukti); V2 sedikit lebih sering ditandai daripada V1 (eksploratif).
- Satu penyedia dan satu snapshot model; hasil tidak menetapkan akurasi juri pada seluruh SORD.
