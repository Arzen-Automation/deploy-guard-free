"""Check project configuration without evaluating shell code or logging values."""
import os
from pathlib import Path
import re
import subprocess
import sys


def items(name):
    return {part.strip() for part in os.getenv(name, "").split(",") if part.strip()}


def main():
    keys = items("ARZEN_KEYS")
    files = items("ARZEN_FILES")
    if not all(re.fullmatch(r"[a-zA-Z_]\w*", k, re.ASCII) for k in keys):
        raise ValueError
    for name in files:
        if (not re.fullmatch(r"[a-zA-Z0-9_.-]+(?:/[a-zA-Z0-9_.-]+)*", name)
                or any(p in {".", "..", ".git"} for p in name.split("/"))):
            raise ValueError
    tracked = subprocess.check_output(["git", "ls-files", "-z"]).split(b"\0")
    errors = []
    if any(path.split(b"/")[-1] == b".env" for path in tracked):
        errors.append("Git tracks a .env file. Review the exposure and rotate affected credentials.")
    template = Path(".env.example")
    if template.is_symlink() or not template.is_file():
        errors.append("Add a regular .env.example file at the repository root.")
    else:
        with template.open("rb") as source:
            content = source.read(1048577)
        if len(content) > 1048576:
            raise ValueError
        names = set(re.findall(r"^[ \t]*(?:export[ \t]+)?([A-Za-z_]\w*)[ \t]*=",
                               content.decode("utf-8-sig"), re.MULTILINE | re.ASCII))
        for key in sorted(keys - names):
            errors.append(f"Document {key} in .env.example with a placeholder.")
    for name in sorted(files):
        path = Path(name)
        if any(p.is_symlink() for p in [*reversed(path.parents), path]) or not path.is_file():
            errors.append(f"Missing required regular file: {name}")
    for error in errors:
        print("::error::" + error)
    print(f"Deploy Guard Free checked {len(keys)} required keys and {len(files)} required files. "
          f"Found {len(errors)} issues.")
    return int(bool(errors))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, subprocess.CalledProcessError):
        print("::error::Check input names, UTF-8 template size (1 MiB max) and Git checkout.")
        sys.exit(2)
