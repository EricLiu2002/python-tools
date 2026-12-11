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

## Deleting duplicates

Once you have a CSV from the compare step, you can delete the duplicate files listed in its `path_b` column (folder A is always kept):

```powershell
# Preview only (default): lists what would be deleted, deletes nothing
python -m pythcompare.delete matches.csv

# Actually delete (asks for confirmation first)
python -m pythcompare.delete matches.csv --delete

# Delete without the confirmation prompt
python -m pythcompare.delete matches.csv --delete --yes
```

- Before each deletion the tool re-checks that the `path_b` file still exists and is still byte-identical to its `path_a` file; otherwise it is skipped with a warning.
- A file that is also listed in the `path_a` column of any row is never deleted.
- Deletion is **permanent** (no recycle bin) and empty folders are left in place.
- Review the preview first: the report can include zero-byte files (they all match each other) and files inside `.git` folders. Edit the CSV to remove rows you want to keep.
- Exit code: 0 on success/dry run/declined, 1 if any deletion failed, 2 if the CSV is unusable.

## Development

```
pip install -r requirements-dev.txt
pytest
```

Requires Python 3.8+ (standard library only at runtime).
