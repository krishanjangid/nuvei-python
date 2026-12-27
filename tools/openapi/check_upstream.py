"""Compare downloaded OpenAPI files with the versions nuvei.v2 was generated from.

Prints a Markdown report of the files that differ, and nothing if they are all the same.

Usage: python tools/openapi/check_upstream.py FOLDER
"""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

folder = Path(sys.argv[1])
manifest = json.loads((Path(__file__).parent / "specs.json").read_text(encoding="utf-8"))
changed = []
for name, known in manifest.items():
    content = (folder / name).read_bytes()
    version = re.search(rb"^  version: *(\S+)", content, re.MULTILINE)
    if not content.startswith(b"openapi:") or version is None:
        raise SystemExit(f"{name} is not an OpenAPI file")
    if hashlib.sha256(content).hexdigest() != known["sha256"]:
        changed.append(f"- {name}: {known['version']} → {version[1].decode()}")
if changed:
    print("These files differ from the ones `nuvei.v2` was generated from:\n")
    print("\n".join(changed))
    print("\nDownload all the files, run `tools/openapi/generate.py` on the folder and review the diff.")
