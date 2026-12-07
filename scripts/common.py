"""Shared helpers for the factory-ops scripts (stdlib + PyYAML only)."""
import base64
import glob
import json
import os
import subprocess
import urllib.error
import urllib.request

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_yaml(path: str) -> dict:
    with open(path) as f:
        return yaml.safe_load(f) or {}


def factory() -> dict:
    return load_yaml(os.path.join(ROOT, "factory.yaml"))


def initiatives(include_template: bool = False) -> list[tuple[str, dict]]:
    out = []
    for path in sorted(glob.glob(os.path.join(ROOT, "initiatives", "*", "initiative.yaml"))):
        folder = os.path.basename(os.path.dirname(path))
        if folder.startswith("_") and not include_template:
            continue
        out.append((folder, load_yaml(path)))
    return out


def github(path: str):
    """GET a GitHub REST path. Uses `gh api` when available (authenticated), else anonymous HTTPS."""
    try:
        r = subprocess.run(["gh", "api", path], capture_output=True, text=True, timeout=60)
        if r.returncode == 0:
            return json.loads(r.stdout)
    except (FileNotFoundError, subprocess.TimeoutExpired, json.JSONDecodeError):
        pass
    req = urllib.request.Request(
        f"https://api.github.com/{path.lstrip('/')}",
        headers={"Accept": "application/vnd.github+json", "User-Agent": "factory-ops"},
    )
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.loads(resp.read())
    except (urllib.error.HTTPError, urllib.error.URLError):
        return None


def repo_file(repo: str, path: str, ref: str = "main") -> str | None:
    data = github(f"repos/{repo}/contents/{path}?ref={ref}")
    if not isinstance(data, dict) or "content" not in data:
        return None
    return base64.b64decode(data["content"]).decode("utf-8", "replace")
