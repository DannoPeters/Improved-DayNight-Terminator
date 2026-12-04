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
