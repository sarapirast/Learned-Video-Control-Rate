# R3 with scene flags from visible frames only (fourth review S05)

Same models (k=5, 180k, seeds 3-5), settings and real encodes as the stored test / test2 passes; only the scene flags that truncation to frames 0..t+k changes are replaced. Parity (3 test GOPs, full-GOP flags through the patched path) equalled the stored rows 36/36 on both encoders.

## x264

test (hole excluded, n 993, 26 clips); identical QP plans 2697 of 3024 episodes
- R3 causal - R3 stored: +0.003 [+0.001, +0.005] *
- R3 stored - controller (paper primary): +0.067 [+0.024, +0.108] *
- R3 causal - controller: +0.070 [+0.024, +0.110] *
  - seed 3 causal - controller: +0.070
  - seed 4 causal - controller: +0.030
  - seed 5 causal - controller: +0.109
- test2 R3 causal - R3 stored (rows' own scores, all episodes, n 3440, 88 clips): +0.001 [-0.000, +0.002]

## x265

test (hole excluded, n 994, 26 clips); identical QP plans 2664 of 3024 episodes
- R3 causal - R3 stored: +0.003 [-0.001, +0.008]
- R3 stored - controller (paper primary): +0.163 [+0.090, +0.247] *
- R3 causal - controller: +0.166 [+0.091, +0.246] *
  - seed 3 causal - controller: +0.154
  - seed 4 causal - controller: +0.167
  - seed 5 causal - controller: +0.176
- test2 R3 causal - R3 stored (rows' own scores, all episodes, n 3440, 88 clips): +0.002 [+0.001, +0.004] *

