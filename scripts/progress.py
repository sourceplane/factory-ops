#!/usr/bin/env python3
"""Snapshot every enabled initiative's progress from its product repos, without Claude.

Usage:
  scripts/progress.py                      # every enabled initiative, JSON on stdout
  scripts/progress.py --initiative pdfcraft
  scripts/progress.py --github-output      # also write `attention=<json list>` for Actions
  FACTORY_CHECKOUTS=~/work scripts/progress.py   # read <dir>/<repo name> checkouts instead of GitHub

For each product repo it reads, at main:
  - the milestone table in `status_file`   (✅ = done, "in progress" = in progress, empty = todo)
  - the open rows of `waiting_file`         (a row whose item cell isn't struck through with ~~)
  - the newest merged pull request          (the progress signal)
and classifies the initiative as moving | waiting | stalled | idle-phase (phases/watchdog.md).
"""
import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys

from common import factory, github, initiatives, repo_file

ACTIVE = {"build", "complete", "launch", "initialize"}
MILESTONE_ROW = re.compile(r"^\|\s*\**([A-Z]{1,4}\d+)\**\s*[—–-]?[^|]*\|\s*([^|]*)\|")
WAITING_ROW = re.compile(r"^\|\s*(W\d+)\s*\|\s*([^|]*)\|")


def milestones(text: str) -> dict:
    out = {"done": [], "in_progress": [], "todo": []}
    for line in text.splitlines():
        m = MILESTONE_ROW.match(line.strip())
        if not m:
            continue
        mid, state = m.group(1), m.group(2).strip().lower()
        if state.startswith("✅"):
            out["done"].append(mid)
        elif state:
            out["in_progress"].append(mid)
        else:
            out["todo"].append(mid)
    return out


def open_waiting(text: str) -> list[dict]:
    rows = []
    for line in text.splitlines():
        m = WAITING_ROW.match(line.strip())
        if m and not m.group(2).strip().startswith("~~"):
            rows.append({"id": m.group(1), "what": m.group(2).strip()[:160]})
    return rows


def local_dir(repo: str) -> str | None:
    base = os.environ.get("FACTORY_CHECKOUTS")
    if not base:
        return None
    path = os.path.join(base, repo.split("/")[1])
    return path if os.path.isdir(os.path.join(path, ".git")) else None


def read(repo: str, path: str) -> str | None:
    d = local_dir(repo)
    if d:
        try:
            with open(os.path.join(d, path)) as f:
                return f.read()
        except OSError:
            return None
    return repo_file(repo, path)


def last_merge(repo: str) -> str | None:
    d = local_dir(repo)
    if d:
        r = subprocess.run(["git", "-C", d, "log", "-1", "--merges", "--format=%cI"], capture_output=True, text=True)
        out = r.stdout.strip()
        if not out:
            r = subprocess.run(["git", "-C", d, "log", "-1", "--format=%cI"], capture_output=True, text=True)
            out = r.stdout.strip()
        return dt.datetime.fromisoformat(out).astimezone(dt.timezone.utc).isoformat() if out else None
    pulls = github(f"repos/{repo}/pulls?state=closed&sort=updated&direction=desc&per_page=30") or []
    merged = [p["merged_at"] for p in pulls if isinstance(p, dict) and p.get("merged_at")]
    return max(merged) if merged else None


def snapshot(slug: str, cfg: dict, now: dt.datetime, stall_hours: int) -> dict:
    phase = cfg.get("phase", "drafted")
    products = []
    newest = None
    waiting = []
    for p in cfg.get("products") or []:
        repo = p["repo"]
        status = read(repo, p.get("status_file", "")) or ""
        wait_text = read(repo, p.get("waiting_file", "WAITING.md")) or ""
        merged = last_merge(repo)
        if merged and (newest is None or merged > newest):
            newest = merged
        rows = open_waiting(wait_text)
        waiting += [{"id": f"{repo.split('/')[1]}:{r['id']}", "what": r["what"]} for r in rows]
        products.append({
            "repo": repo,
            "milestones": milestones(status),
            "last_merge_at": merged,
            "readable": bool(status),
        })
    hours = None
    if newest:
        hours = round((now - dt.datetime.fromisoformat(newest.replace("Z", "+00:00"))).total_seconds() / 3600, 1)
    if not cfg.get("enabled", False) or phase not in ACTIVE:
        cls = "skip"
    elif any(not p["readable"] for p in products):
        cls = "unreadable"
    elif all(not (p["milestones"]["in_progress"] or p["milestones"]["todo"]) for p in products) and phase == "build":
        cls = "phase-done"
    elif hours is not None and hours < stall_hours:
        cls = "moving"
    elif waiting:
        cls = "waiting"
    else:
        cls = "stalled"
    done = sum(len(p["milestones"]["done"]) for p in products)
    total = sum(sum(len(v) for v in p["milestones"].values()) for p in products)
    return {
        "slug": slug,
        "phase": phase,
        "class": cls,
        "hours_since_merge": hours,
        "milestones": f"{done}/{total}",
        "products": products,
        "waiting": waiting,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--initiative")
    ap.add_argument("--github-output", action="store_true")
    args = ap.parse_args()
    f = factory()
    stall = int(f.get("limits", {}).get("stall_hours", 24))
    now = dt.datetime.now(dt.timezone.utc)
    result = []
    for slug, cfg in initiatives():
        if args.initiative and slug != args.initiative:
            continue
        result.append(snapshot(slug, cfg, now, stall))
    print(json.dumps(result, indent=2))
    attention = [r for r in result if r["class"] in {"waiting", "stalled", "phase-done", "unreadable"}]
    for r in result:
        print(f"{r['slug']}: {r['class']} · {r['milestones']} milestones · "
              f"{r['hours_since_merge']} h since merge · {len(r['waiting'])} waiting", file=sys.stderr)
    if args.github_output and os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as out:
            out.write(f"attention={json.dumps([r['slug'] for r in attention])}\n")
            out.write(f"count={len(attention)}\n")


if __name__ == "__main__":
    main()
