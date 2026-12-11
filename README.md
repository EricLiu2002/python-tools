# PythCompare

Compare two folders and save every pair of files with identical content to a CSV file.

## Usage

```
python -m pythcompare FOLDER_A FOLDER_B -o matches.csv
```

- Both folders are scanned recursively.
- Files match when their bytes are identical, regardless of file name or subfolder.
- Nothing is modified or deleted; unreadable files are skipped with a warning on stderr.
- Exit code is non-zero if either folder does not exist.

## Output

UTF-8 CSV with header `path_a,path_b,size_bytes`, one row per matching pair (`path_a` and `path_b` are full absolute paths; rows sorted). If a file matches several files in the other folder, each pairing gets its own row. If nothing matches, only the header is written.

Note: all empty (zero-byte) files are byte-identical, so they match each other.

## Development

```
pip install -r requirements-dev.txt
pytest
```

Requires Python 3.8+ (standard library only at runtime).
