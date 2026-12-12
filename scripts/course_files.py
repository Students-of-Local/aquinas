"""Inventory explicitly selected course files and ZIPs locally. Never extract or run entries."""
from __future__ import annotations

import argparse
from codecs import BOM_UTF8
import hashlib
import json
import lzma
import stat
import zipfile
import zlib
from pathlib import Path, PurePosixPath

MAX_BYTES = 512 * 1024 * 1024
MAX_FILES = 1000
MAX_DIRECTORY_BYTES = 4 * 1024 * 1024
ERRORS = (OSError, ValueError, RuntimeError, EOFError, lzma.LZMAError, zlib.error, zipfile.BadZipFile)


def bounded_zip(stream, slots):
    # ZipFile eagerly builds every ZipInfo. Reuse its ZIP64-aware footer reader
    # before that allocation and bound metadata bytes even if the count is wrong.
    footer = zipfile._EndRecData(stream)
    if (not footer or footer[zipfile._ECD_ENTRIES_TOTAL] > slots
            or footer[zipfile._ECD_SIZE] > MAX_DIRECTORY_BYTES):
        raise ValueError
    return zipfile.ZipFile(stream)


def inventory(paths):
    rows, seen = [], {}
    remaining = MAX_BYTES

    def inspect(label, name, size, opener):
        nonlocal remaining
        if not size or size > remaining:
            rows.append(dict(item=label, gap="empty file or byte budget exceeded"))
            return
        remaining -= size
        digest = hashlib.sha256()
        head = b""
        try:
            with opener() as stream:
                while block := stream.read(min(size + 1, 1024 * 1024)):
                    size -= len(block)
                    if size < 0:
                        raise ValueError
                    if not head:
                        head = block[:4096]
                    digest.update(block)
            if size:
                raise ValueError
        except ERRORS:
            rows.append(dict(item=label, gap="cannot read full file"))
            return
        ext = PurePosixPath(name).suffix.lower()
        header = head.removeprefix(BOM_UTF8).lstrip().lower()
        if (ext == ".pdf" and b"%PDF-" not in head[:1024]
                or ext in {".docx", ".pptx", ".xlsx"} and not head.startswith(b"PK\x03\x04")
                or ext == ".zip" or header.startswith((b"<html", b"<!doctype html"))):
            rows.append(dict(item=label, gap="check file type, sign-in page or nested archive"))
            return
        key = digest.hexdigest()
        rows.append(dict(item=label, duplicate_of=seen[key]) if key in seen else dict(item=label, sha256=key))
        seen.setdefault(key, label)

    for index, path in enumerate(paths, 1):
        label = f"{index}/{path.name}"
        if len(rows) >= MAX_FILES:
            rows.append(dict(item=label, gap="file count limit, split batch"))
            continue
        try:
            if path.is_symlink() or not path.is_file():
                raise ValueError
            if path.suffix.lower() != ".zip":
                inspect(label, path.name, path.stat().st_size, lambda: path.open("rb"))
                continue
            if path.stat().st_size > MAX_BYTES:
                raise ValueError
            with path.open("rb") as stream, bounded_zip(stream, MAX_FILES - len(rows)) as archive:
                entries = archive.infolist()
                if len(entries) + len(rows) > MAX_FILES:
                    raise ValueError
                before = len(rows)
                for n, entry in enumerate(entries, 1):
                    name = PurePosixPath(entry.filename)
                    if entry.is_dir() or "__MACOSX" in name.parts or name.name == ".DS_Store":
                        continue
                    item = f"{label}#{n}/{name.name}"
                    if stat.S_ISLNK(entry.external_attr >> 16) or name.is_absolute() or ".." in name.parts:
                        rows.append(dict(item=item, gap="unexpected archive path or link"))
                        continue
                    inspect(item, name.name, entry.file_size, lambda: archive.open(entry))
                if before == len(rows):
                    raise ValueError
        except ERRORS:
            rows.append(dict(item=label, gap="missing, unreadable, oversized or empty input"))
    return dict(distinct=len(seen), duplicates=sum("duplicate_of" in r for r in rows),
                gaps=sum("gap" in r for r in rows), items=rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", type=Path, nargs="+")
    report = inventory(parser.parse_args().files)
    print(json.dumps(report, indent=2))
    raise SystemExit(1 if report["gaps"] else 0)
