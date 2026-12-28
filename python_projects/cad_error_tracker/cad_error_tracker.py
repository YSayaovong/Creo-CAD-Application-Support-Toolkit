"""04 | Record CAD support cases, search them, resolve them and count patterns."""
import argparse
import sqlite3
from contextlib import closing
from pathlib import Path
from datetime import datetime, timezone

DEFAULT_DB = Path.home() / ".engineering_tools" / "cad_issues.sqlite"
SEVERITIES = ("LOW", "MEDIUM", "HIGH")


def connect(path=DEFAULT_DB):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute("""CREATE TABLE IF NOT EXISTS issues (
      id INTEGER PRIMARY KEY, model TEXT NOT NULL, category TEXT NOT NULL,
      severity TEXT NOT NULL, description TEXT NOT NULL, status TEXT NOT NULL,
      solution TEXT NOT NULL DEFAULT '', created_at TEXT NOT NULL, resolved_at TEXT
    )""")
    db.commit()
    return db


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def add_issue(db, model, category, severity, description):
    model, category, severity, description = (v.strip() for v in (model, category, severity, description))
    if not all((model, category, description)) or severity not in SEVERITIES:
        raise ValueError("Model, category, description and valid severity are required.")
    with db:
        cursor = db.execute("""INSERT INTO issues(model, category, severity, description, status, created_at)
          VALUES (?, ?, ?, ?, 'OPEN', ?)""", (model, category, severity, description, now()))
    return cursor.lastrowid


def resolve_issue(db, issue_id, solution):
    solution = solution.strip()
    if not solution:
        raise ValueError("Describe the solution before resolving.")
    with db:
        cur = db.execute("""UPDATE issues SET status='RESOLVED', solution=?, resolved_at=?
          WHERE id=? AND status='OPEN'""", (solution, now(), issue_id))
        if cur.rowcount != 1:
            raise ValueError("Open issue not found.")


def list_issues(db, query="", status="ALL"):
    if status not in ("ALL", "OPEN", "RESOLVED"):
        raise ValueError("Unknown status.")
    rows = [dict(row) for row in db.execute("SELECT * FROM issues ORDER BY id DESC")]
    return [r for r in rows if (status == "ALL" or r["status"] == status)
            and any(query.casefold() in str(r[k]).casefold()
                    for k in ("model", "category", "description", "solution"))]


def stats(db):
    return [dict(r) for r in db.execute(
        "SELECT category, status, COUNT(*) AS count FROM issues GROUP BY category, status ORDER BY category, status")]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db", type=Path, default=DEFAULT_DB)
    s = p.add_subparsers(dest="command", required=True)
    a = s.add_parser("add")
    for field in ("model", "category", "description"):
        a.add_argument(field)
    a.add_argument("--severity", choices=SEVERITIES, default="MEDIUM")
    r = s.add_parser("resolve"); r.add_argument("id", type=int); r.add_argument("solution")
    l = s.add_parser("list"); l.add_argument("--query", default=""); l.add_argument("--status", choices=("ALL","OPEN","RESOLVED"), default="ALL")
    s.add_parser("stats")
    args = p.parse_args()
    try:
        with closing(connect(args.db)) as db:
            if args.command == "add":
                print(f"Created issue {add_issue(db, args.model, args.category, args.severity, args.description)}")
            elif args.command == "resolve":
                resolve_issue(db, args.id, args.solution); print("Resolved")
            else:
                for row in (stats(db) if args.command == "stats" else list_issues(db, args.query, args.status)):
                    print(row)
    except (ValueError, OSError, sqlite3.Error) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
