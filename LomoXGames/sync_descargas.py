"""Writes LomoXGames/descargas.json: the downloads of every public LomoXSoft repository on GitHub (the files of all
their releases), for the page's counters when the GitHub API cannot be asked (60 calls an hour per visitor without a
token). The page asks GitHub itself first; this file is only its fallback, so run it now and then (e.g. with each
release).

Usage:
    python dist/_lomoxsoft_site/LomoXGames/sync_descargas.py

Uses the token of `gh auth token` if there is one (more calls an hour), and works without it.
"""
import datetime
import json
import os
import subprocess
import urllib.request

OWNER = "LomoXSoft"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT_JSON = os.path.join(HERE, "descargas.json")


def _token():
    try:
        return subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, timeout=20).stdout.strip()
    except Exception:
        return ""


def _get(url, token):
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json", "User-Agent": "lomoxgames-descargas"})
    if token:
        req.add_header("Authorization", "Bearer " + token)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def main():
    token = _token()
    repos = _get(f"https://api.github.com/users/{OWNER}/repos?per_page=100&type=owner", token)
    counts = {}
    for repo in repos:
        if repo.get("fork") or repo.get("private"):
            continue
        name = repo["name"]
        total, page = 0, 1
        while True:
            rels = _get(f"https://api.github.com/repos/{OWNER}/{name}/releases?per_page=100&page={page}", token)
            for rel in rels:
                for asset in rel.get("assets", []):
                    total += int(asset.get("download_count", 0))
            if len(rels) < 100:
                break
            page += 1
        counts[name] = total
    out = {
        "updated": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "total": sum(counts.values()),
        "repos": dict(sorted(counts.items(), key=lambda kv: -kv[1])),
    }
    with open(OUT_JSON, "w", encoding="utf-8", newline="\n") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"descargas.json: {out['total']} in all; " + ", ".join(f"{k} {v}" for k, v in out["repos"].items()))


if __name__ == "__main__":
    main()
