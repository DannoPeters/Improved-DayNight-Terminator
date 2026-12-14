"""Benchmark Module
Times the main calculations so each update can be compared against the last
Methods
----------------------------------------------------------------------------
timeCall                    time a function call (in microseconds per call)
runBenchmarks               run every benchmark and return a dictionary of results
logResults                  append a row of results to benchmarks/RESULTS.md
--------------------------- -------------------------------------------------
Usage
-----
python3 benchmarks/benchmark.py "label for this run"
"""

import os
import io
import sys
import timeit
import datetime
import contextlib

repoDir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, repoDir)

#modules currently print on import, keep the benchmark output clean
with contextlib.redirect_stdout(io.StringIO()):
    import superdarn_calcSun as calcSun
    import superdarn_geographicConverter as geoConv

#Saskatoon, used as the reference location for every run
lat = 52.1332
lon = -106.6700
UTCoffset = -6
date = datetime.datetime(2019,8,6,6,0,0)

#name: (function to time, number of calls)
benchmarks = {  'getJD':            (lambda: calcSun.getJD(date), 20000),
                'calcSunRiseSet':   (lambda: calcSun.calcSunRiseSet(calcSun.getJD(date), lat, lon, UTCoffset, 0, 0), 2000),
                'twilightType':     (lambda: calcSun.twilightType(date, lat, lon, 0, UTCoffset, 0), 500),
                'calcTerminator':   (lambda: calcSun.calcTerminator(date, [-90, 90], [-180, 180]), 5),
                'radialDistance':   (lambda: geoConv.radialDistance(lat, lon, 88, 3233, 'km'), 200)}


def timeCall(function, number):
    """Time a function call, best of 5 repeats (in microseconds per call)
    """
    best = min(timeit.repeat(function, number=number, repeat=5))
    return best/number*1e6 # in microseconds


def runBenchmarks():
    """Run every benchmark and return a dictionary of results
    """
    results = {}
    for name in benchmarks:
        function, number = benchmarks[name]
        results[name] = timeCall(function, number)
        print("{name:<16} {time:>12.2f} us/call".format(name=name, time=results[name]))
    return results


def logResults(results, label):
    """Append a row of results to benchmarks/RESULTS.md
    """
    resultsFile = os.path.join(repoDir, 'benchmarks', 'RESULTS.md')
    if not os.path.exists(resultsFile):
        with open(resultsFile, 'w') as file:
            file.write("# Benchmark Results\n\nTimes in microseconds per call (best of 5), lower is better. ")
            file.write("Run with `python3 benchmarks/benchmark.py \"label\"`\n\n")
            file.write("| Date | Change | " + " | ".join(benchmarks) + " |\n")
            file.write("|---|---|" + "---|"*len(benchmarks) + "\n")
    with open(resultsFile, 'a') as file:
        row = " | ".join("{:.2f}".format(results[name]) for name in benchmarks)
        file.write("| {date} | {label} | {row} |\n".format(date=datetime.date.today(), label=label, row=row))


if __name__ == "__main__":
    label = sys.argv[1] if len(sys.argv) > 1 else "unlabelled run"
    logResults(runBenchmarks(), label)
