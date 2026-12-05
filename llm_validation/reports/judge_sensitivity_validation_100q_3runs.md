# Judge sensitivity on the validation set (100 questions, 3 runs)

*Bukti pendukung untuk instrumen penilaian (juri) pada eksperimen utama (penurunan halusinasi melalui GraphRAG berbobot kepercayaan); bukan kontribusi penelitian tersendiri. Hanya data validasi 100 pertanyaan; hasil 384 pertanyaan tidak dicampur.*

HR_j = proporsi jawaban yang ditandai halusinasi oleh juri j (dari 400 varian); GT = 50% (200 dari 400). Delta = HR - GT. CI 95% selisih rata-rata 3 run vs GT: bootstrap klaster tingkat pertanyaan.

| Juri | Run 1 HR | Run 2 HR | Run 3 HR | Rata-rata | SD | GT | Selisih (pp) [CI 95%] |
|---|---|---|---|---|---|---|---|
| Llama-3.3-70B | 15.5% | 15.0% | 15.0% | 15.2% | 0.29 pp | 50% | -34.8 [-37.6, -32.2] |
| DeepSeek-V3.2 | 31.5% | 32.2% | 32.2% | 32.0% | 0.43 pp | 50% | -18.0 [-21.2, -15.0] |
| Qwen3-235B | 29.2% | 31.0% | 29.8% | 30.0% | 0.90 pp | 50% | -20.0 [-23.1, -16.8] |
| Panel | 25.8% | 26.8% | 25.8% | 26.1% | 0.58 pp | 50% | -23.9 [-26.7, -21.3] |

| Juri | Min | Maks | Delta per run (pp) |
|---|---|---|---|
| Llama-3.3-70B | 15.0% | 15.5% | -34.5, -35.0, -35.0 |
| DeepSeek-V3.2 | 31.5% | 32.2% | -18.5, -17.8, -17.8 |
| Qwen3-235B | 29.2% | 31.0% | -20.8, -19.0, -20.2 |
| Panel | 25.8% | 26.8% | -24.2, -23.2, -24.2 |

## Leave-one-judge-out (eksploratif, tanpa panggilan API, tidak mengubah panel resmi)
| Juri dikeluarkan | Run | Aturan | n evaluabel | n dikecualikan | Tingkat halusinasi | GT bersyarat |
|---|---|---|---|---|---|---|
| Llama-3.3-70B | 1 | ketat (keduanya) | 400 | 0 | 25.0% | 50.0% |
| Llama-3.3-70B | 1 | longgar (salah satu) | 400 | 0 | 35.8% | 50.0% |
| Llama-3.3-70B | 2 | ketat (keduanya) | 400 | 0 | 26.2% | 50.0% |
| Llama-3.3-70B | 2 | longgar (salah satu) | 400 | 0 | 37.0% | 50.0% |
| Llama-3.3-70B | 3 | ketat (keduanya) | 400 | 0 | 25.5% | 50.0% |
| Llama-3.3-70B | 3 | longgar (salah satu) | 400 | 0 | 36.5% | 50.0% |
| DeepSeek-V3.2 | 1 | ketat (keduanya) | 400 | 0 | 14.8% | 50.0% |
| DeepSeek-V3.2 | 1 | longgar (salah satu) | 400 | 0 | 30.0% | 50.0% |
| DeepSeek-V3.2 | 2 | ketat (keduanya) | 400 | 0 | 14.2% | 50.0% |
| DeepSeek-V3.2 | 2 | longgar (salah satu) | 400 | 0 | 31.8% | 50.0% |
| DeepSeek-V3.2 | 3 | ketat (keduanya) | 400 | 0 | 14.5% | 50.0% |
| DeepSeek-V3.2 | 3 | longgar (salah satu) | 400 | 0 | 30.2% | 50.0% |
| Qwen3-235B | 1 | ketat (keduanya) | 400 | 0 | 15.0% | 50.0% |
| Qwen3-235B | 1 | longgar (salah satu) | 400 | 0 | 32.0% | 50.0% |
| Qwen3-235B | 2 | ketat (keduanya) | 400 | 0 | 14.2% | 50.0% |
| Qwen3-235B | 2 | longgar (salah satu) | 400 | 0 | 33.0% | 50.0% |
| Qwen3-235B | 3 | ketat (keduanya) | 400 | 0 | 14.8% | 50.0% |
| Qwen3-235B | 3 | longgar (salah satu) | 400 | 0 | 32.5% | 50.0% |

ABSTAIN tidak muncul sehingga denominator evaluabel = 400 pada semua kasus dan GT bersyarat = 50%. Aturan ketat = halusinasi jika kedua juri tersisa menandai; longgar = jika salah satu menandai. Analisis ini eksploratif dan tidak dipakai mengubah panel resmi.
