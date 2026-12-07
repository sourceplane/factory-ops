#!/usr/bin/env python3
"""Print the link to this run's Claude chat, for Slack messages.

Usage: python3 scripts/session_link.py <github-actions-run-id>
Prints one URL. Order of preference:
  1. The Claude session URL the dispatch workflow logged (CLAUDE_SESSION_URL=…).
  2. The GitHub Actions run page (its summary also links the Claude session).
  3. Nothing (run started by hand with "Run now"): prints an empty line.
"""
import re
import subprocess
import sys

REPO = "sourceplane/factory-ops"


def gh(path: str) -> str:
    try:
        return subprocess.run(["gh", "api", path], capture_output=True, text=True, timeout=30).stdout
    except Exception:
        return ""


def main() -> None:
    run_id = (sys.argv[1] if len(sys.argv) > 1 else "").strip()
    if not run_id.isdigit():
        print("")
        return
    jobs = gh(f"repos/{REPO}/actions/runs/{run_id}/jobs?per_page=10")
    for job_id in re.findall(r'"id":\s*(\d{8,})', jobs):
        log = gh(f"repos/{REPO}/actions/jobs/{job_id}/logs")
        m = re.search(r"CLAUDE_SESSION_URL=(https://claude\.ai/code/\S+)", log)
        if m:
            print(m.group(1))
            return
    print(f"https://github.com/{REPO}/actions/runs/{run_id}")


if __name__ == "__main__":
    main()
