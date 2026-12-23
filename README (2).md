# permtest

How many "profitable" settings a parameter grid finds by chance.

The test is blunt on purpose. Score a grid of moving-average rules on real
daily bars. Then shuffle the daily returns, which keeps their distribution and
destroys their order, and score the same grid 500 times. If the best real
setting is an edge, it should beat what the grid finds on noise.

## Run

```bash
python3 fetch_daily.py "NQ=F" 2y data/nq_daily.csv
python3 test_permtest.py      # 8 tests
python3 measure_permtest.py   # prints the table, writes results.json
```

## Results

503 days of NQ daily bars, 2024-12-23 to 2026-12-22. Grid: ten moving-average
windows (5 to 150) crossed with long-only and long/short, 20 settings. Signal
at day i, return taken on day i+1. 500 shuffles, fixed seed.

- Best setting in-sample: SMA 40, long only, +6.77 bp per day (18.6%
  annualised).
- Permutation p-value 0.72. The best setting from a shuffled series was higher
  than the real best in 72% of the 500 shuffles.
- Median best setting on shuffled data: 9.57 bp per day; 95th percentile 18.17
  bp. Noise produced a better "best" than the real series did.
- Profitable settings: 18 of 20 in-sample, against a median of 16 of 20 on
  shuffled data.

| setting | bp per day |
|---|---|
| SMA 40 long | +6.77 |
| SMA 40 long/short | +6.70 |
| SMA 15 long | +6.18 |
| SMA 15 long/short | +5.69 |
| SMA 100 long | +5.59 |
| SMA 75 long/short | -3.43 |
| SMA 5 long/short | -4.50 |

## What it says

- A grid that is 90% profitable in-sample is not evidence of anything. The same
  grid is 80% profitable on data whose order has been destroyed.
- The best setting did not survive. If anything it lost to noise, which is what
  selection without a null distribution looks like.
- The reason the shuffled numbers stay positive matters: shuffling keeps the
  average daily return, so a rule that is long most of the time still captures
  the drift. This test cannot separate drift capture from skill. It can only
  show that the choice of setting adds nothing.

## Caveats

- One instrument, two years, one rule family. A different family could behave
  differently, and this says nothing about it.
- Shuffling destroys all time structure, including volatility clustering. A
  block bootstrap would be a fairer null and is the obvious next version.
- No costs. Adding commission and slippage would lower every number, real and
  shuffled alike, and the real ones are the ones that have to pay.
- Fixed seed so the run repeats; different seeds move the p-value by a few
  hundredths, not the conclusion.
