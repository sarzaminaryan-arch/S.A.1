#!/usr/bin/env python3
"""Pin the public subscriptions from the Drive archive to the phone scan time.

Only public source metadata is written to the manifest. Subscription bodies are
kept in the caller's temporary directory and must never be uploaded as artifacts.
"""

import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import time
from urllib.error import HTTPError
from urllib.parse import quote, urlencode, urlsplit
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SOURCES = ROOT / "app/src/main/assets/sources.json"
DEFAULT_AS_OF = "2026-12-26T15:39:41Z"


def github(path):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "PamisVPN-live-health"}
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    url = "https://api.github.com/" + path
    for attempt in range(4):
        try:
            with urlopen(Request(url, headers=headers), timeout=35) as response:
                return json.load(response)
        except HTTPError as error:
            if error.code not in (403, 429, 500, 502, 503, 504) or attempt == 3:
                raise
            time.sleep(2 ** attempt)
    raise AssertionError("unreachable")


def source_parts(url):
    parts = urlsplit(url)
    if parts.scheme != "https" or parts.netloc != "raw.githubusercontent.com":
        raise ValueError("only the public GitHub source manifest is supported")
    segments = parts.path.strip("/").split("/")
    if len(segments) < 4:
        raise ValueError("invalid GitHub source path")
    return segments[0], segments[1], segments[2], "/".join(segments[3:])


def git_blob_sha(data):
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()


def fetch_sources(manifest_path, out, as_of):
    data = manifest_path.read_bytes()
    sources = json.loads(data)
    out.mkdir(parents=True, exist_ok=True)
    os.chmod(out, 0o700)
    manifest = {
        "sources_manifest_sha256": hashlib.sha256(data).hexdigest(),
        "as_of": as_of,
        "max_per_source": sources["maxPerSource"],
        "sources": [],
    }
    for index, source in enumerate(sources["sources"]):
        owner, repo, branch, path = source_parts(source["urls"][0])
        query = urlencode({"path": path, "sha": branch, "until": as_of, "per_page": 1})
        commits = github(f"repos/{owner}/{repo}/commits?{query}")
        if not commits:
            raise RuntimeError(f"no historical commit for {source['name']}")
        commit = commits[0]
        ref = commit["sha"]
        escaped_path = quote(path, safe="/")
        entry = github(f"repos/{owner}/{repo}/contents/{escaped_path}?ref={ref}")
        if entry.get("type") != "file":
            raise RuntimeError(f"source is not a file: {source['name']}")
        if entry.get("encoding") == "base64" and entry.get("content"):
            body = base64.b64decode(entry["content"])
        else:
            blob = github(f"repos/{owner}/{repo}/git/blobs/{entry['sha']}")
            if blob.get("encoding") != "base64":
                raise RuntimeError(f"unexpected Git blob encoding for {source['name']}")
            body = base64.b64decode(blob["content"])
        if len(body) != entry["size"] or git_blob_sha(body) != entry["sha"]:
            raise RuntimeError(f"Git blob integrity mismatch: {source['name']}")
        filename = f"source-{index}.txt"
        destination = out / filename
        destination.write_bytes(body)
        os.chmod(destination, 0o600)
        manifest["sources"].append({
            "name": source["name"], "repository": f"{owner}/{repo}", "path": path,
            "branch": branch, "commit": ref, "committed_at": commit["commit"]["committer"]["date"],
            "blob_sha": entry["sha"], "sha256": hashlib.sha256(body).hexdigest(),
            "bytes": len(body), "file": filename,
        })
    manifest_path = out / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"as_of": as_of, "sources": len(manifest["sources"]),
                      "bytes": sum(s["bytes"] for s in manifest["sources"])}, sort_keys=True))
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", type=Path, default=DEFAULT_SOURCES)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--as-of", default=DEFAULT_AS_OF)
    args = parser.parse_args()
    fetch_sources(args.sources, args.out, args.as_of)


if __name__ == "__main__":
    main()
