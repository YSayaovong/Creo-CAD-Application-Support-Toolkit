"""03 | Search a synthetic engineering part master in CSV or Excel."""
import argparse
from pathlib import Path
from table_io import read_table, write_csv

FIELDS = ("part_number", "description", "material", "revision")


def load_parts(path):
    records = read_table(path, FIELDS)
    seen = set()
    for row in records:
        if any(not row[field] for field in FIELDS):
            raise ValueError("Part master contains blank required fields.")
        key = row["part_number"].casefold()
        if key in seen:
            raise ValueError(f"Duplicate part number: {row['part_number']}")
        seen.add(key)
    return [{field: row[field] for field in FIELDS} for row in records]


def search_parts(records, query="", field="all"):
    if field not in (*FIELDS, "all"):
        raise ValueError("Unknown search field.")
    query = query.strip().casefold()
    return [row for row in records if any(query in row[f].casefold()
            for f in (FIELDS if field == "all" else (field,)))]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("query", nargs="?", default="")
    p.add_argument("--input", type=Path, default=Path(__file__).parent / "sample_data/parts.csv")
    p.add_argument("--field", choices=(*FIELDS, "all"), default="all")
    p.add_argument("--output", type=Path)
    args = p.parse_args()
    try:
        matches = search_parts(load_parts(args.input), args.query, args.field)
        for row in matches:
            print(" | ".join(row[f] for f in FIELDS))
        print(f"{len(matches)} match(es)")
        if args.output:
            write_csv(args.output, FIELDS, matches)
    except (OSError, ValueError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
