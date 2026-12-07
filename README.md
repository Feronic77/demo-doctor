# Demo Doctor

[Open the public browser demo](https://feronic77.github.io/demo-doctor/). The demo runs the original Python functions in a browser worker, with synthetic fixtures.

## Local browser interface

Open PowerShell in this repository and run:

```powershell
python .\workbench\server.py
```

When PowerShell prints **Demo Doctor is ready**, open <http://127.0.0.1:8013>. The browser interface runs the same Python functions as the command-line tool. Python 3.11 or later is required.

## Command-line demo

```powershell
python .\doctor.py .\example\broken.json
python .\doctor.py .\example\demo.json
```

The broken manifest reports a missing CSV. The valid manifest passes. The checker reads the Python version and declared paths without running the inspected project.
