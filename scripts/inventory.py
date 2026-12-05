#!/usr/bin/env python3
"""List report source files and identify duplicate bytes."""

import argparse
import hashlib
import json
from pathlib import Path


IGNORED = {".git", ".obsidian", "__pycache__", "node_modules"}
TYPES = {
    ".csv": "data", ".tsv": "data", ".xlsx": "data", ".xls": "data", ".json": "data",
    ".doc": "document", ".docx": "document", ".md": "document", ".txt": "document",
    ".pdf": "document", ".pptx": "presentation", ".potx": "presentation",
    ".png": "image", ".jpg": "image", ".jpeg": "image", ".webp": "image",
}


def fingerprint(file):
    digest = hashlib.sha256()
    with file.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def files_for(path):
    if path.is_file():
        yield path
        return
    for file in sorted(path.rglob("*")):
        relative = file.relative_to(path)
        if not file.is_symlink() and not any(
            part.startswith(".") or part in IGNORED for part in relative.parts
        ) and file.is_file():
            yield file


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sources", nargs="+", type=Path)
    args = parser.parse_args()
    seen_paths, hashes, records = set(), {}, []
    failed = False
    for source in args.sources:
        if not source.exists():
            records.append({"file": str(source), "error": "路径不存在"})
            failed = True
            continue
        for file in files_for(source):
            resolved = file.resolve()
            if resolved in seen_paths:
                continue
            seen_paths.add(resolved)
            try:
                digest = fingerprint(file)
                kind = TYPES.get(file.suffix.lower(), "other")
                entry = {"file": str(file), "type": kind, "bytes": file.stat().st_size}
                if digest in hashes:
                    entry["duplicate_of"] = hashes[digest]
                else:
                    hashes[digest] = str(file)
            except OSError as error:
                entry = {"file": str(file), "error": str(error)}
                failed = True
            records.append(entry)
    print(json.dumps(records, ensure_ascii=False, indent=2))
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
