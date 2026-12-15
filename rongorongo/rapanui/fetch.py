#!/usr/bin/env python3
"""Fetch and SHA-256-verify Rapa Nui & Rongorongo reference datasets into local/.

Outputs:
  - local/walworth_forms.csv
  - local/horley_map.json
  - local/tablets_echancree.json
  - local/rapanui_chants.txt
  - local/rongopy_rapanui/* (text files from jgregoriods/rongopy/rapa_nui_texts)
  - local/sources.json (manifest with url, file, sha256, bytes)
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
LOCAL_DIR = BASE_DIR / "local"
RONGOPY_DIR = LOCAL_DIR / "rongopy_rapanui"
MANIFEST_PATH = LOCAL_DIR / "sources.json"

USER_AGENT = "ancient-languages-rongorongo-fetch/1.0"

DIRECT_SOURCES = [
    (
        "https://raw.githubusercontent.com/lexibank/walworthpolynesian/master/cldf/forms.csv",
        "walworth_forms.csv",
    ),
    (
        "https://raw.githubusercontent.com/john-agentic-ai-tools/rongorongo-lab/main/data/horley_map.json",
        "horley_map.json",
    ),
    (
        "https://raw.githubusercontent.com/john-agentic-ai-tools/rongorongo-lab/main/data/tablets_echancree.json",
        "tablets_echancree.json",
    ),
    (
        "https://raw.githubusercontent.com/john-agentic-ai-tools/rongorongo-lab/main/data/rapanui_chants.txt",
        "rapanui_chants.txt",
    ),
]

RONGOPY_API_URL = (
    "https://api.github.com/repos/jgregoriods/rongopy/contents/rapa_nui_texts"
)

TEXT_EXTENSIONS = {".txt", ".md", ".csv", ".tsv", ".json", ".xml", ".html", ""}


def _http_get(url: str, accept: str | None = None) -> bytes:
    headers = {"User-Agent": USER_AGENT}
    if accept:
        headers["Accept"] = accept
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token and "github.com" in url:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read()


def _is_likely_text(data: bytes, filename: str) -> bool:
    ext = Path(filename).suffix.lower()
    if ext not in TEXT_EXTENSIONS:
        return False
    if b"\x00" in data[:8192]:
        return False
    try:
        data.decode("utf-8")
        return True
    except UnicodeDecodeError:
        try:
            data.decode("latin-1")
            return ext in {".txt", ".csv", ".tsv"}
        except UnicodeDecodeError:
            return False


def _write_and_record(url: str, dest: Path, data: bytes) -> dict:
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    digest = hashlib.sha256(data).hexdigest()
    rel = dest.relative_to(BASE_DIR).as_posix()
    return {
        "url": url,
        "file": rel,
        "sha256": digest,
        "bytes": len(data),
    }


def fetch_all() -> list[dict]:
    LOCAL_DIR.mkdir(parents=True, exist_ok=True)
    RONGOPY_DIR.mkdir(parents=True, exist_ok=True)
    entries: list[dict] = []

    for url, rel_name in DIRECT_SOURCES:
        dest = LOCAL_DIR / rel_name
        print(f"Fetching {url} -> {dest.relative_to(BASE_DIR)}")
        data = _http_get(url)
        entries.append(_write_and_record(url, dest, data))

    print(f"Listing {RONGOPY_API_URL}")
    listing_bytes = _http_get(RONGOPY_API_URL, accept="application/vnd.github+json")
    listing = json.loads(listing_bytes.decode("utf-8"))
    if not isinstance(listing, list):
        raise RuntimeError(f"Unexpected GitHub API response for {RONGOPY_API_URL}")

    for item in sorted(listing, key=lambda x: x.get("name", "")):
        if item.get("type") != "file":
            continue
        name = item["name"]
        dl_url = item.get("download_url")
        if not dl_url:
            continue
        ext = Path(name).suffix.lower()
        if ext not in TEXT_EXTENSIONS:
            print(f"Skipping non-text file: {name}")
            continue
        data = _http_get(dl_url)
        if not _is_likely_text(data, name):
            print(f"Skipping binary file: {name}")
            continue
        dest = RONGOPY_DIR / name
        print(f"Fetching {dl_url} -> {dest.relative_to(BASE_DIR)}")
        entries.append(_write_and_record(dl_url, dest, data))

    MANIFEST_PATH.write_text(
        json.dumps({"sources": entries}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote manifest {MANIFEST_PATH.relative_to(BASE_DIR)} ({len(entries)} files)")
    return entries


def main() -> int:
    try:
        fetch_all()
        return 0
    except (urllib.error.URLError, RuntimeError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
