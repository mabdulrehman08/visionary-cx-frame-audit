# Visionary-S CX frame audit

Offline preflight for captures from [SICK's streaming and storage samples](https://github.com/SICKAG/sick_visionary_samples/tree/main/image_streaming_and_storing).
Pass the exported INI with its same-stem 16-bit z and state PNGs alongside it.
The tool checks map geometry and reports the fraction of pixels with clear state
bits and nonzero depth. Zero depth is a separate audit heuristic. The report
helps flag sparse captures before spending time on point-cloud inspection.

```powershell
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt
.venv/Scripts/python -m unittest -v
.venv/Scripts/python audit.py capture_42.ini --min-usable 0.95
```

On macOS or Linux use .venv/bin/python. Exit status 0 meets the threshold, 1
falls below it, and 2 signals invalid input. The tests generate synthetic
exports. Live camera operation and the Visionary-T Mini confidence format are
outside this demo's scope.
