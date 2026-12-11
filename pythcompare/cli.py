import argparse
import csv
import sys
from pathlib import Path

from .compare import find_matches

HEADER = ["path_a", "path_b", "size_bytes"]


def write_csv(matches, output, folder_a, folder_b):
    root_a = Path(folder_a).resolve()
    root_b = Path(folder_b).resolve()
    with open(output, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(HEADER)
        for m in matches:
            writer.writerow([str(root_a / m.path_a), str(root_b / m.path_b), m.size])


def build_parser():
    parser = argparse.ArgumentParser(
        prog="pythcompare",
        description="Find files with identical content in two folders and save them to a CSV.",
    )
    parser.add_argument("folder_a")
    parser.add_argument("folder_b")
    parser.add_argument("-o", "--output", default="matches.csv", help="output CSV path (default: matches.csv)")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    for folder in (args.folder_a, args.folder_b):
        if not Path(folder).is_dir():
            print(f"error: not a directory: {folder}", file=sys.stderr)
            return 2
    matches = find_matches(args.folder_a, args.folder_b)
    write_csv(matches, args.output, args.folder_a, args.folder_b)
    print(f"{len(matches)} matching pair(s) written to {args.output}")
    return 0
