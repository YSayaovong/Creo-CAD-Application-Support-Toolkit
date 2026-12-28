"""07 | Read-only file audit: naming, exact duplicate contents and manifest references."""
import argparse
import hashlib
import json
import re
from pathlib import Path, PurePosixPath

CAD_SUFFIX = re.compile(r"\.(prt|asm|drw)(\.\d+)?$", re.I)
NAME_RULE = re.compile(r"[A-Z][A-Z0-9]*-\d{4,}\.(prt|asm|drw)(\.\d+)?$")


def file_hash(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def valid_relative(value):
    if not isinstance(value, str) or "\\" in value:
        raise ValueError("Use relative POSIX-style manifest paths.")
    path = PurePosixPath(value)
    if path.is_absolute() or ".." in path.parts or str(path) == ".":
        raise ValueError("Manifest paths must remain inside the audited directory.")
    return str(path)


def audit(folder, manifest=None):
    root = Path(folder).resolve()
    if not root.is_dir():
        raise ValueError("Select an existing directory.")
    report = {"scanned": 0, "findings": []}
    groups = {}
    files = set()
    for file in sorted(root.rglob("*")):
        # Do not traverse linked directories or read symlink targets.
        if file.is_symlink() or not file.is_file() or not CAD_SUFFIX.search(file.name):
            continue
        rel = file.relative_to(root).as_posix()
        files.add(rel)
        report["scanned"] += 1
        if not NAME_RULE.fullmatch(file.name):
            report["findings"].append({"code": "NAME_RULE", "file": rel})
        try:
            groups.setdefault(file_hash(file), []).append(rel)
        except OSError as exc:
            report["findings"].append({"code": "UNREADABLE", "file": rel, "detail": str(exc)})
    for group in groups.values():
        if len(group) > 1:
            report["findings"].append({"code": "EXACT_CONTENT_DUPLICATE", "files": group})
    if manifest:
        references = json.loads(Path(manifest).read_text(encoding="utf-8"))
        if not isinstance(references, dict):
            raise ValueError("Manifest must be an object mapping CAD file paths to lists.")
        for source, targets in references.items():
            source = valid_relative(source)
            if not isinstance(targets, list):
                raise ValueError("Each manifest value must be a list of references.")
            if source not in files:
                report["findings"].append({"code": "MISSING_SOURCE", "file": source})
            for target in targets:
                target = valid_relative(target)
                if target not in files:
                    report["findings"].append({"code": "MISSING_REFERENCE", "file": source, "reference": target})
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--manifest", type=Path)
    p.add_argument("--output", type=Path)
    args = p.parse_args()
    try:
        result = json.dumps(audit(args.folder, args.manifest), indent=2)
        if args.output:
            with args.output.open("x", encoding="utf-8") as out:
                out.write(result + "\n")
        print(result)
    except (OSError, ValueError) as exc:
        p.error(str(exc))


if __name__ == "__main__":
    main()
