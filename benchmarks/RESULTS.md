# Benchmark Results

Times in microseconds per call (best of 5), lower is better. Run with `python3 benchmarks/benchmark.py "label"`

| Date | Change | getJD | calcSunRiseSet | twilightType | calcTerminator | radialDistance |
|---|---|---|---|---|---|---|
| 2026-12-13 | Baseline (master f0a6725) | 6.77 | 265.92 | 1183.22 | 139321.52 | 521.60 |
| 2026-12-13 | PR #8 getJD January/February fix | 2.07 | 288.68 | 667.78 | 174266.44 | 863.87 |
| 2026-12-17 | calcSun rollover/polar fixes, quiet import | 1.22 | 190.86 | 230.85 | 158074.64 | 1275.53 |
