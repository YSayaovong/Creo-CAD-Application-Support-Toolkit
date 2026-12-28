# Engineering Configuration Workbench

A standalone Python/Tkinter desktop application that integrates seven engineering learning projects: unit conversion, engineering estimates, part search, CAD issue support, BOM baseline comparison, engineering revision tracking, and read-only CAD-file audits. The earlier projects remain independently runnable in their respective repositories. The workbench includes snapshots of their Python modules (and the existing revision workflow engine) so it runs without other repositories; future updates must be synchronized deliberately.

## Run on Windows

1. Install Python 3.10+ with Tkinter (normally included in the Windows Python installer).
2. Open this folder in VS Code and open a terminal.
3. Run:

```powershell
python -m pip install -r requirements.txt
python engineering_tools/configuration_app.py
python -m unittest discover -s tests -v
```

You can also run any individual script from `engineering_tools` with `--help`. Use the sample paths prefilled by the app; the local SQLite files default to `~/.engineering_tools/`. Reports use new file paths to prevent accidental overwrite. The desktop UI uses standard Tkinter and works offline; large file audits can temporarily occupy the UI while scanning. The synthetic CAD files are plain text, not valid Creo models.

## Learn it, do not just run it

| Order | Module | Practice task |
|---|---|---|
| 1 | unit_converter.py | Add yards; test 1 yard = 36 inches |
| 2 | engineering_calculator.py | Add a formula with input checks |
| 3 | part_lookup.py | Add a supplier search field |
| 4 | cad_error_tracker.py | Add severity filtering |
| 5 | bom_compare.py | Count unchanged records |
| 6 | revision_dashboard.py | Create a filter for exact part IDs |
| 7 | cad_file_audit.py | Count files by extension without modifying files |
| 8 | configuration_app.py | Add a new tab or a summary panel |

The 22 automated checks cover core calculations, dimensions, invalid inputs, CSV/XLSX handling, BOM comparison, status transitions, persistence and file-audit findings. A real desktop window is needed to manually test GUI layout and interactions. This is a teaching prototype, not production engineering software, native CAD parsing, approved sizing, or enterprise configuration control.

All included data and new formulas are generic or fictional. Never commit confidential employer exports or live SQLite databases.
