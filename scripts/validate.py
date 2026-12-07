#!/usr/bin/env python3
"""Check every initiative folder. Runs in CI on each pull request; exit 1 on any error.

Checks:
  - required files: initiative.yaml, prompt.md, pitch.md, launch/producthunt.md, launch/linkedin.md
  - initiative.yaml fields and allowed values (phase, kind, slug = folder name)
  - every product has repo, workspace, epic, cluster, status_file
  - prompt.md's factory inputs block is current (render_prompt.py --check)
  - prompt.md doesn't name a different Orunbase account than initiative.yaml
  - no secrets: nothing that looks like a token in any file of the folder
  - phases past "initialize" have their ids filled in (workspace_id, slack.channel)
"""
import os
import re
import subprocess
import sys

from common import ROOT, factory, initiatives

KINDS = {"new", "port", "move"}
REQUIRED = ["initiative.yaml", "prompt.md", "pitch.md", "launch/producthunt.md", "launch/linkedin.md"]
SECRET = re.compile(r"(sk-ant-[A-Za-z0-9_-]{10,}|ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|xox[abp]-[A-Za-z0-9-]{10,}|AKIA[0-9A-Z]{16})")
ACCOUNT = re.compile(r"openproduct-[a-z0-9]{6,}")


def check(slug: str, cfg: dict, phases: list[str], template: bool) -> list[str]:
    errs = []
    folder = os.path.join(ROOT, "initiatives", slug)
    for f in REQUIRED:
        if not os.path.exists(os.path.join(folder, f)):
            errs.append(f"missing {f}")
    if template:
        return errs
    if cfg.get("slug") != slug:
        errs.append(f"slug '{cfg.get('slug')}' must equal the folder name")
    if cfg.get("phase") not in phases:
        errs.append(f"phase '{cfg.get('phase')}' not in factory.yaml phases")
    if cfg.get("kind") not in KINDS:
        errs.append(f"kind must be one of {sorted(KINDS)}")
    orun = cfg.get("orun") or {}
    if not orun.get("account"):
        errs.append("orun.account is required")
    for i, p in enumerate(cfg.get("products") or []):
        for k in ("repo", "workspace", "epic", "cluster", "status_file"):
            if not p.get(k):
                errs.append(f"products[{i}].{k} is required")
        if cfg.get("phase") not in {"drafted", "initialize"} and not p.get("workspace_id"):
            errs.append(f"products[{i}].workspace_id is required after initialize")
    if not cfg.get("products"):
        errs.append("at least one product is required")
    if cfg.get("phase") not in {"drafted", "initialize"} and not (cfg.get("slack") or {}).get("channel"):
        errs.append("slack.channel is required after initialize")
    if (cfg.get("openproduct") or {}).get("list") and not str(orun.get("account", "")).startswith("openproduct-"):
        errs.append("openproduct.list is true but the account isn't an openproduct account")
    prompt = os.path.join(folder, "prompt.md")
    if os.path.exists(prompt):
        r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "render_prompt.py"), slug, "--check"],
                           capture_output=True, text=True)
        if r.returncode:
            errs.append(r.stdout.strip())
        with open(prompt) as f:
            named = set(ACCOUNT.findall(f.read()))
        if orun.get("account") and named and orun["account"] not in named:
            errs.append(f"prompt.md names {sorted(named)} but initiative.yaml says {orun['account']}")
    for dirpath, _, files in os.walk(folder):
        for name in files:
            with open(os.path.join(dirpath, name), errors="replace") as f:
                if SECRET.search(f.read()):
                    errs.append(f"{os.path.relpath(os.path.join(dirpath, name), folder)} looks like it holds a secret")
    return errs


def main() -> int:
    f = factory()
    phases = f.get("phases") or []
    failed = 0
    for slug, cfg in initiatives(include_template=True):
        errs = check(slug, cfg, phases, slug.startswith("_"))
        if errs:
            failed += 1
            print(f"✗ {slug}")
            for e in errs:
                print(f"    {e}")
        else:
            print(f"✓ {slug}")
    for k in ("summary_agent_id", "summary_channel"):
        if not (f.get("slack") or {}).get(k):
            print(f"! factory.yaml slack.{k} is not set yet (README Setup)")
    for name, r in (f.get("routines") or {}).items():
        if not r.get("id"):
            print(f"! factory.yaml routines.{name}.id is not set yet (README Setup)")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
