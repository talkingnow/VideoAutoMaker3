#!/usr/bin/env python3
"""
gemini-generate — Google Gemini API 이미지/영상 생성 스크립트
VideoAutoMaker v3 gemini-generate 스킬

성공: stdout  OK {path}
실패: stderr  ERR {message}  +  exit 1
"""

import argparse
import base64
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path


# ---------------------------------------------------------------------------
# .env 파서
# ---------------------------------------------------------------------------

def load_env(env_path: str = ".env") -> None:
    """프로젝트 루트 .env를 파싱해 os.environ에 주입."""
    candidates = [
        Path(env_path),
        Path.cwd() / ".env",
        Path(__file__).parents[4] / ".env",   # skills/gemini-generate/scripts/ → 프로젝트 루트
    ]
    for p in candidates:
        if p.exists():
            with open(p, encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith("#") or "=" not in line:
                        continue
                    key, _, val = line.partition("=")
                    key = key.strip()
                    val = val.strip().strip('"').strip("'")
                    if key and key not in os.environ:
                        os.environ[key] = val
            break


# ---------------------------------------------------------------------------
# HTTP 헬퍼
# ---------------------------------------------------------------------------

BASE_URL = "https://generativelanguage.googleapis.com/v1beta"


def api_post(path: str, payload: dict, api_key: str) -> dict:
    url = f"{BASE_URL}/{path}?key={api_key}"
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


def api_get(path: str, api_key: str) -> dict:
    url = f"{BASE_URL}/{path}?key={api_key}"
    req = urllib.request.Request(url, method="GET")
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


def http_download(url: str, dest: Path) -> None:
    req = urllib.request.Request(url)
    with urllib.request.urlopen(req, timeout=120) as resp:
        dest.write_bytes(resp.read())


# ---------------------------------------------------------------------------
# 이미지 생성
# ---------------------------------------------------------------------------

def generate_image(prompt: str, negative: str, output: Path, api_key: str) -> str:
    """Gemini 2.0 Flash image generation → PNG 저장. 반환값: 절대경로 문자열."""
    full_prompt = prompt
    if negative:
        full_prompt += f"\n\nAvoid: {negative}"

    payload = {
        "contents": [{"parts": [{"text": full_prompt}]}],
        "generationConfig": {"responseModalities": ["TEXT", "IMAGE"]},
    }

    resp = api_post(
        "models/gemini-2.0-flash-preview-image-generation:generateContent",
        payload,
        api_key,
    )

    # base64 PNG 추출
    parts = resp.get("candidates", [{}])[0].get("content", {}).get("parts", [])
    image_data: str | None = None
    for part in parts:
        if "inlineData" in part:
            image_data = part["inlineData"].get("data")
            break

    if not image_data:
        raise RuntimeError(f"응답에 이미지 데이터 없음: {json.dumps(resp)[:200]}")

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(base64.b64decode(image_data))
    return str(output.resolve())


# ---------------------------------------------------------------------------
# 영상 생성
# ---------------------------------------------------------------------------

POLL_INTERVAL = 10   # 초
MAX_WAIT = 600        # 10분


def generate_video(prompt: str, output: Path, duration: int, api_key: str) -> str:
    """Veo 2 비동기 영상 생성 → MP4 저장. 반환값: 절대경로 문자열."""
    payload = {
        "instances": [{"prompt": prompt}],
        "parameters": {
            "durationSeconds": duration,
            "aspectRatio": "16:9",
        },
    }

    # 작업 시작
    resp = api_post("models/veo-002:predictLongRunning", payload, api_key)
    op_name = resp.get("name")
    if not op_name:
        raise RuntimeError(f"Operation name 없음: {json.dumps(resp)[:200]}")

    print(f"[gemini-generate] 영상 작업 시작: {op_name}", file=sys.stderr)

    # 폴링
    elapsed = 0
    while elapsed < MAX_WAIT:
        time.sleep(POLL_INTERVAL)
        elapsed += POLL_INTERVAL

        status = api_get(op_name, api_key)
        done = status.get("done", False)
        print(
            f"[gemini-generate] 폴링 {elapsed}s — done={done}",
            file=sys.stderr,
        )

        if done:
            error = status.get("error")
            if error:
                raise RuntimeError(f"Veo 2 오류: {error}")

            videos = (
                status.get("response", {})
                .get("videos", [])
            )
            if not videos:
                raise RuntimeError(f"완료됐지만 videos 없음: {json.dumps(status)[:300]}")

            video_uri = videos[0].get("uri")
            if not video_uri:
                # base64 인코딩된 경우
                video_b64 = videos[0].get("video", {}).get("data")
                if video_b64:
                    output.parent.mkdir(parents=True, exist_ok=True)
                    output.write_bytes(base64.b64decode(video_b64))
                    return str(output.resolve())
                raise RuntimeError("uri 및 인라인 데이터 모두 없음")

            output.parent.mkdir(parents=True, exist_ok=True)
            http_download(video_uri, output)
            return str(output.resolve())

    raise RuntimeError(f"타임아웃: {MAX_WAIT}초 내 완료되지 않음")


# ---------------------------------------------------------------------------
# 재시도 래퍼
# ---------------------------------------------------------------------------

def simplify_prompt(prompt: str) -> str:
    """재시도용: 첫 100자만 사용."""
    return prompt[:100].rstrip()


def run_with_retry(fn, *args, **kwargs):
    """fn을 1회 실행, 실패 시 프롬프트 단순화 후 1회 재시도."""
    try:
        return fn(*args, **kwargs)
    except Exception as e:
        print(f"[gemini-generate] 첫 시도 실패: {e} — 재시도 중...", file=sys.stderr)
        # prompt 인수 단순화
        if "prompt" in kwargs:
            kwargs["prompt"] = simplify_prompt(kwargs["prompt"])
        elif len(args) >= 1:
            args = (simplify_prompt(args[0]),) + args[1:]
        return fn(*args, **kwargs)


# ---------------------------------------------------------------------------
# 메인
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(description="Gemini 이미지/영상 생성")
    parser.add_argument("--type", choices=["image", "video"], required=True)
    parser.add_argument("--prompt", required=True)
    parser.add_argument("--negative", default="")
    parser.add_argument("--output", required=True)
    parser.add_argument("--duration", type=int, default=5)
    args = parser.parse_args()

    load_env()

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        print("ERR GEMINI_API_KEY not set", file=sys.stderr)
        sys.exit(1)

    output = Path(args.output)

    try:
        if args.type == "image":
            result = run_with_retry(
                generate_image,
                prompt=args.prompt,
                negative=args.negative,
                output=output,
                api_key=api_key,
            )
        else:
            result = run_with_retry(
                generate_video,
                prompt=args.prompt,
                output=output,
                duration=args.duration,
                api_key=api_key,
            )
        print(f"OK {result}")
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")[:300]
        print(f"ERR HTTP {e.code}: {body}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"ERR {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
