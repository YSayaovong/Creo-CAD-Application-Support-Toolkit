"""05 | Compare a released BOM baseline to a proposed CSV/XLSX export."""
import argparse
from pathlib import Path
from decimal import Decimal, InvalidOperation
from collections import Counter
from table_io import read_table, write_csv

FIELDS = ("part_number", "revision", "quantity")
REPORT_FIELDS = ("part_number", "change", "field", "before", "after")


def load_bom(path):
    result = {}
    for row in read_table(path, FIELDS):
        part = row["part_number"]
        if not part or not row["revision"]:
            raise ValueError("Part number and revision must not be blank.")
        if part in result:
            raise ValueError(f"Duplicate part {part}; use one row per part.")
        try:
            qty = Decimal(row["quantity"])
            if not qty.is_finite() or qty <= 0 or qty != qty.to_integral_value():
                raise ValueError
            qty = int(qty)
        except (InvalidOperation, ValueError, OverflowError):
            raise ValueError(f"Invalid positive integer quantity for {part}.") from None
        result[part] = {"revision": row["revision"], "quantity": qty,
                        "description": row.get("description", "")}
    return result


def compare(before, after):
    findings = []
    for part in sorted(before.keys() | after.keys()):
        if part not in before:
            findings.append(dict(part_number=part, change="ADDED", field="part",
                                 before="", after="present"))
        elif part not in after:
            findings.append(dict(part_number=part, change="REMOVED", field="part",
                                 before="present", after=""))
        else:
            for field in ("revision", "quantity", "description"):
                old, new = before[part][field], after[part][field]
                if old != new:
                    findings.append(dict(part_number=part, change="MODIFIED", field=field,
                                         before=old, after=new))
    return findings


def summary(findings):
    return dict(Counter(row["change"] for row in findings))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("before", type=Path)
    p.add_argument("after", type=Path)
    p.add_argument("--output", type=Path)
    a = p.parse_args()
    try:
        findings = compare(load_bom(a.before), load_bom(a.after))
        for row in findings:
            print(" | ".join(str(row[f]) for f in REPORT_FIELDS))
        print(f"{len(findings)} findings: {summary(findings)}")
        if a.output:
            write_csv(a.output, REPORT_FIELDS, findings)
    except (OSError, ValueError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
