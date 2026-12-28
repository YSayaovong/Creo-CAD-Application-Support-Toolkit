"""08 | Engineering Configuration Workbench — a local Tkinter learning project."""
import json
import tkinter as tk
from tkinter import ttk, filedialog
from pathlib import Path
from contextlib import closing

import unit_converter as units
import engineering_calculator as calc
import part_lookup as parts
import bom_compare as bom
import cad_error_tracker as issues
import revision_dashboard as changes
import cad_file_audit as cad
from table_io import write_csv

BASE = Path(__file__).resolve().parent
SAMPLES = BASE / "sample_data"


def pretty(value):
    return json.dumps(value, indent=2, ensure_ascii=False, default=str)


class Workbench:
    def __init__(self, root):
        root.title("Engineering Configuration Workbench")
        root.geometry("1080x750")
        root.minsize(820, 600)
        ttk.Style(root).configure("Title.TLabel", font=("Segoe UI", 19, "bold"))
        shell = ttk.Frame(root, padding=16)
        shell.pack(fill="both", expand=True)
        ttk.Label(shell, text="Engineering Configuration Workbench", style="Title.TLabel").pack(anchor="w")
        ttk.Label(shell, text="Offline learning tools · synthetic examples · no ERP/PLM connection").pack(anchor="w", pady=(4, 12))
        self.tabs = ttk.Notebook(shell)
        self.tabs.pack(fill="both", expand=True)
        self.build_units()
        self.build_calculator()
        self.build_parts()
        self.build_issues()
        self.build_bom()
        self.build_revisions()
        self.build_audit()

    def form(self, title, fields):
        tab = ttk.Frame(self.tabs, padding=18)
        self.tabs.add(tab, text=title)
        field_frame = ttk.Frame(tab)
        field_frame.pack(fill="x")
        field_frame.columnconfigure(1, weight=1)
        values = {}
        for i, (key, label, initial, kind) in enumerate(fields):
            ttk.Label(field_frame, text=label).grid(row=i, column=0, sticky="w", padx=(0, 12), pady=4)
            values[key] = tk.StringVar(value=str(initial))
            if isinstance(kind, tuple):
                entry = ttk.Combobox(field_frame, textvariable=values[key], values=kind, state="readonly")
            else:
                entry = ttk.Entry(field_frame, textvariable=values[key])
            entry.grid(row=i, column=1, sticky="ew", pady=4)
            if kind in ("file", "dir", "save"):
                def browse(k=key, mode=kind):
                    path = (filedialog.askdirectory() if mode == "dir" else
                            filedialog.asksaveasfilename(defaultextension=".csv") if mode == "save" else
                            filedialog.askopenfilename())
                    if path:
                        values[k].set(path)
                ttk.Button(field_frame, text="Browse…", command=browse).grid(row=i, column=2, padx=(8, 0))
        buttons = ttk.Frame(tab)
        buttons.pack(fill="x", pady=10)
        output_frame = ttk.Frame(tab)
        output_frame.pack(fill="both", expand=True)
        output = tk.Text(output_frame, wrap="word", font=("Consolas", 11), relief="flat", padx=10, pady=10)
        scroll = ttk.Scrollbar(output_frame, orient="vertical", command=output.yview)
        output.configure(yscrollcommand=scroll.set, state="disabled")
        output.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        def action(label, fn):
            def run():
                try:
                    result = fn({key: var.get() for key, var in values.items()})
                    message = result if isinstance(result, str) else pretty(result)
                except Exception as exc:
                    message = f"Could not complete operation: {exc}"
                output.configure(state="normal")
                output.delete("1.0", "end")
                output.insert("1.0", message)
                output.configure(state="disabled")
            ttk.Button(buttons, text=label, command=run).pack(side="left", padx=(0, 8))
        return action

    def build_units(self):
        choices = tuple(u for group in units.UNITS.values() for u in group)
        action = self.form("Unit converter", [
            ("value", "Value", "12", ""), ("source", "From", "in", choices),
            ("target", "To", "mm", choices)])
        action("Convert", lambda x: f"{units.convert(float(x['value']), x['source'], x['target']):.10g} {x['target']}")

    def build_calculator(self):
        action = self.form("Calculator", [
            ("calculation", "Calculation", "Plate mass", ("Plate mass", "Cylinder mass", "Rectangle area", "Ideal DC current")),
            ("a", "A (length / diameter mm / power W)", "100", ""),
            ("b", "B (width / length mm / voltage V)", "50", ""),
            ("c", "Thickness (plate only, mm)", "5", ""),
            ("material", "Material (mass only)", "steel", tuple(calc.DENSITIES))])
        def calculate(x):
            a, b = float(x["a"]), float(x["b"])
            density = calc.DENSITIES[x["material"]]
            if x["calculation"] == "Plate mass":
                return f"Approximate mass: {calc.plate_mass(a, b, float(x['c']), density):.6g} kg"
            if x["calculation"] == "Cylinder mass":
                return f"Approximate mass: {calc.cylinder_mass(a, b, density):.6g} kg"
            if x["calculation"] == "Rectangle area":
                return f"Area: {calc.rectangle_area(a, b):.6g} mm²"
            return f"Ideal DC current: {calc.dc_current(a, b):.6g} A (not cable sizing)"
        action("Calculate", calculate)

    def build_parts(self):
        action = self.form("Part lookup", [
            ("file", "Part master", SAMPLES / "parts.csv", "file"),
            ("query", "Search text", "steel", ""),
            ("field", "Search field", "all", ("all", *parts.FIELDS)),
            ("output", "Optional new CSV report", "", "save")])
        def search(x):
            matches = parts.search_parts(parts.load_parts(x["file"]), x["query"], x["field"])
            if x["output"]:
                write_csv(x["output"], parts.FIELDS, matches)
            return {"matches": len(matches), "parts": matches}
        action("Search", search)

    def build_issues(self):
        action = self.form("CAD issues", [
            ("db", "SQLite database", issues.DEFAULT_DB, ""),
            ("model", "Model ID", "P-1001", ""), ("category", "Category", "Regeneration", ""),
            ("severity", "Severity", "MEDIUM", issues.SEVERITIES),
            ("description", "Description", "Sample regeneration warning", ""),
            ("id", "Issue ID to resolve", "1", ""),
            ("solution", "Solution", "Repair sample reference", ""),
            ("query", "List search", "", ""),
            ("status", "List status", "ALL", ("ALL", "OPEN", "RESOLVED"))])
        def db_action(x, fn):
            with closing(issues.connect(x["db"])) as db:
                return fn(db)
        action("Add case", lambda x: db_action(x, lambda db: {"created_id": issues.add_issue(db, x["model"], x["category"], x["severity"], x["description"])}))
        def resolve(x):
            def run(db):
                issues.resolve_issue(db, int(x["id"]), x["solution"])
                return "Issue resolved."
            return db_action(x, run)
        action("Resolve", resolve)
        action("List cases", lambda x: db_action(x, lambda db: issues.list_issues(db, x["query"], x["status"])))
        action("Statistics", lambda x: db_action(x, issues.stats))

    def build_bom(self):
        action = self.form("BOM changes", [
            ("before", "Baseline CSV/XLSX", SAMPLES / "bom_before.csv", "file"),
            ("after", "Proposed CSV/XLSX", SAMPLES / "bom_after.csv", "file"),
            ("output", "Optional new CSV report", "", "save")])
        def compare(x):
            findings = bom.compare(bom.load_bom(x["before"]), bom.load_bom(x["after"]))
            if x["output"]:
                write_csv(x["output"], bom.REPORT_FIELDS, findings)
            return {"finding_count": len(findings), "summary": bom.summary(findings), "findings": findings}
        action("Compare", compare)

    def build_revisions(self):
        action = self.form("Revision tracker", [
            ("db", "SQLite database", changes.DEFAULT_DB, ""),
            ("part", "Part ID", "P-1001", ""), ("from", "Current revision", "A", ""),
            ("to", "Proposed revision", "B", ""), ("description", "Reason", "Update mounting plate", ""),
            ("actor", "Demo actor label", "designer", ""),
            ("id", "Change ID", "1", ""), ("next", "Next status", "SUBMITTED", tuple(changes.tracker.ALLOWED)[1:]),
            ("query", "Part / description search", "", ""),
            ("status", "List status", "ALL", ("ALL", *changes.tracker.ALLOWED)),
            ("output", "Optional new CSV report", "", "save")])
        def db_action(x, fn):
            with closing(changes.tracker.connect(x["db"])) as db:
                return fn(db)
        action("Create draft", lambda x: db_action(x, lambda db: {"created_id": changes.tracker.create(db, x["part"], x["from"], x["to"], x["description"], x["actor"])}))
        def transition(x):
            def run(db):
                changes.tracker.transition(db, int(x["id"]), x["next"], x["actor"])
                return "Transition recorded."
            return db_action(x, run)
        def listing(x):
            def run(db):
                rows = changes.list_changes(db, x["query"], x["status"])
                if x["output"]:
                    write_csv(x["output"], changes.FIELDS, rows)
                return rows
            return db_action(x, run)
        action("Transition", transition)
        action("List / export", listing)
        action("History", lambda x: db_action(x, lambda db: changes.history(db, int(x["id"]))))
        action("Summary", lambda x: db_action(x, changes.status_counts))

    def build_audit(self):
        action = self.form("CAD file audit", [
            ("folder", "Folder to audit", SAMPLES / "cad_demo", "dir"),
            ("manifest", "Optional JSON references", SAMPLES / "cad_references.json", "file")])
        action("Audit read-only", lambda x: cad.audit(x["folder"], x["manifest"] or None))


def main():
    root = tk.Tk()
    Workbench(root)
    root.mainloop()


if __name__ == "__main__":
    main()
