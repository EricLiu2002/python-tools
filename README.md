# PythCompare

Compare two folders and save every pair of files with identical content to a CSV file.

## Setup (first time only)

From the project folder, create a virtual environment and install the dev requirements:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
```

If `python` fails to start (e.g. "No module named 'encodings'"), that Python install is broken; create the venv with a working one instead, e.g. `py -3.13 -m venv .venv`.

## Usage

Activate the virtual environment, then run the tool with the two folders to compare:

```powershell
.\.venv\Scripts\Activate.ps1
(.venv) PS C:\NewSkillsPratice\Python\pythcompare> python -m pythcompare "C:\SET\web-specsite" "C:\SET_7.0\web-specsite" -o matches.csv
```

- `-o matches.csv` is the output file (default: `matches.csv` in the current folder).
- Put paths in quotes if they contain spaces.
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
