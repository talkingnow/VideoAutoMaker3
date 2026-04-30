#!/usr/bin/env python3
"""Freesound text search + HQ preview download — stdlib only.

Docs: https://freesound.org/docs/api/
Search endpoint: GET https://freesound.org/apiv2/search/text/
Auth: Token {FREESOUND_API_KEY}
"""
from __future__ import annotations
import argparse, json, os, re, sys, urllib.parse, urllib.request, urllib.error
from pathlib import Path


def load_env(start: Path) -> dict:
    env: dict = {}
    cur = start.resolve()
    for _ in range(6):
        f = cur / ".env"
        if f.is_file():
            for line in f.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                env[k.strip()] = v.strip().strip('"').strip("'")
            break
        if cur.parent == cur:
            break
        cur = cur.parent
    for k, v in os.environ.items():
        env.setdefault(k, v)
    return env


def safe_filename(name: str, max_len: int = 40) -> str:
    name = re.sub(r'[^\w\s-]', '', name).strip()
    name = re.sub(r'[\s]+', '_', name)
    return name[:max_len]


def main() -> int:
    p = argparse.ArgumentParser(description="Freesound search + HQ preview download")
    p.add_argument("--query", required=True, help="Search query (English recommended)")
    p.add_argument("--output_dir", default="./output/freesound")
    p.add_argument("--count", type=int, default=5, help="Number of files to download (max 15)")
    p.add_argument("--type", default="any", choices=["music", "sfx", "any"],
                   help="music=30s+, sfx=0-10s, any=no filter")
    p.add_argument("--license", default="free", choices=["free", "cc0"],
                   help="free=CC0+Attribution, cc0=CC0 only")
    p.add_argument("--sort", default="score",
                   choices=["score", "downloads_desc", "rating_desc", "created_desc"])
    p.add_argument("--prefix", default="sound", help="Output filename prefix")
    args = p.parse_args()

    env = load_env(Path.cwd())
    api_key = env.get("FREESOUND_API_KEY")
    if not api_key:
        print("ERR FREESOUND_API_KEY not found in .env", file=sys.stderr)
        return 2

    out_dir = Path(args.output_dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    count = max(1, min(15, args.count))

    # 필터 구성
    filters = []
    if args.type == "music":
        filters.append("duration:[30 TO *]")
    elif args.type == "sfx":
        filters.append("duration:[0 TO 10]")

    if args.license == "cc0":
        filters.append('license:"Creative Commons 0"')
    else:  # free = CC0 + Attribution
        filters.append('(license:"Creative Commons 0" OR license:"Attribution")')

    params: dict = {
        "query": args.query,
        "fields": "id,name,duration,license,username,previews,tags,description,avg_rating,num_downloads,url",
        "sort": args.sort,
        "page_size": min(count * 2, 30),  # 다운로드 실패 대비 여유분
        "page": 1,
    }
    if filters:
        params["filter"] = " ".join(filters)

    search_url = "https://freesound.org/apiv2/search/text/?" + urllib.parse.urlencode(params)
    headers = {"Authorization": f"Token {api_key}"}

    req = urllib.request.Request(search_url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            body = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", "replace")[:500]
        print(f"ERR search HTTP {e.code}: {err_body}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"ERR search {type(e).__name__}: {e}", file=sys.stderr)
        return 1

    results = body.get("results") or []
    if not results:
        print(f"ERR no results for query: {args.query}", file=sys.stderr)
        return 1

    metadata = []
    written = 0
    rank = 1

    for hit in results:
        if written >= count:
            break

        previews = hit.get("previews") or {}
        preview_url = (
            previews.get("preview-hq-mp3")
            or previews.get("preview-lq-mp3")
        )
        if not preview_url:
            continue

        name_safe = safe_filename(hit.get("name", f"sound_{hit['id']}"))
        dest = out_dir / f"{args.prefix}_{rank:02d}_{name_safe}.mp3"

        try:
            dl_req = urllib.request.Request(preview_url, headers=headers)
            with urllib.request.urlopen(dl_req, timeout=120) as resp:
                data = resp.read()
        except Exception as e:
            print(f"ERR download id={hit['id']} {type(e).__name__}: {e}", file=sys.stderr)
            continue

        dest.write_bytes(data)
        metadata.append({
            "rank": rank,
            "file": str(dest),
            "id": hit.get("id"),
            "name": hit.get("name"),
            "duration": hit.get("duration"),
            "license": hit.get("license"),
            "username": hit.get("username"),
            "url": hit.get("url"),
            "avg_rating": hit.get("avg_rating"),
            "num_downloads": hit.get("num_downloads"),
            "tags": hit.get("tags"),
            "preview_url": preview_url,
        })
        print(f"OK {dest} {len(data)}")
        written += 1
        rank += 1

    (out_dir / "metadata.json").write_text(
        json.dumps(
            {
                "query": args.query,
                "type_filter": args.type,
                "license_filter": args.license,
                "total_results": body.get("count", 0),
                "downloaded": written,
                "hits": metadata,
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    if written == 0:
        print("ERR no downloads succeeded", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
