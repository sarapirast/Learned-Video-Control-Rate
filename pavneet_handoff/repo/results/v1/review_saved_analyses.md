# Saved-result analyses for the paper revision (no encodes, no training)

Source: Aayush's stored rows via exp_next/final/report.py Scorer(cap=True) (capped curves, Table I convention). CIs: 95 % percentile bootstrap over clips, 2,000 resamples (shift_report.boot). * = CI excludes 0.

## x264

Controller rows on test: 5040 (252 GOPs, 26 clips); hole episodes 15 of 1008 per k.

- hole included (n 1008): means k0 -0.3490 k2 -0.1636 k5 -0.1293 k10 -0.1192 k29 -0.1261
  - S(k2) - S(k5): -0.034 [-0.062, -0.011] *
  - S(k10) - S(k5): +0.010 [-0.023, +0.049]
  - S(k29) - S(k5): +0.003 [-0.033, +0.044]
- hole excluded (n 993): means k0 -0.3101 k2 -0.1432 k5 -0.1073 k10 -0.0973 k29 -0.1083
  - S(k2) - S(k5): -0.036 [-0.062, -0.013] *
  - S(k10) - S(k5): +0.010 [-0.020, +0.044]
  - S(k29) - S(k5): -0.001 [-0.036, +0.036]

Local slope at the budget (dB per +1 % bits), test (GOP, level) n 1008: median 0.045, mean 0.047, IQR 0.036 to 0.055
- R3 gain test +0.067 dB ~ 1.49 % bits at the median slope (0.39 % at the metric's 0.17)
- R3 gain test2 +0.044 dB ~ 0.98 % bits at the median slope (0.26 % at the metric's 0.17)

- R3 seed 3 - controller, test, hole excluded: +0.065 (n 993)
- R3 seed 4 - controller, test, hole excluded: +0.028 (n 993)
- R3 seed 5 - controller, test, hole excluded: +0.108 (n 993)
- test clusters (clips) in the R3 primary: 26

## x265

Controller rows on test: 5040 (252 GOPs, 26 clips); hole episodes 14 of 1008 per k.

- hole included (n 1008): means k0 -0.4341 k2 -0.2788 k5 -0.2050 k10 -0.1933 k29 -0.2407
  - S(k2) - S(k5): -0.074 [-0.111, -0.038] *
  - S(k10) - S(k5): +0.012 [-0.017, +0.041]
  - S(k29) - S(k5): -0.036 [-0.074, -0.001] *
- hole excluded (n 994): means k0 -0.3974 k2 -0.2603 k5 -0.1845 k10 -0.1743 k29 -0.2273
  - S(k2) - S(k5): -0.076 [-0.117, -0.039] *
  - S(k10) - S(k5): +0.010 [-0.016, +0.039]
  - S(k29) - S(k5): -0.043 [-0.084, -0.006] *

Local slope at the budget (dB per +1 % bits), test (GOP, level) n 1008: median 0.044, mean 0.045, IQR 0.035 to 0.052
- R3 gain test +0.163 dB ~ 3.74 % bits at the median slope (0.96 % at the metric's 0.17)
- R3 gain test2 +0.187 dB ~ 4.29 % bits at the median slope (1.10 % at the metric's 0.17)

- R3 seed 3 - controller, test, hole excluded: +0.157 (n 994)
- R3 seed 4 - controller, test, hole excluded: +0.161 (n 994)
- R3 seed 5 - controller, test, hole excluded: +0.170 (n 994)
- test clusters (clips) in the R3 primary: 26

## Level-24 hole episodes by split (GOP x level, per k)

- x264 train: 86 of 2360 (GOP, level) episodes
- x264 val: 12 of 560 (GOP, level) episodes
- x264 test: 15 of 1008 (GOP, level) episodes
- x265 train: 86 of 2360 (GOP, level) episodes
- x265 val: 10 of 560 (GOP, level) episodes
- x265 test: 14 of 1008 (GOP, level) episodes

## Source-group clusters and score decomposition (test)

### x264: R3 - controller, test, hole excluded (n 993, 26 clips, 13 source groups)
- score S: clip clusters +0.067 [+0.026, +0.107] *; group clusters +0.067 [+0.026, +0.121] *
- Delta PSNR_B: clip clusters +0.010 [-0.024, +0.042]; group clusters +0.010 [-0.013, +0.039]
- overspend penalty: clip clusters -0.057 [-0.083, -0.036] *; group clusters -0.057 [-0.095, -0.034] *
- quality at the bits spent: clip clusters +0.064 [+0.046, +0.084] *; group clusters +0.064 [+0.045, +0.083] *
- spend term (Delta PSNR_B - A): clip clusters -0.055 [-0.076, -0.034] *; group clusters -0.055 [-0.067, -0.029] *
- controller S(k2) - S(k5), hole included: clip -0.034 [-0.060, -0.010] *; group -0.034 [-0.061, +0.006]
- controller S(k10) - S(k5), hole included: clip +0.010 [-0.024, +0.049]; group +0.010 [-0.032, +0.059]
- controller S(k29) - S(k5), hole included: clip +0.003 [-0.033, +0.043]; group +0.003 [-0.037, +0.065]

### x265: R3 - controller, test, hole excluded (n 994, 26 clips, 13 source groups)
- score S: clip clusters +0.163 [+0.087, +0.243] *; group clusters +0.163 [+0.106, +0.267] *
- Delta PSNR_B: clip clusters +0.088 [+0.031, +0.157] *; group clusters +0.088 [+0.048, +0.160] *
- overspend penalty: clip clusters -0.075 [-0.102, -0.050] *; group clusters -0.075 [-0.111, -0.047] *
- quality at the bits spent: clip clusters +0.151 [+0.096, +0.215] *; group clusters +0.151 [+0.114, +0.229] *
- spend term (Delta PSNR_B - A): clip clusters -0.063 [-0.085, -0.043] *; group clusters -0.063 [-0.078, -0.044] *
- controller S(k2) - S(k5), hole included: clip -0.074 [-0.114, -0.041] *; group -0.074 [-0.132, -0.045] *
- controller S(k10) - S(k5), hole included: clip +0.012 [-0.017, +0.041]; group +0.012 [-0.012, +0.049]
- controller S(k29) - S(k5), hole included: clip -0.036 [-0.074, -0.001] *; group -0.036 [-0.069, +0.005]

