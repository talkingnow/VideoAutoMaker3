#!/usr/bin/env python3
"""ElevenLabs TTS (with timestamps) — stdlib only.

Reads .env, POSTs text to /v1/text-to-speech/{voice_id}/with-timestamps,
decodes the base64 audio to MP3, and writes character-level alignment to
`<output>.timestamps.json` as a sidecar for subtitle / lip-sync alignment.

v4 변경:
  - `--output *.wav` 지정 시 내부에서 ffmpeg로 MP3→WAV (44100 Hz, mono, pcm_s16le) 변환.
  - `--no-wav-convert` 플래그로 변환 스킵 (MP3 원본 유지).
  - timestamps 사이드카는 최종 출력 경로 기준 (`{output}.timestamps.json`).

Docs: https://elevenlabs.io/docs/api-reference/text-to-speech/convert-with-timestamps
"""
from __future__ import annotations
import argparse, base64, json, os, subprocess, sys, time, urllib.request, urllib.error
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


def convert_mp3_to_wav(mp3_path: Path, wav_path: Path, rate: int, channels: int) -> bool:
    """ffmpeg로 MP3 → WAV 변환. 성공 시 True, mp3 원본 삭제."""
    try:
        subprocess.check_call(
            [
                "ffmpeg", "-v", "error", "-y",
                "-i", str(mp3_path),
                "-ar", str(rate),
                "-ac", str(channels),
                "-c:a", "pcm_s16le",
                str(wav_path),
            ],
            timeout=120,
        )
    except FileNotFoundError:
        print("ERR ffmpeg not found; keeping MP3 output", file=sys.stderr)
        return False
    except subprocess.CalledProcessError as e:
        print(f"ERR ffmpeg mp3→wav failed rc={e.returncode}", file=sys.stderr)
        return False
    except subprocess.TimeoutExpired:
        print("ERR ffmpeg mp3→wav timed out", file=sys.stderr)
        return False
    if not wav_path.exists():
        print(f"ERR wav not produced: {wav_path}", file=sys.stderr)
        return False
    try:
        mp3_path.unlink()
    except Exception:
        pass
    return True


def main() -> int:
    p = argparse.ArgumentParser()
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--text")
    g.add_argument("--text-file")
    p.add_argument("--output", default=None)
    p.add_argument("--voice_id", default=None)
    p.add_argument("--model_id", default="eleven_multilingual_v2")
    p.add_argument("--language_code", default=None,
                   help="ISO language code (e.g. 'ko', 'en'). Only supported by some models (Turbo v2.5, Flash v2.5).")
    p.add_argument("--stability", type=float, default=0.5)
    p.add_argument("--similarity_boost", type=float, default=0.75)
    p.add_argument("--style", type=float, default=0.0)
    p.add_argument("--speed", type=float, default=1.0)
    p.add_argument("--use_speaker_boost", action="store_true")
    p.add_argument("--seed", type=int, default=None)
    p.add_argument("--apply_text_normalization", default="auto",
                   choices=["auto", "on", "off"])
    p.add_argument("--no_timestamps", action="store_true",
                   help="Use the plain /v1/text-to-speech/{voice_id} endpoint; skip alignment sidecar.")
    p.add_argument("--no-wav-convert", dest="no_wav_convert", action="store_true",
                   help="Skip MP3→WAV conversion even if --output ends with .wav")
    p.add_argument("--wav-rate", dest="wav_rate", type=int, default=44100,
                   help="WAV sample rate for ffmpeg conversion (default 44100)")
    p.add_argument("--wav-channels", dest="wav_channels", type=int, default=1,
                   help="WAV channel count for ffmpeg conversion (default 1 = mono)")
    args = p.parse_args()

    env = load_env(Path.cwd())
    api_key = env.get("ELEVENLABS_API_KEY")
    if not api_key:
        print("ERR ELEVENLABS_API_KEY not found in .env", file=sys.stderr)
        return 2
    voice_id = args.voice_id or env.get("ELEVENLABS_VOICE_ID") or "EXAVITQu4vr4xnSDxMaL"

    if args.text_file:
        text = Path(args.text_file).read_text(encoding="utf-8")
    else:
        text = args.text
    text = text.strip()
    if not text:
        print("ERR empty text", file=sys.stderr)
        return 2

    output = args.output or f"./output/tts_{int(time.time())}.mp3"
    final_path = Path(output).expanduser().resolve()
    final_path.parent.mkdir(parents=True, exist_ok=True)

    # WAV 변환 여부 판정
    wants_wav = final_path.suffix.lower() == ".wav" and not args.no_wav_convert
    if wants_wav:
        # 최종 WAV 경로 옆에 임시 MP3 생성
        mp3_tmp = final_path.with_suffix(".mp3.tmp")
    else:
        mp3_tmp = final_path  # 원본 그대로 저장

    payload: dict = {
        "text": text,
        "model_id": args.model_id,
        "voice_settings": {
            "stability": args.stability,
            "similarity_boost": args.similarity_boost,
            "style": args.style,
            "use_speaker_boost": args.use_speaker_boost,
            "speed": args.speed,
        },
        "apply_text_normalization": args.apply_text_normalization,
    }
    if args.language_code:
        payload["language_code"] = args.language_code
    if args.seed is not None:
        payload["seed"] = args.seed

    if args.no_timestamps:
        url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
        accept = "audio/mpeg"
    else:
        url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}/with-timestamps"
        accept = "application/json"

    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "xi-api-key": api_key,
            "Content-Type": "application/json",
            "Accept": accept,
        },
        method="POST",
    )
    MAX_RETRIES = 3
    raw = None
    for attempt in range(MAX_RETRIES + 1):
        try:
            with urllib.request.urlopen(req, timeout=180) as resp:
                raw = resp.read()
            break
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "replace")
            if e.code == 429 and attempt < MAX_RETRIES:
                wait = 10 * (2 ** attempt)  # 10s, 20s, 40s
                print(f"WARN 429 rate limit, retry {attempt + 1}/{MAX_RETRIES} in {wait}s", file=sys.stderr)
                time.sleep(wait)
                continue
            print(f"ERR HTTP {e.code}: {body[:800]}", file=sys.stderr)
            return 1
        except Exception as e:
            print(f"ERR {type(e).__name__}: {e}", file=sys.stderr)
            return 1
    if raw is None:
        print("ERR no response after retries", file=sys.stderr)
        return 1

    # --- 오디오 바이트 획득 (plain vs with-timestamps) ---
    if args.no_timestamps:
        audio = raw
        alignment = None
    else:
        try:
            body = json.loads(raw.decode("utf-8"))
        except Exception as e:
            print(f"ERR response not JSON: {e}", file=sys.stderr)
            return 1
        b64 = body.get("audio_base64")
        if not b64:
            print(f"ERR no audio_base64 in response: {json.dumps(body)[:500]}", file=sys.stderr)
            return 1
        audio = base64.b64decode(b64)
        alignment = {
            "alignment": body.get("alignment"),
            "normalized_alignment": body.get("normalized_alignment"),
        }

    # --- MP3 바이트 저장 ---
    mp3_tmp.write_bytes(audio)

    # --- WAV 변환 (요청 시) ---
    if wants_wav:
        ok = convert_mp3_to_wav(mp3_tmp, final_path, args.wav_rate, args.wav_channels)
        if not ok:
            # 변환 실패 — MP3 원본을 최종 경로로 대체 저장 (보존)
            fallback_mp3 = final_path.with_suffix(".mp3")
            try:
                if mp3_tmp.exists():
                    mp3_tmp.rename(fallback_mp3)
                    print(
                        f"WARN wav conversion failed; kept MP3 at {fallback_mp3}",
                        file=sys.stderr,
                    )
                    final_path = fallback_mp3
                else:
                    return 1
            except Exception as e:
                print(f"ERR fallback mp3 rename: {e}", file=sys.stderr)
                return 1

    # --- timestamps 사이드카 ---
    if alignment is not None:
        sidecar = final_path.with_suffix(final_path.suffix + ".timestamps.json")
        sidecar.write_text(
            json.dumps(alignment, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        print(f"OK {final_path} {final_path.stat().st_size}")
        print(f"OK {sidecar} {sidecar.stat().st_size}")
    else:
        print(f"OK {final_path} {final_path.stat().st_size}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
