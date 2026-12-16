# Improved-DayNight-Terminator
An day night terminator with atmospheric corrections (using NRLMSISE-00 2001 model of the atmosphere) and earth shape corrections (spheroidal)

Must install:

python3:

numpy: pip install numpy

dateutil: pip install python-dateutil

Note if Pyhton 3 is NOT the default onyour system, you may need to run pyhton3 -m pip install ... otherwise dependencies will only be installed for your default python. Alternatively, if you are ready to amke the switch to pyhton 3, you can change your system default


## Revisiting my code from college

I wrote this project while I was in college, and I'm going back through it now to fix bugs, clean things up and make it faster. To see whether the changes actually help, I time the main calculations before and after each update.

To run the benchmarks yourself:

python3 benchmarks/benchmark.py "description of the change"

This adds a row to [benchmarks/RESULTS.md](benchmarks/RESULTS.md), so the table shows how much faster each update made things compared to the original code.

To track the overall improvement over time, `benchmarks/metrics.py` measures each version of the code: compute time, peak memory, operations executed, lines of code, operations in the source and how many correctness checks pass. Each value is plotted as a percentage of the original 2019 upload (needs Python 3.12+ and matplotlib):

python3 benchmarks/metrics.py <git ref or --working> "label"

The history also includes the older updates from the NRLMSISE-00 branch that never made it into main. None of those changed the timed calculations, so their differences in compute time are just run-to-run noise (around 10-15%). The last two crash on import because test() calls msise00, which was removed, so only their source can be measured.

![Code metrics by version](benchmarks/history.png)

### Notable gains

- Baseline: the original upload passes 1 of 9 correctness checks. getJD is wrong for January and February, calcSunRtAscension crashes, getDate fails past midnight, distConv turns meters into 0, the atmosphere module doesn't compile, and the modules print output when imported.
- getJD fix (PR #8): January and February dates now give the right Julian date, so 4 of 9 correctness checks pass (up from 1). getJD is also about 3x faster (6.8 to 2.1 microseconds per call) since it no longer imports dateutil on every call.
- calcSun fixes (PR #9 by Beehtrix, PR #10): calcSunRtAscension no longer crashes, sunrise/sunset times that fall on the previous or next day get the right date, polar day/night returns no time instead of midnight, and twilightType no longer reports polar night as daytime or misses the previous evening's twilight after midnight. 6 of 9 correctness checks pass. twilightType is about 15x faster (668 to 44 microseconds per call) since it reads the sun's elevation at that moment instead of computing all eight rise/set events.
- standardAtmosphere fix (PR #11): the atmosphere module compiles again, and temperature() interpolates between table altitudes instead of failing for any altitude not in the table. 7 of 9 correctness checks pass.
- geoConverter fixes (PR #17): distances given in meters are no longer turned into 0, unknown units raise an error instead of passing through unconverted, and the module no longer prints when imported. All 9 correctness checks now pass. radialDistance is about 3.4x faster (548 to 162 microseconds per call) since the ellipsoid radius uses math instead of numpy on single values.
- radialDistance course fix (PR #18): long paths now follow the great circle instead of drifting off it (the Saskatoon 3233 km example moves from 53.0N 58.7W to the correct 44.5N 63.7W), paths over a pole come out on the far side, and longitudes are wrapped into -180 to 180. Added a pole/antimeridian check, 10 of 10 pass. It costs about 50 microseconds per call (162 to 214) for the extra course calculation.
- Negative altitude and timezone fixes (PR #19): locations below sea level get sunrise/sunset times instead of none at all, and getJD converts timezone-aware datetimes to UTC instead of treating their local time as UTC (which put the sun up to 12 hours off). Two new checks, 12 of 12 pass. Speed is unchanged.
- minutesPastMidnight cleanup (PR #20): the old copy of the sun calculations, which had drifted and gave twilight times about 6 minutes off, now just uses superdarn_calcSun. That removes about 350 duplicate lines (937 to 647 measured lines of code).

## License

GPL-3.0, the same as SuperDARN's RST and Borealis (see LICENSE). superdarn_calcSun is a translation of DaViTpy's calcSun, which is GPL-3.0.
