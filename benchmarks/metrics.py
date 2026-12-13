"""Metrics Module
Measures a version of the code from git history, saves it to benchmarks/history.json
and redraws benchmarks/history.png so every update can be compared to the original
Methods
----------------------------------------------------------------------------
measureRef                  measure the code at a git commit/branch (or the working
                            tree when ref is None)
addVersion                  measure a version and save it to the history
plotHistory                 draw every metric on one plot, indexed to the first
                            version (first version = 100%)
--------------------------- -------------------------------------------------
Usage
-----
python3 benchmarks/metrics.py <git ref> "label"     add or update a version
python3 benchmarks/metrics.py --working "label"     add the uncommitted working tree
python3 benchmarks/metrics.py --plot                only redraw the plot
"""

import os
import sys
import json
import shutil
import tempfile
import subprocess

repoDir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
historyFile = os.path.join(repoDir, 'benchmarks', 'history.json')
plotFile = os.path.join(repoDir, 'benchmarks', 'history.png')
measureScript = os.path.join(repoDir, 'benchmarks', 'measure.py')

#metric name: (label on the plot, colour, marker), lower is better for all of them
plotMetrics = { 'computeTime':          ('Compute time',            '#257de0', 'o'),
                'peakMemory':           ('Peak memory',             '#f47230', 's'),
                'executedOperations':   ('Operations executed',     '#00b894', '^'),
                'lines':                ('Lines of code',           '#f2a600', 'D'),
                'operations':           ('Operations in source',    '#ee7fac', 'v')}


def measureRef(ref):
    """Measure the code at a git commit/branch (or the working tree when ref is None)
    """
    codeDir = tempfile.mkdtemp()
    try:
        if ref is None:
            files = subprocess.check_output(['git', 'ls-files', '*.py'], cwd=repoDir, text=True).split()
            for fileName in files:
                if '/' not in fileName:
                    shutil.copy(os.path.join(repoDir, fileName), codeDir)
        else:
            files = subprocess.check_output(['git', 'ls-tree', '--name-only', ref], cwd=repoDir, text=True).split()
            for fileName in files:
                if fileName.endswith('.py'):
                    source = subprocess.check_output(['git', 'show', ref + ':' + fileName], cwd=repoDir)
                    open(os.path.join(codeDir, fileName), 'wb').write(source)
        output = subprocess.check_output([sys.executable, measureScript, codeDir], text=True)
        return json.loads(output.strip().splitlines()[-1])
    finally:
        shutil.rmtree(codeDir)


def loadHistory():
    if os.path.exists(historyFile):
        return json.load(open(historyFile))
    return []


def addVersion(ref, label):
    """Measure a version and save it to the history (replaces an entry with the same label)
    """
    results = measureRef(ref)
    results['label'] = label
    results['ref'] = ref or 'working tree'
    history = [version for version in loadHistory() if version['label'] != label]
    history.append(results)
    json.dump(history, open(historyFile, 'w'), indent=2)
    passed = sum(results['checks'].values())
    if 'importError' in results:
        print("{label}: crashes on import ({error}), {lines} lines, {passed}/{total} checks".format(label=label,
              error=results['importError'], lines=results['lines'], passed=passed, total=len(results['checks'])))
        return history
    print("{label}: {time:.0f} us, {mem:.0f} KB, {ops} ops executed, {lines} lines, {passed}/{total} checks".format(
        label=label, time=results['computeTime'], mem=results['peakMemory']/1024, ops=results['executedOperations'],
        lines=results['lines'], passed=passed, total=len(results['checks'])))
    return history


def plotHistory():
    """Draw every metric on one plot, indexed to the first version (first version = 100%)
    """
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    history = loadHistory()
    labels = [version['label'] for version in history]
    x = range(len(history))

    fig, ax = plt.subplots(figsize=(max(8, 1.6*len(history)+4), 5.5), dpi=150)
    ax.axhline(100, color='#9c9c9c', linewidth=1, linestyle='--', zorder=1)
    highest = 0
    for metric in plotMetrics:
        name, colour, marker = plotMetrics[metric]
        #versions that crash on import have no runtime metrics, they show as a gap in the line
        values = [100.0*version[metric]/history[0][metric] if metric in version else float('nan') for version in history]
        ax.plot(x, values, color=colour, marker=marker, markersize=7, linewidth=2, label=name, zorder=3,
                markeredgecolor='white', markeredgewidth=1.5)
        highest = max([highest] + [value for value in values if value == value])

    #fixed scale from 0 so timing noise of a few percent does not look like a big change
    ax.set_ylim(0, max(120, highest + 10))

    #correctness checks passed, written above each version
    for i, version in enumerate(history):
        passed = sum(version['checks'].values())
        text = "{p}/{t} checks".format(p=passed, t=len(version['checks']))
        if 'importError' in version:
            text += "\ncrashes on import"
        ax.annotate(text, (i, 1), xycoords=('data', 'axes fraction'),
                    xytext=(0, 6), textcoords='offset points', ha='center', fontsize=8, color='#444444')

    ax.set_xticks(list(x))
    ax.set_xticklabels(labels, fontsize=8)
    ax.set_xlim(-0.4, len(history) - 0.6)
    ax.set_ylabel('% of first version (lower is better)')
    ax.set_title('Code metrics by version', pad=34, loc='left')
    ax.grid(axis='y', color='#e6e6e6', linewidth=0.8)
    for side in ['top', 'right']:
        ax.spines[side].set_visible(False)
    ax.legend(loc='lower left', fontsize=8, frameon=False, ncol=3)
    fig.tight_layout()
    fig.savefig(plotFile)
    print("Saved " + plotFile)


if __name__ == "__main__":
    if sys.argv[1] == '--working':
        addVersion(None, sys.argv[2])
    elif sys.argv[1] != '--plot':
        addVersion(sys.argv[1], sys.argv[2])
    plotHistory()
