#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Collect Wayback Machine CDX metadata and optionally download snapshots.

Python compatibility: 3.8+
Install dependencies with: python -m pip install -r requirements.txt
"""
from __future__ import print_function

import argparse
import hashlib
import json
import os
import re
import sys
import time

TARGETS = [
    {
        "name": "soumu_radio_regulations",
        "url": "https://www.tele.soumu.go.jp/horei/law_honbun/72393000.html",
    },
    {
        "name": "jarl_morse_2017",
        "url": "https://www.jarl.org/Japanese/A_Shiryo/A-C_Morse/morse_2017.pdf",
    },
    {
        "name": "scout_morse_pdf",
        "url": "http://scout.o.oo7.jp/mourusu.pdf",
    },
    {
        "name": "a1club_cw",
        "url": "https://a1club.org/info/CW.htm",
    },
    {
        "name": "a1club_japanese_morse",
        "url": "https://a1club.org/info/jap.htm",
    },
    {
        "name": "morseqcode",
        "url": "http://www.ab.cyberhome.ne.jp/~vocj/detasyu/morseqcode.htm",
    },
    {
        "name": "ksklog_v7_morse",
        "url": "http://ksklog.blog108.fc2.com/blog-entry-966.html",
    },
    {
        "name": "uncyclopedia_v7_morse",
        "url": "https://ja.uncyclopedia.info/wiki/%E3%83%A2%E3%83%BC%E3%83%AB%E3%82%B9%E6%B7%AB%E8%AA%9E",
    },
]

USER_AGENT = "WaybackMachine_ResearchTool/0.1 (research script)"


def safe_name(value):
    """Return a filesystem-safe component."""
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", str(value))


def snapshot_metadata(snapshot):
    """Extract CDX fields exposed by waybackpy snapshot objects."""
    fields = (
        "timestamp", "statuscode", "mimetype", "original",
        "archive_url", "digest", "length",
    )
    result = {}
    for field in fields:
        value = getattr(snapshot, field, None)
        if value is not None:
            result[field] = value
    return result


def get_snapshots(url, limit):
    """Return the latest limit snapshots in chronological order.

    A zero limit means no client-side limit. The CDX API may still impose
    server-side limits or availability constraints.
    """
    from waybackpy import WaybackMachineCDXServerAPI

    api = WaybackMachineCDXServerAPI(url, USER_AGENT)
    snapshots = list(api.snapshots())
    snapshots.sort(key=lambda item: str(getattr(item, "timestamp", "")))
    if limit > 0:
        snapshots = snapshots[-limit:]
    return snapshots


def _extension(snapshot):
    mime = str(getattr(snapshot, "mimetype", "") or "").lower()
    if "pdf" in mime:
        return ".pdf"
    if "html" in mime or "xhtml" in mime:
        return ".html"
    if "text/plain" in mime:
        return ".txt"
    return ".bin"


def download_snapshot(snapshot, destination):
    """Download the exact archive URL exposed by waybackpy."""
    import requests

    archive_url = getattr(snapshot, "archive_url", None)
    if not archive_url:
        raise ValueError("Snapshot has no archive_url")

    response = requests.get(
        archive_url,
        headers={"User-Agent": USER_AGENT},
        timeout=(15, 60),
    )
    response.raise_for_status()
    content = response.content
    with open(destination, "wb") as stream:
        stream.write(content)
    return {
        "http_status": response.status_code,
        "content_type": response.headers.get("Content-Type"),
        "bytes_written": len(content),
        "sha256": hashlib.sha256(content).hexdigest(),
    }


def run(output_dir, limit=8, pause=1.0, download=True):
    if not os.path.isdir(output_dir):
        os.makedirs(output_dir)

    report = {
        "tool": "WaybackMachine_ResearchTool",
        "tool_version": "0.1",
        "targets": [],
        "notes": [
            "A CDX snapshot record does not prove that archived content is complete or authentic.",
            "Review downloaded content and compare it with the specific dataset claim.",
            "No live archive result is implied until this script completes successfully online.",
        ],
    }

    for target in TARGETS:
        item = dict(target)
        item["snapshots"] = []
        item["lookup_error"] = None
        print("[LOOKUP] {0}: {1}".format(target["name"], target["url"]))

        try:
            snapshots = get_snapshots(target["url"], limit)
            print("  snapshots found: {0}".format(len(snapshots)))
            for snapshot in snapshots:
                metadata = snapshot_metadata(snapshot)
                metadata["download"] = None
                timestamp = safe_name(metadata.get("timestamp", "unknown"))
                filename = "{0}_{1}{2}".format(
                    safe_name(target["name"]), timestamp, _extension(snapshot)
                )

                if download:
                    destination = os.path.join(output_dir, filename)
                    try:
                        metadata["download"] = download_snapshot(snapshot, destination)
                        metadata["local_file"] = filename
                        print("  [SAVED] {0}".format(filename))
                    except Exception as exc:
                        metadata["download_error"] = "{0}: {1}".format(
                            type(exc).__name__, exc
                        )
                        print("  [DOWNLOAD ERROR] {0}".format(metadata["download_error"]))

                item["snapshots"].append(metadata)
                if pause > 0 and download:
                    time.sleep(pause)

        except Exception as exc:
            item["lookup_error"] = "{0}: {1}".format(type(exc).__name__, exc)
            print("  [LOOKUP ERROR] {0}".format(item["lookup_error"]))

        report["targets"].append(item)

    report_path = os.path.join(output_dir, "wayback_report.json")
    with open(report_path, "w", encoding="utf-8") as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    print("[REPORT] {0}".format(report_path))
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Research archived versions of the configured source URLs."
    )
    parser.add_argument("--output", default="wayback_results", help="output directory")
    parser.add_argument(
        "--max-snapshots", type=int, default=8,
        help="latest snapshots per URL; 0 means all returned snapshots",
    )
    parser.add_argument(
        "--pause", type=float, default=1.0,
        help="seconds to wait between snapshot downloads",
    )
    parser.add_argument(
        "--metadata-only", action="store_true",
        help="list snapshot metadata without downloading archived content",
    )
    args = parser.parse_args(argv)

    if args.max_snapshots < 0:
        parser.error("--max-snapshots must be zero or greater")
    if args.pause < 0:
        parser.error("--pause must be zero or greater")

    try:
        import requests  # noqa: F401
        import waybackpy  # noqa: F401
    except ImportError as exc:
        print(
            "Missing dependency ({0}). Install with: "
            "python -m pip install -r requirements.txt".format(exc),
            file=sys.stderr,
        )
        return 2

    run(
        args.output,
        limit=args.max_snapshots,
        pause=args.pause,
        download=not args.metadata_only,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
