#!/usr/bin/env python3
"""Reject tracked generated/vendor artifacts; optionally audit every tree in history."""
import argparse
import re
import subprocess
import sys
from pathlib import PurePosixPath

BAD_DIRS = {"__pycache__", ".venv", "venv", ".pytest_cache", ".mypy_cache",
            ".ruff_cache", ".direnv", "node_modules", "build", "dist", "target"}
BAD_SUFFIX = re.compile(r"\.(?:py[cod]|deb|rpm|zip|tar|tgz|gz|xz|bz2|zst|exe|dll|dylib|so(?:\..*)?|o|a|class|qcow2|vhdx?|iso|pem|key|log)$", re.I)
LOCAL_PATH = re.compile(rb"/(?:Users|home)/[^/\s\x00]+/|[A-Za-z]:\\(?:Users|Documents and Settings)\\")
MAGICS = (b"\x7fELF", b"MZ", b"!<arch>\n", b"PK\x03\x04", b"\x1f\x8b", b"\xfd7zXZ\x00")


def git(*args):
    return subprocess.check_output(["git", *args])


def forbidden(path):
    p = PurePosixPath(path)
    return (any(part in BAD_DIRS or part.endswith(".egg-info") for part in p.parts)
            or p.name == "result" or p.name.startswith("result-")
            or p.name in {".env", ".DS_Store"} or p.name.startswith(".env.")
            or bool(BAD_SUFFIX.search(path))
            or (p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp", ".gif", ".pdf"}
                and not path.startswith("docs/assets/")))


def check(paths, read):
    errors = []
    for path in paths:
        if forbidden(path):
            errors.append(f"tracked artifact/runtime file: {path}")
            continue
        data = read(path)
        if data.startswith(MAGICS):
            errors.append(f"native/archive magic: {path}")
        if LOCAL_PATH.search(data):
            errors.append(f"local filesystem path: {path}")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--history", metavar="REF", help="audit all commits reachable from REF")
    args = parser.parse_args()
    revisions = git("rev-list", "--reverse", args.history).decode().splitlines() if args.history else [None]
    failures = []
    for rev in revisions:
        if rev:
            entries = git("ls-tree", "-r", "--name-only", "-z", rev).decode().strip("\0").split("\0")
            read = lambda path: git("show", f"{rev}:{path}")
        else:
            entries = git("ls-files", "-z").decode().strip("\0").split("\0")
            read = lambda path: git("show", f":{path}")
        failures.extend(f"{rev or 'index'}: {err}" for err in check(filter(None, entries), read))
    if failures:
        print("\n".join(failures), file=sys.stderr)
        return 1
    print(f"Source artifact/local-path gate passed ({len(revisions)} tree(s))")
    return 0


if __name__ == "__main__":
    sys.exit(main())
