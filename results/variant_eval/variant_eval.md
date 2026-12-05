# Variants join and c_noexp: hallucination

Paired bootstrap, 10 000 resamples, seed 42; difference = variant minus reference.

| Metric | Cell | value | minus B | minus B-Acc | minus C-Acc |
|---|---|---|---|---|---|
| halluc_excl_abstain | B | 24.8 % | - | +5.4 (+0.4..+10.4) | +5.9 (+0.8..+11.3) |
| halluc_excl_abstain | B-Acc | 19.4 % | -5.4 (-10.4..-0.4) | - | +0.6 (-4.2..+5.5) |
| halluc_excl_abstain | C-Acc | 18.8 % | -5.9 (-11.3..-0.8) | -0.6 (-5.5..+4.2) | - |
| halluc_excl_abstain | join (no graph) | 21.7 % | -3.1 (-8.2..+2.1) | +2.3 (-1.1..+5.8) | +2.9 (-2.0..+7.8) |
| halluc_excl_abstain | 2 hops, no expansion | 18.0 % | -6.8 (-12.1..-1.6) | -1.4 (-6.1..+3.2) | -0.8 (-3.5..+1.7) |
| halluc_abstain_failed | B | 39.8 % | - | +7.0 (+2.1..+12.0) | +7.3 (+2.1..+12.5) |
| halluc_abstain_failed | B-Acc | 32.8 % | -7.0 (-12.0..-2.1) | - | +0.3 (-4.7..+5.2) |
| halluc_abstain_failed | C-Acc | 32.6 % | -7.3 (-12.5..-2.1) | -0.3 (-5.2..+4.7) | - |
| halluc_abstain_failed | join (no graph) | 35.2 % | -4.7 (-9.6..+0.3) | +2.3 (-1.0..+5.7) | +2.6 (-2.1..+7.3) |
| halluc_abstain_failed | 2 hops, no expansion | 32.3 % | -7.6 (-13.0..-2.3) | -0.5 (-5.2..+4.2) | -0.3 (-3.1..+2.3) |
| abstain_rate | B | 20.1 % | - | +3.4 (+0.0..+6.8) | +3.1 (-0.5..+6.8) |
| abstain_rate | B-Acc | 16.7 % | -3.4 (-6.8..+0.0) | - | -0.3 (-3.4..+3.1) |
| abstain_rate | C-Acc | 16.9 % | -3.1 (-6.8..+0.5) | +0.3 (-3.1..+3.4) | - |
| abstain_rate | join (no graph) | 17.2 % | -2.9 (-6.2..+0.5) | +0.5 (-1.6..+2.6) | +0.3 (-2.6..+3.1) |
| abstain_rate | 2 hops, no expansion | 17.4 % | -2.6 (-6.5..+1.0) | +0.8 (-2.1..+3.6) | +0.5 (-1.3..+2.3) |
| faithfulness | B | 61.3 % | - | +1.8 (-1.0..+4.5) | +3.5 (+0.5..+6.5) |
| faithfulness | B-Acc | 59.5 % | -1.8 (-4.5..+1.0) | - | +1.7 (-0.9..+4.2) |
| faithfulness | C-Acc | 57.8 % | -3.5 (-6.5..-0.5) | -1.7 (-4.2..+0.9) | - |
| faithfulness | join (no graph) | 58.5 % | -2.8 (-5.6..+0.0) | -1.0 (-2.7..+0.7) | +0.7 (-1.8..+3.1) |
| faithfulness | 2 hops, no expansion | 59.0 % | -2.3 (-5.3..+0.5) | -0.5 (-2.9..+1.9) | +1.2 (-0.2..+2.6) |
| citation_support | B | 90.2 % | - | -1.5 (-3.9..+0.9) | -0.7 (-3.0..+1.6) |
| citation_support | B-Acc | 91.7 % | +1.5 (-0.9..+3.9) | - | +0.8 (-1.5..+3.1) |
| citation_support | C-Acc | 90.9 % | +0.7 (-1.6..+3.0) | -0.8 (-3.1..+1.5) | - |
| citation_support | join (no graph) | 91.5 % | +1.3 (-1.0..+3.6) | -0.2 (-1.7..+1.4) | +0.6 (-1.4..+2.7) |
| citation_support | 2 hops, no expansion | 90.7 % | +0.5 (-1.8..+2.8) | -0.9 (-3.1..+1.3) | -0.1 (-1.1..+0.8) |

New generations: join 85, c_noexp 51 questions (unique contexts 124); all other questions reuse the answer and panel label of the identical context in B, B-Acc, C-Acc or C-Acc+Vote.