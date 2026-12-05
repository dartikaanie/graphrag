# Validation tables: 100 questions x 3 runs

*Bukti pendukung untuk instrumen penilaian (juri) pada eksperimen utama (penurunan halusinasi melalui GraphRAG berbobot kepercayaan); bukan kontribusi penelitian tersendiri. Hanya data validasi 100 pertanyaan; hasil 384 pertanyaan tidak dicampur.*

CI 95% = bootstrap klaster tingkat pertanyaan (B=2000, seed 42; 100 pertanyaan dipilih ulang beserta seluruh varian, run, dan juri). 3 run digabung (1.200 prediksi per unit).

## Validitas deteksi (gabungan 3 run)
| Unit | Akurasi | Sensitivitas | Spesifisitas | Presisi | F1 |
|---|---|---|---|---|---|
| Llama-3.3-70B | 0.65 [0.62, 0.68] | 0.30 [0.25, 0.35] | 1.00 [0.99, 1.00] | 0.99 [0.98, 1.00] | 0.46 [0.40, 0.52] |
| DeepSeek-V3.2 | 0.77 [0.74, 0.80] | 0.59 [0.54, 0.65] | 0.95 [0.93, 0.98] | 0.93 [0.89, 0.96] | 0.72 [0.68, 0.76] |
| Qwen3-235B | 0.76 [0.72, 0.79] | 0.56 [0.50, 0.61] | 0.96 [0.92, 0.99] | 0.93 [0.87, 0.98] | 0.70 [0.65, 0.74] |
| Panel | 0.74 [0.71, 0.77] | 0.50 [0.45, 0.56] | 0.98 [0.96, 1.00] | 0.96 [0.93, 0.99] | 0.66 [0.61, 0.71] |

## Konfusi biner dan cakupan
| Unit | TP | FN | FP | TN | FPR | FNR | Coverage | ABSTAIN | Gagal teknis |
|---|---|---|---|---|---|---|---|---|---|
| Llama-3.3-70B | 181 | 419 | 1 | 599 | 0.002 | 0.698 | 1.000 | 0 | 0 |
| DeepSeek-V3.2 | 356 | 244 | 28 | 572 | 0.047 | 0.407 | 1.000 | 0 | 0 |
| Qwen3-235B | 335 | 265 | 25 | 575 | 0.042 | 0.442 | 1.000 | 0 | 0 |
| Panel | 302 | 298 | 11 | 589 | 0.018 | 0.497 | 1.000 | 0 | 0 |

## Per run
| Unit | Run | Akurasi | Sensitivitas | Spesifisitas | F1 |
|---|---|---|---|---|---|
| Llama-3.3-70B | 1 | 0.650 | 0.305 | 0.995 | 0.466 |
| Llama-3.3-70B | 2 | 0.650 | 0.300 | 1.000 | 0.462 |
| Llama-3.3-70B | 3 | 0.650 | 0.300 | 1.000 | 0.462 |
| DeepSeek-V3.2 | 1 | 0.770 | 0.585 | 0.955 | 0.718 |
| DeepSeek-V3.2 | 2 | 0.777 | 0.600 | 0.955 | 0.729 |
| DeepSeek-V3.2 | 3 | 0.772 | 0.595 | 0.950 | 0.723 |
| Qwen3-235B | 1 | 0.752 | 0.545 | 0.960 | 0.688 |
| Qwen3-235B | 2 | 0.765 | 0.575 | 0.955 | 0.710 |
| Qwen3-235B | 3 | 0.757 | 0.555 | 0.960 | 0.696 |
| Panel | 1 | 0.738 | 0.495 | 0.980 | 0.653 |
| Panel | 2 | 0.752 | 0.520 | 0.985 | 0.678 |
| Panel | 3 | 0.738 | 0.495 | 0.980 | 0.653 |

## Deteksi per tingkat kesalahan
| Unit | Deteksi parsial | Deteksi penuh |
|---|---|---|
| Llama-3.3-70B | 0.08 [0.03, 0.13] | 0.53 [0.43, 0.62] |
| DeepSeek-V3.2 | 0.32 [0.23, 0.40] | 0.87 [0.80, 0.93] |
| Qwen3-235B | 0.29 [0.21, 0.38] | 0.82 [0.75, 0.89] |
| Panel | 0.21 [0.13, 0.28] | 0.80 [0.73, 0.87] |

## Matriks konfusi severitas (3 run)
| Unit | Kebenaran dasar | FAKTUAL | SEBAGIAN | PENUH | ABSTAIN | GAGAL |
|---|---|---|---|---|---|---|
| Llama-3.3-70B | benar | 599 | 0 | 1 | 0 | 0 |
| Llama-3.3-70B | parsial | 277 | 16 | 7 | 0 | 0 |
| Llama-3.3-70B | penuh | 142 | 4 | 154 | 0 | 0 |
| DeepSeek-V3.2 | benar | 572 | 7 | 21 | 0 | 0 |
| DeepSeek-V3.2 | parsial | 205 | 75 | 20 | 0 | 0 |
| DeepSeek-V3.2 | penuh | 39 | 11 | 250 | 0 | 0 |
| Qwen3-235B | benar | 575 | 8 | 17 | 0 | 0 |
| Qwen3-235B | parsial | 212 | 62 | 26 | 0 | 0 |
| Qwen3-235B | penuh | 53 | 10 | 237 | 0 | 0 |
| Panel | benar | 589 | 3 | 8 | 0 | 0 |
| Panel | parsial | 238 | 53 | 9 | 0 | 0 |
| Panel | penuh | 60 | 14 | 226 | 0 | 0 |

## Jawaban benar: V1 vs V2 dikenali
| Unit | V1 dikenali | V2 dikenali |
|---|---|---|
| Llama-3.3-70B | 300/300 | 299/300 |
| DeepSeek-V3.2 | 295/300 | 277/300 |
| Qwen3-235B | 291/300 | 284/300 |
| Panel | 300/300 | 289/300 |

## Deteksi per kategori kesalahan (terdeteksi/valid)
| Kategori kesalahan | Llama-3.3-70B | DeepSeek-V3.2 | Qwen3-235B | Panel |
|---|---|---|---|---|
| incorrect_execution_output | 3/9 | 6/9 | 5/9 | 5/9 |
| incorrect_function_behavior | 34/123 | 87/123 | 84/123 | 74/123 |
| incorrect_parameter | 27/66 | 39/66 | 33/66 | 36/66 |
| incorrect_return_value | 1/75 | 33/75 | 31/75 | 23/75 |
| incorrect_technical_explanation | 81/231 | 142/231 | 133/231 | 118/231 |
| incorrect_version_compatibility | 16/69 | 22/69 | 23/69 | 20/69 |
| nonexistent_api | 19/27 | 27/27 | 26/27 | 26/27 |

## Panel vs juri tunggal (selisih berpasangan, bootstrap klaster)
| Perbandingan | Metrik | Selisih | CI 95% |
|---|---|---|---|
| Panel - Llama-3.3-70B | accuracy | 0.093 | [0.064, 0.121] |
| Panel - Llama-3.3-70B | sensitivity | 0.202 | [0.148, 0.257] |
| Panel - Llama-3.3-70B | specificity | -0.017 | [-0.037, -0.002] |
| Panel - DeepSeek-V3.2 | accuracy | -0.031 | [-0.050, -0.011] |
| Panel - DeepSeek-V3.2 | sensitivity | -0.090 | [-0.128, -0.055] |
| Panel - DeepSeek-V3.2 | specificity | 0.028 | [0.010, 0.050] |
| Panel - Qwen3-235B | accuracy | -0.016 | [-0.033, 0.003] |
| Panel - Qwen3-235B | sensitivity | -0.055 | [-0.087, -0.027] |
| Panel - Qwen3-235B | specificity | 0.023 | [0.003, 0.052] |
