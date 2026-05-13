#!/usr/bin/env python3
"""Decodo Scraper OpenClaw Skill: scrape a URL (universal target, html)."""

import argparse
import hashlib
import json
import os
import re
import sys
from urllib.parse import urlparse

import requests
from dotenv import load_dotenv

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.normpath(os.path.join(SCRIPT_DIR, ".."))
RESULTS_DIR = os.path.join(REPO_ROOT, "results")

load_dotenv(os.path.join(REPO_ROOT, ".env"))

SCRAPE_URL = "https://scraper-api.decodo.com/v2/scrape"


def _first_result_content(data):
    """Get results[0].content from API response, or None if missing."""
    results = data.get("results") or []
    if not results or not isinstance(results[0], dict):
        return None
    return results[0].get("content")


def _err(msg, hint=None):
    obj = {"error": msg}
    if hint:
        obj["hint"] = hint
    print(json.dumps(obj), file=sys.stderr)


def _filename_for_url(url):
    parsed = urlparse(url)
    host = parsed.netloc.replace(":", "_") or "page"
    host = re.sub(r"[^\w\-.]+", "_", host).strip("._") or "page"
    host = host[:80]
    digest = hashlib.sha256(url.encode("utf-8")).hexdigest()[:12]
    return f"{host}_{digest}.html"


def scrape(url):
    token = os.environ.get("DECODO_AUTH_TOKEN")
    if not token:
        _err("Set DECODO_AUTH_TOKEN.")
        sys.exit(1)

    headers = {"Content-Type": "application/json", "Authorization": f"Basic {token}", "x-integration": "openclaw"}
    payload = {"target": "universal", "url": url, "html": True}

    try:
        resp = requests.post(SCRAPE_URL, json=payload, headers=headers, timeout=120)
        resp.raise_for_status()
    except requests.RequestException as e:
        status_code = e.response.status_code if e.response is not None else None
        print(json.dumps({"error": str(e), "status_code": status_code}), file=sys.stderr)
        sys.exit(1)

    try:
        data = resp.json()
    except json.JSONDecodeError:
        _err("Invalid JSON in response")
        sys.exit(1)

    content = _first_result_content(data)
    if content is None:
        _err("Empty or unexpected response structure")
        print(resp.text)
        sys.exit(1)

    os.makedirs(RESULTS_DIR, exist_ok=True)
    filename = _filename_for_url(url)
    out_path = os.path.join(RESULTS_DIR, filename)
    if isinstance(content, str):
        with open(out_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(content)
        
        # Extract products and save as JSON
        products = extract_products(content)
        json_filename = filename.replace(".html", "_products.json")
        json_path = os.path.join(RESULTS_DIR, json_filename)
        with open(json_path, "w", encoding="utf-8", newline="\n") as f:
            json.dump({"url": url, "product_count": len(products), "products": products}, f, ensure_ascii=False, indent=2)
    else:
        out_path = os.path.join(RESULTS_DIR, filename.replace(".html", ".json"))
        with open(out_path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(content, f, ensure_ascii=False, indent=2)

    rel = os.path.relpath(out_path, REPO_ROOT)
    summary = {
        "url": url,
        "path": rel,
        "absolute_path": out_path,
        "bytes": os.path.getsize(out_path),
    }
    print(json.dumps(summary, ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser(description="Decodo Scraper: scrape a URL as html (universal).")
    parser.add_argument("--url", required=True, help="Page URL to scrape.")
    args = parser.parse_args()
    scrape(args.url)


if __name__ == "__main__":
    main()
