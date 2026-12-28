# CAD File Audit Utility

Requires Python 3.10+. Run these commands from this folder.

Read-only recursive CAD-file inventory for .prt/.asm/.drw (optional numeric versions), demo filename rule, SHA-256 exact-content duplicates, and missing files using an explicit relative-path JSON manifest. It does not interpret native Creo geometry or discover embedded CAD dependencies. Demo files are text placeholders, not real CAD models.

```powershell
python cad_file_audit.py sample_data/cad_demo --manifest sample_data/cad_references.json --output audit.json
```
Expected: four scanned files, one name finding, one duplicate group and one missing reference. Output must be a new JSON file. **Practice:** add a count by extension; never delete or rename files automatically.

## Learning workflow

1. Run the example.
2. Read the functions in the source file and follow the variables.
3. Change one input, then predict the result before running it.
4. Add the suggested exercise and a test.

All sample data is fictional. These are offline practice tools, not approved design, CAD, ERP, or PLM systems.

## Run automated checks

`python -m unittest test_cad_file_audit.py -v`
