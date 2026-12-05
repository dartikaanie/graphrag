# Test-retest consistency: 100 questions, 3 runs

*Bukti pendukung untuk instrumen penilaian (juri) pada eksperimen utama (penurunan halusinasi melalui GraphRAG berbobot kepercayaan); bukan kontribusi penelitian tersendiri. Hanya data validasi 100 pertanyaan; hasil 384 pertanyaan tidak dicampur.*

## Berpasangan (CI 95% bootstrap klaster pada kesepakatan)
| Unit | Pasangan run | n cocok | Kesepakatan [CI 95%] | Kappa | Label berubah | Perubahan ABSTAIN |
|---|---|---|---|---|---|---|
| Llama-3.3-70B | run1-run2 | 400 | 98.0% [96.5%, 99.2%] | 0.923 | 8 | 0 |
| Llama-3.3-70B | run1-run3 | 400 | 98.5% [97.2%, 99.5%] | 0.942 | 6 | 0 |
| Llama-3.3-70B | run2-run3 | 400 | 98.5% [97.2%, 99.5%] | 0.941 | 6 | 0 |
| DeepSeek-V3.2 | run1-run2 | 400 | 96.2% [94.2%, 98.2%] | 0.914 | 15 | 0 |
| DeepSeek-V3.2 | run1-run3 | 400 | 97.2% [95.5%, 98.8%] | 0.937 | 11 | 0 |
| DeepSeek-V3.2 | run2-run3 | 400 | 95.5% [93.2%, 97.5%] | 0.897 | 18 | 0 |
| Qwen3-235B | run1-run2 | 400 | 94.2% [92.2%, 96.2%] | 0.863 | 23 | 0 |
| Qwen3-235B | run1-run3 | 400 | 96.0% [94.0%, 97.8%] | 0.904 | 16 | 0 |
| Qwen3-235B | run2-run3 | 400 | 95.2% [93.0%, 97.2%] | 0.888 | 19 | 0 |
| Panel | run1-run2 | 400 | 97.0% [95.2%, 98.5%] | 0.923 | 12 | 0 |
| Panel | run1-run3 | 400 | 98.0% [96.5%, 99.2%] | 0.948 | 8 | 0 |
| Panel | run2-run3 | 400 | 97.0% [95.0%, 98.5%] | 0.923 | 12 | 0 |

## Konsistensi tiga run (dibedakan dari kesepakatan berpasangan)
| Unit | n | Label biner sama di 3 run | Label 4 kelas sama di 3 run | Alfa | Fleiss | HR rata-rata | SD | Min | Maks |
|---|---|---|---|---|---|---|---|---|---|
| Llama-3.3-70B | 400 | 97.5% | 97.0% | 0.935 | 0.935 | 15.2% | 0.29 pp | 15.0% | 15.5% |
| DeepSeek-V3.2 | 400 | 94.5% | 92.5% | 0.916 | 0.916 | 32.0% | 0.43 pp | 31.5% | 32.2% |
| Qwen3-235B | 400 | 92.8% | 90.2% | 0.885 | 0.885 | 30.0% | 0.90 pp | 29.2% | 31.0% |
| Panel | 400 | 96.0% | 94.0% | 0.931 | 0.931 | 26.1% | 0.58 pp | 25.8% | 26.8% |

Kesepakatan berpasangan membandingkan dua run; kolom "sama di 3 run" mensyaratkan label identik pada ketiganya sehingga lebih ketat. Alfa/Fleiss tiga run dihitung pada tiga pengulangan sebagai tiga rater. Kolom HR = tingkat halusinasi terdeteksi per run (rata-rata, SD, min, maks atas 3 run). Repeatabilitas bukan akurasi: Llama paling konsisten sekaligus paling tidak sensitif.
