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
