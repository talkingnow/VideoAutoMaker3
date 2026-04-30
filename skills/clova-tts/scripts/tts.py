#!/usr/bin/env python3
"""
CLOVA Voice API TTS 스크립트
VideoAutoMaker v3 — clova-narrator-v3 전용

Usage:
    python3 tts.py --text "안녕하세요." --output scene_001.wav --voice nara --speed 0
    python3 tts.py --text-file script.txt --output scene_001.wav
"""

import argparse
import json
import os
import subprocess
import sys
import time
import urllib.request
import urllib.error
from pathlib import Path


# ---------------------------------------------------------------------------
# .env 파싱 (dotenv 의존성 없이 직접 구현)
# ---------------------------------------------------------------------------

def load_dotenv(path: str = ".env") -> None:
    """현재 디렉토리 및 상위 디렉토리에서 .env 파일을 찾아 환경변수로 로드."""
    candidates = [
        Path(path),
        Path.cwd() / ".env",
        Path.home() / ".env",
    ]
    # 상위 디렉토리 탐색 (최대 5단계)
    d = Path.cwd()
    for _ in range(5):
        candidates.append(d / ".env")
        if d.parent == d:
            break
        d = d.parent

    for env_path in candidates:
        if env_path.exists():
            with open(env_path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith("#"):
                        continue
                    if "=" not in line:
                        continue
                    key, _, value = line.partition("=")
                    key = key.strip()
                    value = value.strip()
                    # 따옴표 제거
                    if len(value) >= 2 and value[0] in ('"', "'") and value[-1] == value[0]:
                        value = value[1:-1]
                    if key and key not in os.environ:
                        os.environ[key] = value
            break  # 첫 번째로 발견된 .env만 로드


# ---------------------------------------------------------------------------
# CLOVA Voice API 호출
# ---------------------------------------------------------------------------

CLOVA_TTS_PATH = "/tts/v1"


def call_clova_tts(
    text: str,
    speaker: str,
    speed: int,
    api_key: str,
    api_key_id: str,
    api_host: str,
) -> bytes:
    """
    CLOVA Voice API를 호출하여 오디오 바이너리를 반환한다.
    TPS 준수를 위해 호출 직전 100ms sleep.
    429 수신 시 200ms 대기 후 1회 재시도. 2회 연속 실패 시 예외 발생.
    """
    url = f"https://{api_host}{CLOVA_TPS_PATH}"

    payload = json.dumps({
        "speaker": speaker,
        "volume": 0,
        "speed": speed,
        "pitch": 0,
        "text": text,
        "format": "wav",
    }).encode("utf-8")

    headers = {
        "X-NCP-APIGW-API-KEY-ID": api_key_id,
        "X-NCP-APIGW-API-KEY": api_key,
        "Content-Type": "application/json",
    }

    req = urllib.request.Request(url, data=payload, headers=headers, method="POST")

    def _do_request() -> bytes:
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return resp.read()
        except urllib.error.HTTPError as e:
            raise e

    # 100ms 간격 강제 (TPS 준수)
    time.sleep(0.1)

    for attempt in range(2):
        try:
            data = _do_request()
            return data
        except urllib.error.HTTPError as e:
            if e.code == 429:
                if attempt == 0:
                    # 200ms 대기 후 1회 재시도
                    time.sleep(0.2)
                    continue
                else:
                    raise RuntimeError(f"CLOVA API 429 Too Many Requests (2회 연속 실패)") from e
            else:
                body = e.read().decode("utf-8", errors="replace")
                raise RuntimeError(f"CLOVA API HTTP {e.code}: {body}") from e
        except Exception as e:
            raise RuntimeError(f"CLOVA API 요청 실패: {e}") from e

    raise RuntimeError("CLOVA API 호출 실패: 재시도 한도 초과")


# ---------------------------------------------------------------------------
# WAV 변환 (fallback)
# ---------------------------------------------------------------------------

def convert_to_wav(src: Path, dst: Path) -> None:
    """ffmpeg를 사용하여 src → dst (44100Hz, mono, pcm_s16le) 변환."""
    cmd = [
        "ffmpeg", "-y",
        "-i", str(src),
        "-ar", "44100",
        "-ac", "1",
        "-c:a", "pcm_s16le",
        str(dst),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(f"ffmpeg 변환 실패:\n{result.stderr}")


def is_wav(data: bytes) -> bool:
    """바이너리 데이터가 WAV 포맷인지 확인 (RIFF 헤더 검사)."""
    return data[:4] == b"RIFF" and data[8:12] == b"WAVE"


# ---------------------------------------------------------------------------
# 메인
# ---------------------------------------------------------------------------

# 오타 수정 (전역에서 사용되므로 교정)
CLOVA_TPS_PATH = "/tts/v1"


def main() -> int:
    load_dotenv()

    parser = argparse.ArgumentParser(description="CLOVA Voice API TTS 스크립트")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--text", type=str, help="TTS 입력 텍스트")
    group.add_argument("--text-file", type=str, help="TTS 입력 텍스트 파일 경로")
    parser.add_argument(
        "--output", type=str, default=None,
        help="출력 WAV 파일 경로 (기본: ./output/tts_{timestamp}.wav)",
    )
    parser.add_argument(
        "--voice", type=str,
        default=os.environ.get("CLOVA_VOICE_ID", "nara"),
        help="화자 ID (기본: env CLOVA_VOICE_ID or 'nara')",
    )
    parser.add_argument(
        "--speed", type=int, default=0,
        help="발화 속도 (-5~5, 0=기본)",
    )
    args = parser.parse_args()

    # 텍스트 로드
    if args.text:
        text = args.text
    else:
        try:
            text = Path(args.text_file).read_text(encoding="utf-8").strip()
        except Exception as e:
            print(f"ERR 텍스트 파일 읽기 실패: {e}", file=sys.stderr)
            return 1

    if not text:
        print("ERR 빈 텍스트", file=sys.stderr)
        return 1

    # 환경변수 확인
    api_key = os.environ.get("CLOVA_API_KEY", "")
    api_key_id = os.environ.get("CLOVA_API_KEY_ID", "")
    api_host = os.environ.get("CLOVA_API_HOST", "clovavoice.apigw.ntruss.com")

    if not api_key:
        print("ERR CLOVA_API_KEY 환경변수가 설정되지 않았습니다. .env 파일을 확인하세요.", file=sys.stderr)
        return 1
    if not api_key_id:
        print("ERR CLOVA_API_KEY_ID 환경변수가 설정되지 않았습니다. .env 파일을 확인하세요.", file=sys.stderr)
        return 1

    # 출력 경로 결정
    if args.output:
        output_path = Path(args.output)
    else:
        ts = int(time.time())
        output_path = Path(f"./output/tts_{ts}.wav")

    output_path.parent.mkdir(parents=True, exist_ok=True)

    # CLOVA API 호출
    try:
        audio_data = call_clova_tts(
            text=text,
            speaker=args.voice,
            speed=args.speed,
            api_key=api_key,
            api_key_id=api_key_id,
            api_host=api_host,
        )
    except RuntimeError as e:
        print(f"ERR {e}", file=sys.stderr)
        return 1

    if not audio_data:
        print("ERR API 응답이 비어 있습니다.", file=sys.stderr)
        return 1

    # WAV 직접 저장 또는 ffmpeg 변환
    if is_wav(audio_data):
        # CLOVA가 WAV를 직접 반환한 경우 — 그대로 저장
        output_path.write_bytes(audio_data)
    else:
        # MP3 등 다른 포맷 반환 시 ffmpeg로 변환 (fallback)
        tmp_path = output_path.with_suffix(".tmp.audio")
        try:
            tmp_path.write_bytes(audio_data)
            try:
                convert_to_wav(tmp_path, output_path)
            except RuntimeError as e:
                print(f"ERR ffmpeg 변환 실패: {e}", file=sys.stderr)
                return 1
        finally:
            if tmp_path.exists():
                tmp_path.unlink()

    file_size = output_path.stat().st_size
    print(f"OK {output_path} {file_size}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
