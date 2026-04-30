#!/usr/bin/env python3
"""
Pixabay image/video search and download script.
Usage: search.py --query "..." --type image|video --output_dir DIR --count N --prefix PREFIX
"""

import argparse
import json
import os
import sys
from pathlib import Path
from urllib.request import urlopen, urlretrieve
from urllib.parse import urlencode
from urllib.error import URLError, HTTPError


def load_env(start_dir: Path) -> dict:
    """Walk up directory tree looking for .env file, parse key=value pairs."""
    env = {}
    current = start_dir.resolve()
    for _ in range(10):  # max 10 levels up
        env_file = current / ".env"
        if env_file.exists():
            with open(env_file, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith("#") or "=" not in line:
                        continue
                    key, _, value = line.partition("=")
                    key = key.strip()
                    value = value.strip().strip('"').strip("'")
                    env[key] = value
            break
        parent = current.parent
        if parent == current:
            break
        current = parent
    return env


def get_api_key(env: dict) -> str:
    """Get Pixabay API key from env dict or environment variables."""
    key = env.get("PIXABAY_API_KEY") or os.environ.get("PIXABAY_API_KEY", "")
    if not key:
        print("ERROR: PIXABAY_API_KEY not found in .env or environment", file=sys.stderr)
        sys.exit(1)
    return key


def search_images(api_key: str, query: str, per_page: int) -> list:
    """Search Pixabay images API, return list of hit dicts."""
    params = urlencode({
        "key": api_key,
        "q": query,
        "image_type": "photo",
        "per_page": min(per_page, 20),
        "safesearch": "true",
    })
    url = f"https://pixabay.com/api/?{params}"
    try:
        with urlopen(url, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return data.get("hits", [])
    except (URLError, HTTPError, json.JSONDecodeError) as e:
        print(f"ERROR: Image API request failed: {e}", file=sys.stderr)
        return []


def search_videos(api_key: str, query: str, per_page: int) -> list:
    """Search Pixabay videos API, return list of hit dicts."""
    params = urlencode({
        "key": api_key,
        "q": query,
        "per_page": min(per_page, 20),
        "safesearch": "true",
    })
    url = f"https://pixabay.com/api/videos/?{params}"
    try:
        with urlopen(url, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return data.get("hits", [])
    except (URLError, HTTPError, json.JSONDecodeError) as e:
        print(f"ERROR: Video API request failed: {e}", file=sys.stderr)
        return []


def download_file(url: str, dest: Path) -> bool:
    """Download a file from url to dest path. Returns True on success."""
    try:
        dest.parent.mkdir(parents=True, exist_ok=True)
        urlretrieve(url, str(dest))
        return True
    except (URLError, HTTPError, OSError) as e:
        print(f"ERROR: Failed to download {url} -> {dest}: {e}", file=sys.stderr)
        return False


def append_to_list_md(list_md_path: Path, rows: list):
    """Append rows to pixabay_list.md. Creates header if file doesn't exist."""
    header = "| Prefix | Type | Filename | Pixabay ID | Tags |\n|--------|------|----------|------------|------|\n"
    needs_header = not list_md_path.exists() or list_md_path.stat().st_size == 0
    with open(list_md_path, "a", encoding="utf-8") as f:
        if needs_header:
            f.write(header)
        for row in rows:
            f.write(row + "\n")


def main():
    parser = argparse.ArgumentParser(description="Pixabay image/video search and download")
    parser.add_argument("--query", required=True, help="Search query (English)")
    parser.add_argument("--type", dest="media_type", choices=["image", "video"], default="image",
                        help="Media type to search (default: image)")
    parser.add_argument("--output_dir", required=True, help="Output directory for downloaded files")
    parser.add_argument("--count", type=int, default=5, help="Max number of files to download (default: 5)")
    parser.add_argument("--prefix", default="px", help="Filename prefix (default: px)")
    args = parser.parse_args()

    # Load env
    cwd = Path(os.getcwd())
    env = load_env(cwd)
    api_key = get_api_key(env)

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    list_md_path = output_dir / "pixabay_list.md"
    downloaded_paths = []
    md_rows = []

    if args.media_type == "image":
        hits = search_images(api_key, args.query, args.count)
        hits = hits[:args.count]

        for n, hit in enumerate(hits, start=1):
            file_url = hit.get("largeImageURL") or hit.get("webformatURL", "")
            if not file_url:
                print(f"WARN: No image URL for hit {n}", file=sys.stderr)
                continue

            pixabay_id = str(hit.get("id", "unknown"))
            tags = hit.get("tags", "")
            filename = f"{args.prefix}_img_{n}.jpg"
            dest = output_dir / filename

            success = download_file(file_url, dest)
            if success:
                downloaded_paths.append(str(dest))
                md_rows.append(f"| {args.prefix} | image | {filename} | {pixabay_id} | {tags} |")

    else:  # video
        hits = search_videos(api_key, args.query, args.count)
        hits = hits[:args.count]

        for n, hit in enumerate(hits, start=1):
            videos_field = hit.get("videos", {})
            medium = videos_field.get("medium", {})
            file_url = medium.get("url", "")
            if not file_url:
                # fallback: try large, then small, then tiny
                for quality in ("large", "small", "tiny"):
                    file_url = videos_field.get(quality, {}).get("url", "")
                    if file_url:
                        break
            if not file_url:
                print(f"WARN: No video URL for hit {n}", file=sys.stderr)
                continue

            pixabay_id = str(hit.get("id", "unknown"))
            tags = hit.get("tags", "")
            filename = f"{args.prefix}_vid_{n}.mp4"
            dest = output_dir / filename

            success = download_file(file_url, dest)
            if success:
                downloaded_paths.append(str(dest))
                md_rows.append(f"| {args.prefix} | video | {filename} | {pixabay_id} | {tags} |")

    # Write list md
    if md_rows:
        append_to_list_md(list_md_path, md_rows)

    # Print downloaded paths to stdout
    for path in downloaded_paths:
        print(path)

    if not downloaded_paths:
        print(f"WARN: No files downloaded for query='{args.query}' type={args.media_type}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
