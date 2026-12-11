"""Delete the path_b files listed in a CSV produced by the compare tool."""
import argparse
import csv
import os
import sys
from dataclasses import dataclass, field

from .compare import hash_file


class CsvError(Exception):
    pass


@dataclass
class Plan:
    eligible: list = field(default_factory=list)  # [(path_a, path_b, size)]
    skipped: list = field(default_factory=list)  # [(path_b, reason)]


def _warn(message):
    print(f"warning: {message}", file=sys.stderr)


def _norm(path):
    return os.path.normcase(os.path.abspath(path))


def read_rows(csv_path):
    """Return [(path_a, path_b)] from a compare CSV; raise CsvError if unusable."""
    try:
        with open(csv_path, newline="", encoding="utf-8-sig") as handle:
            reader = csv.DictReader(handle)
            fields = reader.fieldnames or []
            if "path_a" not in fields or "path_b" not in fields:
                raise CsvError(f"{csv_path}: missing path_a/path_b header")
            return [(row["path_a"], row["path_b"]) for row in reader if row["path_a"] and row["path_b"]]
    except (OSError, UnicodeDecodeError, csv.Error) as exc:
        raise CsvError(f"cannot read {csv_path}: {getattr(exc, 'strerror', None) or exc}")


def _is_regular(path):
    return os.path.isfile(path) and not os.path.islink(path)


def _same_file(a, b):
    if _norm(a) == _norm(b):
        return True
    try:
        return os.path.samefile(a, b)
    except OSError:
        return False


def _identical(path_a, path_b):
    """Return (size, None) if byte-identical, else (None, reason)."""
    try:
        size_a = os.stat(path_a).st_size
        size_b = os.stat(path_b).st_size
        if size_a != size_b:
            return None, "content differs from reference"
        if hash_file(path_a) != hash_file(path_b):
            return None, "content differs from reference"
    except OSError as exc:
        return None, f"cannot read: {exc.strerror or exc}"
    return size_b, None


def build_plan(rows):
    """Decide which path_b files are safe to delete, verifying each pair now."""
    references = {_norm(a) for a, _ in rows}
    plan = Plan()
    seen = set()
    for path_a, path_b in rows:
        key = _norm(path_b)
        if key in seen:
            continue
        seen.add(key)
        reason = None
        if key in references:
            reason = "also used as a reference file"
        elif _same_file(path_a, path_b):
            reason = "same file as its reference"
        elif not _is_regular(path_b):
            reason = "file no longer exists"
        elif not _is_regular(path_a):
            reason = "reference file missing"
        else:
            size, reason = _identical(path_a, path_b)
        if reason:
            plan.skipped.append((path_b, reason))
            _warn(f"skipping {path_b}: {reason}")
        else:
            plan.eligible.append((path_a, path_b, size))
    return plan


def delete_files(eligible):
    """Delete files; return (deleted, failed) where each item is (path_b, size/err)."""
    deleted, failed = [], []
    for _path_a, path_b, size in eligible:
        try:
            os.remove(path_b)
            deleted.append((path_b, size))
        except OSError as exc:
            reason = exc.strerror or str(exc)
            _warn(f"cannot delete {path_b}: {reason}")
            failed.append((path_b, reason))
    return deleted, failed


def build_parser():
    parser = argparse.ArgumentParser(
        prog="python -m pythcompare.delete",
        description="Delete the path_b files listed in a compare CSV. Dry run unless --delete is given.",
    )
    parser.add_argument("csv_file")
    parser.add_argument("--delete", action="store_true", help="actually delete the files (default: dry run)")
    parser.add_argument("--yes", action="store_true", help="with --delete, do not ask for confirmation")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        rows = read_rows(args.csv_file)
    except CsvError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    plan = build_plan(rows)
    total = sum(size for _, _, size in plan.eligible)

    if not args.delete:
        for _a, path_b, _s in plan.eligible:
            print(f"would delete: {path_b}")
        print(f"dry run: {len(plan.eligible)} file(s) would be deleted ({total} bytes freed), "
              f"{len(plan.skipped)} skipped. Use --delete to delete.")
        return 0

    if plan.eligible and not args.yes:
        try:
            answer = input(f"Delete {len(plan.eligible)} file(s) ({total} bytes)? [y/N] ")
        except EOFError:
            answer = ""
        if answer.strip().lower() not in ("y", "yes"):
            print("aborted: nothing deleted")
            return 0

    deleted, failed = delete_files(plan.eligible)
    freed = sum(size for _, size in deleted)
    print(f"deleted {len(deleted)}, skipped {len(plan.skipped)}, failed {len(failed)}; {freed} bytes freed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
