# Benchmark Results

Times in microseconds per call (best of 5), lower is better. Run with `python3 benchmarks/benchmark.py "label"`

| Date | Change | getJD | calcSunRiseSet | twilightType | calcTerminator | radialDistance |
|---|---|---|---|---|---|---|
| 2026-12-13 | Baseline (master f0a6725) | 6.77 | 265.92 | 1183.22 | 139321.52 | 521.60 |
| 2026-12-13 | PR #8 getJD January/February fix | 2.07 | 288.68 | 667.78 | 174266.44 | 863.87 |
| 2026-12-17 | calcSun rollover/polar fixes, quiet import | 1.16 | 146.63 | 44.02 | 111445.35 | 521.51 |
| 2026-12-19 | standardAtmosphere syntax fix, interpolated temperature | 1.17 | 156.85 | 41.33 | 107862.11 | 548.06 |
| 2026-12-19 | geoConverter fixes, quiet import | 1.03 | 135.60 | 34.32 | 94687.15 | 161.50 |
| 2026-12-19 | radialDistance great-circle course, longitude wrap | 1.04 | 205.14 | 34.95 | 94183.03 | 213.91 |
| 2026-12-20 | negative altitude clamp, getJD timezone | 2.40 | 160.53 | 37.61 | 96275.87 | 235.09 |
| 2026-12-20 | minutesPastMidnight replaced by calcSun shim | 1.78 | 155.09 | 36.33 | 94282.98 | 218.36 |
