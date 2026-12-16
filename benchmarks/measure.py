"""Measure Module
Measures one version of the code, run by metrics.py in its own process so each
version gets a clean import
Methods
----------------------------------------------------------------------------
staticMetrics               lines of code, operations, functions and broken files
                            (read from the source without running it)
countOpcodes                count python bytecode operations executed by a function
runChecks                   run the correctness checks (True if passed)
measure                     run everything and return a dictionary of results
--------------------------- -------------------------------------------------
Usage
-----
python3 benchmarks/measure.py <directory containing the code>
"""

import io
import math
import os
import sys
import ast
import json
import timeit
import datetime
import contextlib
import tracemalloc

#operation nodes counted as "operations" in the source
operationNodes = (ast.BinOp, ast.UnaryOp, ast.AugAssign, ast.Compare, ast.BoolOp, ast.Call)

#Saskatoon, used as the reference location for every run
lat = 52.1332
lon = -106.6700
UTCoffset = -6
date = datetime.datetime(2019,8,6,6,0,0)


def staticMetrics(codeDir):
    """Lines of code, operations, functions and broken files (read from the source without running it)
    """
    results = {'lines': 0, 'operations': 0, 'functions': 0, 'brokenFiles': 0}
    for fileName in sorted(os.listdir(codeDir)):
        if not fileName.endswith('.py'):
            continue
        source = open(os.path.join(codeDir, fileName)).read()
        for line in source.splitlines():
            if line.strip() and not line.strip().startswith('#'):
                results['lines'] += 1
        try:
            tree = ast.parse(source)
        except SyntaxError:
            results['brokenFiles'] += 1
            continue
        for node in ast.walk(tree):
            if isinstance(node, operationNodes):
                results['operations'] += 1
            elif isinstance(node, ast.FunctionDef):
                results['functions'] += 1
    return results


def countOpcodes(function):
    """Count python bytecode operations executed by a function (numpy internals are not counted)
    Uses sys.monitoring (python 3.12+), sys.settrace opcode events do not fire reliably
    """
    count = [0]
    monitor = sys.monitoring
    toolID = monitor.PROFILER_ID
    def onInstruction(code, offset):
        count[0] += 1
    monitor.use_tool_id(toolID, 'measure')
    monitor.register_callback(toolID, monitor.events.INSTRUCTION, onInstruction)
    monitor.set_events(toolID, monitor.events.INSTRUCTION)
    try:
        function()
    finally:
        monitor.set_events(toolID, 0)
        monitor.free_tool_id(toolID)
    return count[0]


def expectedJD(date):
    """Julian date from the python calendar, used to check getJD
    """
    return date.toordinal() + 1721424.5 + (date.hour*3600 + date.minute*60 + date.second)/86400.0


def runChecks(calcSun, geoConv, codeDir, importOutput):
    """Run the correctness checks (True if passed)
    """
    checks = {  'getJD August':         lambda: abs(calcSun.getJD(datetime.datetime(2019,8,6,6)) - expectedJD(datetime.datetime(2019,8,6,6))) < 1e-6,
                'getJD J2000':          lambda: abs(calcSun.getJD(datetime.datetime(2000,1,1,12)) - 2451545.0) < 1e-6,
                'getJD January':        lambda: abs(calcSun.getJD(datetime.datetime(2019,1,15)) - expectedJD(datetime.datetime(2019,1,15))) < 1e-6,
                'getJD February':       lambda: abs(calcSun.getJD(datetime.datetime(2019,2,15)) - expectedJD(datetime.datetime(2019,2,15))) < 1e-6,
                'calcSunRtAscension':   lambda: calcSun.calcSunRtAscension(0.19) is not None,
                'getDate past midnight':lambda: calcSun.getDate(1500, date).day == date.day + 1,
                'distConv meters':      lambda: abs(geoConv.distConv(1000, 'm') - 1000) < 1e-9,
                'radialDistance pole':  lambda: all(abs(a - b) < 0.01 for a, b in zip(geoConv.radialDistance(89, 0, 0, 500, 'km'), (86.5, -180.0))) and abs(geoConv.radialDistance(0, 179, 90, 500, 'km')[1] + 176.5) < 0.01,
                'negative altitude':    lambda: not math.isnan(calcSun.calcSunRiseSet(calcSun.getJD(date), 52.13, -106.67, -6, 0, -10)[0]),
                'getJD timezone':       lambda: abs(calcSun.getJD(datetime.datetime(2019,8,14,6, tzinfo=datetime.timezone(datetime.timedelta(hours=-6)))) - calcSun.getJD(datetime.datetime(2019,8,14,12))) < 1e-9,
                'atmosphere imports':   lambda: compile(open(os.path.join(codeDir, 'superdarn_standardAtmosphere.py')).read(), 'atm', 'exec') is not None,
                'quiet import':         lambda: importOutput == ''}
    results = {}
    for name in checks:
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                results[name] = bool(checks[name]())
        except Exception:
            results[name] = False
    return results


def measure(codeDir):
    """Run everything and return a dictionary of results
    """
    sys.path.insert(0, codeDir)
    os.chdir(codeDir)
    importOutput = io.StringIO()
    try:
        with contextlib.redirect_stdout(importOutput):
            import superdarn_calcSun as calcSun
            import superdarn_geographicConverter as geoConv
    except Exception as error:
        #the code crashes on import, so it can't be timed, only the source can be measured
        results = staticMetrics(codeDir)
        results['importError'] = type(error).__name__ + ': ' + str(error)
        results['checks'] = runChecks(None, None, codeDir, importOutput.getvalue())
        return results

    #name: (function to time, number of calls)
    benchmarks = {  'getJD':            (lambda: calcSun.getJD(date), 5000),
                    'calcSunRiseSet':   (lambda: calcSun.calcSunRiseSet(calcSun.getJD(date), lat, lon, UTCoffset, 0, 0), 500),
                    'twilightType':     (lambda: calcSun.twilightType(date, lat, lon, 0, UTCoffset, 0), 100),
                    'calcTerminator':   (lambda: calcSun.calcTerminator(date, [-90, 90], [-180, 180]), 3),
                    'radialDistance':   (lambda: geoConv.radialDistance(lat, lon, 88, 3233, 'km'), 100)}

    def suite():
        with contextlib.redirect_stdout(io.StringIO()):
            for name in benchmarks:
                benchmarks[name][0]()

    results = staticMetrics(codeDir)
    results['times'] = {}
    for name in benchmarks:
        function, number = benchmarks[name]
        with contextlib.redirect_stdout(io.StringIO()):
            best = min(timeit.repeat(function, number=number, repeat=5))
        results['times'][name] = best/number*1e6 # in microseconds
    results['computeTime'] = sum(results['times'].values())

    tracemalloc.start()
    suite()
    results['peakMemory'] = tracemalloc.get_traced_memory()[1] # in bytes
    tracemalloc.stop()

    results['executedOperations'] = countOpcodes(suite)
    results['checks'] = runChecks(calcSun, geoConv, codeDir, importOutput.getvalue())
    return results


if __name__ == "__main__":
    print(json.dumps(measure(os.path.abspath(sys.argv[1]))))
