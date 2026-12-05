# Inter-judge agreement: 100 questions, per run

*Bukti pendukung untuk instrumen penilaian (juri) pada eksperimen utama (penurunan halusinasi melalui GraphRAG berbobot kepercayaan); bukan kontribusi penelitian tersendiri. Hanya data validasi 100 pertanyaan; hasil 384 pertanyaan tidak dicampur.*

Kesepakatan biner (halusinasi = SEBAGIAN/PENUH) pada himpunan bersama (tanpa ABSTAIN). Fungsi statistik asli (alfa, Fleiss, Cohen) dipakai ulang.

## Berpasangan
| Run | Pasangan | n | Kesepakatan | Kappa Cohen |
|---|---|---|---|---|
| 1 | llama-deepseek | 400 | 83.0% | 0.543 |
| 1 | llama-qwen3-235b | 400 | 84.8% | 0.573 |
| 1 | deepseek-qwen3-235b | 400 | 89.2% | 0.746 |
| 2 | llama-deepseek | 400 | 81.2% | 0.501 |
| 2 | llama-qwen3-235b | 400 | 82.5% | 0.523 |
| 2 | deepseek-qwen3-235b | 400 | 89.2% | 0.751 |
| 3 | llama-deepseek | 400 | 82.2% | 0.528 |
| 3 | llama-qwen3-235b | 400 | 84.2% | 0.560 |
| 3 | deepseek-qwen3-235b | 400 | 89.0% | 0.743 |

## Tiga juri
| Run | Alfa Krippendorff | Kappa Fleiss | Kesepakatan penuh 3 juri |
|---|---|---|---|
| 1 | 0.622 | 0.622 | 78.5% |
| 2 | 0.594 | 0.594 | 76.5% |
| 3 | 0.612 | 0.611 | 77.8% |

## Rentang
| Ukuran | Min | Maks |
|---|---|---|
| Kesepakatan berpasangan | 81.2% | 89.2% |
| Kappa Cohen berpasangan | 0.501 | 0.751 |
| Alfa Krippendorff 3 juri | 0.594 | 0.622 |
| Kappa Fleiss 3 juri | 0.594 | 0.622 |
| Kesepakatan penuh | 76.5% | 78.5% |

Kesepakatan tinggi tidak membuktikan ketepatan: juri dapat sepakat tetapi sama-sama keliru, dan Llama berbeda dari dua lainnya terutama karena menandai jauh lebih sedikit jawaban.
