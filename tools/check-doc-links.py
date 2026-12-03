#!/usr/bin/env python3
"""Check relative Markdown targets; do not make network or private-link requests."""
import pathlib
import re
import subprocess
import sys
import urllib.parse

root = pathlib.Path(__file__).resolve().parents[1]
files = subprocess.check_output(["git", "ls-files", "-z", "*.md"], cwd=root).decode().strip("\0").split("\0")
errors = []
for name in filter(None, files):
    path = root / name
    text = path.read_text()
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    for link in re.findall(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+[^)]*)?\)", text):
        url = urllib.parse.urlsplit(link)
        if url.scheme or url.netloc or not url.path:
            continue
        target = (path.parent / urllib.parse.unquote(url.path)).resolve()
        if not target.is_relative_to(root) or not target.exists():
            errors.append(f"{name}: missing/out-of-tree target {link}")
if errors:
    print("\n".join(errors), file=sys.stderr)
    sys.exit(1)
print(f"Relative Markdown link targets passed ({len(files)} documents; external URLs/fragments not validated)")
