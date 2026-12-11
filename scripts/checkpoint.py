"""Restore a known starting point into a new ignored practice directory."""

import argparse
from pathlib import Path, PurePosixPath
import re
import shutil
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
SUPPORT = (".devcontainer", ".gitignore", ".gitattributes", "requirements.txt",
           "requirements-dev.txt", "README.md", "QUICK-REFERENCE.md",
           "IMPLEMENTATION-CHECKLIST.md", "DEPENDENCIES.md", "exercises", "worksheets",
           "examples", "evidence", "fallback-scans", "tests", "scripts", "checkpoints")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("exercise", type=int)
    parser.add_argument("--name", default="", help="Optional suffix for a second attempt")
    args = parser.parse_args()
    if args.name and not re.fullmatch(r"[a-z0-9-]{1,30}", args.name):
        parser.error("Use lowercase letters, digits and hyphens in --name.")
    prefix = f"before-{args.exercise:02d}"
    suffix = f"-{args.name}" if args.name else ""
    parent = ROOT / ".lab" / "checkpoints"
    destination = parent / f"{prefix}{suffix}"

    with ZipFile(ROOT / "checkpoints" / "states.zip") as archive:
        names = [PurePosixPath(name) for name in archive.namelist()
                 if name.startswith(prefix + "/")]
        if not names:
            parser.error("No checkpoint for that exercise. Use a number from the README.")
        if destination.exists():
            parser.error("Practice folder already exists. Keep it and choose --name second-try.")
        destination.mkdir(parents=True, mode=0o700)
        ignore = shutil.ignore_patterns("__pycache__", "*.pyc", ".pytest_cache", "live",
                                        ".lab", ".venv", "*.sqlite*", "*.db", "*.key", ".env*")
        for name in SUPPORT:
            source = ROOT / name
            if source.is_dir():
                shutil.copytree(source, destination / name, ignore=ignore)
            elif source.is_file():
                shutil.copy2(source, destination / name)
        for name in names:
            if ".." in name.parts:
                raise ValueError("Malformed checkpoint entry.")
            file = destination.joinpath(*name.parts[1:])
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_bytes(archive.read(str(name)))
    print("Practice folder:", destination.relative_to(ROOT))
    print("Keep your activated Python 3.14 environment when changing into it.")
    print("Generate fresh exercise keys with python scripts/new-keys.py.")


if __name__ == "__main__":
    main()
