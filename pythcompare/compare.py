"""Core logic: find files with identical content across two folders."""
import hashlib
import os
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

CHUNK_SIZE = 1024 * 1024


@dataclass(frozen=True)
class Match:
    path_a: str  # relative to folder A, POSIX separators
    path_b: str  # relative to folder B, POSIX separators
    size: int
    sha256: str


def _warn(message):
    print(f"warning: {message}", file=sys.stderr)


def list_files(folder):
    """Return {relative_posix_path: size} for regular files under folder.

    Symlinks are skipped; files/dirs that cannot be accessed produce a warning.
    """
    root = Path(folder)
    result = {}

    def on_error(err):
        _warn(f"cannot read {err.filename}: {err.strerror}")

    for dirpath, _dirnames, filenames in os.walk(root, followlinks=False, onerror=on_error):
        for name in filenames:
            full = Path(dirpath) / name
            try:
                if full.is_symlink():
                    continue
                size = full.stat().st_size
            except OSError as exc:
                _warn(f"cannot read {full}: {exc.strerror}")
                continue
            result[full.relative_to(root).as_posix()] = size
    return result


def hash_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while chunk := handle.read(CHUNK_SIZE):
            digest.update(chunk)
    return digest.hexdigest()


def _hash_group(folder, rel_paths):
    """Return {sha256: [rel_path, ...]}, skipping unreadable files with a warning."""
    groups = defaultdict(list)
    for rel in rel_paths:
        full = Path(folder) / rel
        try:
            groups[hash_file(full)].append(rel)
        except OSError as exc:
            _warn(f"cannot read {full}: {exc.strerror or exc}")
    return groups


def find_matches(folder_a, folder_b):
    """Return sorted list of Match for byte-identical files in both folders."""
    files_a = list_files(folder_a)
    files_b = list_files(folder_b)

    by_size_a = defaultdict(list)
    by_size_b = defaultdict(list)
    for rel, size in files_a.items():
        by_size_a[size].append(rel)
    for rel, size in files_b.items():
        by_size_b[size].append(rel)

    matches = []
    for size in by_size_a.keys() & by_size_b.keys():
        hashes_a = _hash_group(folder_a, by_size_a[size])
        hashes_b = _hash_group(folder_b, by_size_b[size])
        for digest in hashes_a.keys() & hashes_b.keys():
            for rel_a in hashes_a[digest]:
                for rel_b in hashes_b[digest]:
                    matches.append(Match(rel_a, rel_b, size, digest))
    matches.sort(key=lambda m: (m.path_a, m.path_b))
    return matches
