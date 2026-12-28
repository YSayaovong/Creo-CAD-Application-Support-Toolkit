# CAD Error and Resolution Tracker

Requires Python 3.10+. Run these commands from this folder.

Log, search, resolve and summarize support issues in a local SQLite database. Existing Creo diagnostics are not replaced. The database defaults to a private local folder under your home directory, and created/resolved timestamps are UTC.

```powershell
python cad_error_tracker.py --db demo.sqlite add P-1001 Regeneration "Sample warning" --severity HIGH
python cad_error_tracker.py --db demo.sqlite list --status OPEN
python cad_error_tracker.py --db demo.sqlite resolve 1 "Repaired sample reference"
python cad_error_tracker.py --db demo.sqlite stats
```
Start with a new demo database; use the returned ID instead of 1 if necessary. **Practice:** add a search filter for severity and a unit test.

## Learning workflow

1. Run the example.
2. Read the functions in the source file and follow the variables.
3. Change one input, then predict the result before running it.
4. Add the suggested exercise and a test.

All sample data is fictional. These are offline practice tools, not approved design, CAD, ERP, or PLM systems.

## Run automated checks

`python -m unittest test_cad_error_tracker.py -v`
