#!/usr/bin/env python3
"""Fetch and SHA-256-verify Rapa Nui & Rongorongo reference datasets into local/.

Outputs:
  - local/walworth_forms.csv
  - local/horley_map.json
  - local/tablets_echancree.json
  - local/rapanui_chants.txt
  - local/horley_encoding.py (rongopy's Horley allograph encoding, read as data only)
  - local/rongopy_rapanui/* (text files from jgregoriods/rongopy/rapa_nui_texts)
  - local/abvd_forms.csv, abvd_languages.csv, abvd_parameters.csv (lexibank/abvd, pinned commit)
  - local/kieviet/*.tex (Kieviet 2017, A Grammar of Rapa Nui, langsci/124, pinned commit)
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
    (
        "https://raw.githubusercontent.com/jgregoriods/rongopy/master/horley_encoding.py",
        "horley_encoding.py",
    ),
]

# --- Track C: expanded lexical / grammatical sources (pinned commits + sha256) ---
ABVD_SHA = "007d0c41ef4232cca80151a0a303d6255d952ad9"  # lexibank/abvd master at fetch time
KIEVIET_SHA = "7d05faa68001438a90d1dcbba525eeea3cc89476"  # langsci/124 master at fetch time
KIEVIET_CHAPTERS = [
    "02phonology", "03nounsverbs", "04closedwordclasses", "05nounphrase",
    "06possession", "07verbphrase", "08verbalclause", "09nonverbalclauses",
    "10mood", "11combiningclauses", "appendixA",
]

PINNED_SOURCES = [
    (f"https://raw.githubusercontent.com/lexibank/abvd/{ABVD_SHA}/cldf/{n}.csv", f"abvd_{n}.csv")
    for n in ("forms", "languages", "parameters")
] + [
    (f"https://raw.githubusercontent.com/langsci/124/{KIEVIET_SHA}/chapters/{c}.tex", f"kieviet/{c}.tex")
    for c in KIEVIET_CHAPTERS
]

# Expected SHA-256 of the pinned new sources; a mismatch aborts the fetch.
EXPECTED_SHA256 = {
    "abvd_forms.csv": "309f07076eb49d6c993891db7a1435bab56feafc8be1053edfff15085d7c51db",
    "abvd_languages.csv": "bbf1ef69846c900b817de00a0f2ec5bc86bfeac4d7281c26d9faf409d18f443c",
    "abvd_parameters.csv": "41c4a03511208b2f946e3a6ed46cf6a1b8d14e9c5c6afee432d3c900758e655b",
    "kieviet/02phonology.tex": "85e00408661cd5ca575b2ecf5cf314cb1261df96e3c65e92216c326c4b671c67",
    "kieviet/03nounsverbs.tex": "30ce908da990f5e81628b501018eb625da0dc25805a8d977ceef061bb1cf71e7",
    "kieviet/04closedwordclasses.tex": "5a7a5afe0f6862cba6255e6f4414eebf01b7d7c2763b7f4f8f9457f79b80c3cd",
    "kieviet/05nounphrase.tex": "f2b163c7330af3755ddfc6e88d3261d777a017f3a6c09f3046a8b13e49aef7af",
    "kieviet/06possession.tex": "ee3477fb315fc30e10dc0ba7d3ef17efac5a0331937475afdcf01fc47db3578c",
    "kieviet/07verbphrase.tex": "b23e80f3b7d25dcdeda5b06319f07efa8cc92d0c274a0b7ed96a742292de5322",
    "kieviet/08verbalclause.tex": "c380db9598d8a708d03b358d0e1a2bc8627e11a361ed05bccb5ff25b05f26dd0",
    "kieviet/09nonverbalclauses.tex": "2f29478f8fe2b61290ad8539c94742dfa180a21d0ba82431e25801d31792f3d5",
    "kieviet/10mood.tex": "38f31b7669b4963f056e096a6147b389591d59f5f7c90eb9a68822abbb6b94b8",
    "kieviet/11combiningclauses.tex": "aa8463bf70bbbd63be3b42c9e13ba76beddf4ecb332c81f62f465fdce3a5b126",
    "kieviet/appendixA.tex": "4c53e1221bf9bfec02ddeb1c9dc2bad4d787846903267646957ceb9f5cd5af29",
}

# Used when the unauthenticated GitHub contents API is rate-limited (HTTP 403).
RONGOPY_FALLBACK_FILES = ["barthel.txt", "blixen.txt", "fischer.txt"]
RONGOPY_RAW_BASE = "https://raw.githubusercontent.com/jgregoriods/rongopy/master/rapa_nui_texts/"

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

    for url, rel_name in PINNED_SOURCES:
        dest = LOCAL_DIR / rel_name
        print(f"Fetching {url} -> {dest.relative_to(BASE_DIR)}")
        data = _http_get(url)
        digest = hashlib.sha256(data).hexdigest()
        if digest != EXPECTED_SHA256[rel_name]:
            raise RuntimeError(
                f"SHA-256 mismatch for {rel_name}: expected {EXPECTED_SHA256[rel_name]}, got {digest}"
            )
        entries.append(_write_and_record(url, dest, data))

    print(f"Listing {RONGOPY_API_URL}")
    try:
        listing_bytes = _http_get(RONGOPY_API_URL, accept="application/vnd.github+json")
        listing = json.loads(listing_bytes.decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if exc.code not in (403, 429):
            raise
        print(f"GitHub API unavailable ({exc.code}); using pinned file list")
        listing = [{"type": "file", "name": n, "download_url": RONGOPY_RAW_BASE + n}
                   for n in RONGOPY_FALLBACK_FILES]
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
