#!/usr/bin/env python3
"""Scaffold a new initiative from initiatives/_template.

Usage: scripts/new_initiative.py <slug> "<Name>" [--account openproduct-…] [--baseline cirrus-baseline@baseline-vN]

Copies the template, fills slug, name, account and baseline, and writes prompt.md's factory inputs
block. Then: write prompt.md (or paste an existing software-factory prompt under its title), fill
pitch.md, open a pull request. Phase 1 starts after it merges (phases/1-initialize.md).
"""
import argparse
import os
import re
import shutil
import subprocess
import sys

from common import ROOT


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("slug")
    ap.add_argument("name")
    ap.add_argument("--account")
    ap.add_argument("--baseline")
    a = ap.parse_args()
    if not re.fullmatch(r"[a-z][a-z0-9-]{1,38}", a.slug):
        print("slug: lowercase letters, digits and hyphens, 2–39 characters")
        return 2
    src = os.path.join(ROOT, "initiatives", "_template")
    dst = os.path.join(ROOT, "initiatives", a.slug)
    if os.path.exists(dst):
        print(f"{dst} already exists")
        return 1
    shutil.copytree(src, dst)
    path = os.path.join(dst, "initiative.yaml")
    with open(path) as f:
        text = f.read()
    text = text.replace("name: My Product", f"name: {a.name}").replace("slug: my-product", f"slug: {a.slug}")
    text = text.replace('agent: "My Product Factory"', f'agent: "{a.name} Factory"')
    if a.account:
        text = text.replace("  account: null ", f"  account: {a.account} ", 1)
        if a.account.startswith("openproduct-"):
            text = text.replace("  list: false", "  list: true", 1)
    if a.baseline:
        text = text.replace("  baseline: null ", f"  baseline: {a.baseline} ", 1)
    with open(path, "w") as f:
        f.write(text)
    subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "render_prompt.py"), a.slug], check=False)
    print(f"created initiatives/{a.slug}/ — fill initiative.yaml, prompt.md and pitch.md, then open a PR")
    return 0


if __name__ == "__main__":
    sys.exit(main())
