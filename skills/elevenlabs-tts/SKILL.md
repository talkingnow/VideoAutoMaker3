---
name: elevenlabs-tts
description: "ElevenLabs API를 이용한 장면 단위 TTS 생성 스킬. narration-director 에이전트가 scene_NNN.wav를 개별 호출로 생성할 때 사용한다. character-level alignment timestamps 사이드카를 함께 산출하여 자막/싱크 활용 가능. .env의 ELEVENLABS_API_KEY/ELEVENLABS_VOICE_ID를 읽는다."
metadata:
  tags: tts, voice, elevenlabs, narration, video-automaker-v4
---

## When to use

`narration-director` 에이전트가 `plan.json`의 scene을 순회하며 장면 단위로 이 스킬을 호출한다.

- VideoAutoMaker v4는 ElevenLabs 전용 (MeloTTS 분기 삭제됨).
- 호출 단위는 **장면 1개당 1회** — 배치/세션 단위 호출 아님.
- 병렬 최대 5 (rate limit 준수, narration-director가 관리).

## Inputs

| 인자 | 필수 | 설명 |
|------|------|------|
| `--text` 또는 `--text-file` | ✅ | 정규화된 TTS 입력 텍스트 (한국어 약어/마크다운 사전 처리 완료 상태) |
| `--output` | 권장 | 기본 `./output/tts_{timestamp}.mp3`. v4에서는 `_workspace/05_audio/scene_NNN.wav` 권장 |
| `--voice_id` | — | `.env`의 `ELEVENLABS_VOICE_ID` 오버라이드 (기본 `ZJCNdZEjYwkOElxugmW2`) |
| `--model_id` | — | 기본 `eleven_multilingual_v2` (한국어 다국어 권장) |
| `--language_code` | — | `ko` / `en` (일부 모델만 지원) |
| `--stability` | — | 기본 0.5, mood별 0.50~0.60 (scene-planner의 voice_params) |
| `--similarity_boost` | — | 기본 0.75 |
| `--style` | — | 기본 0.0, v4 narration-director 기본값 0.30 |
| `--speed` | — | 기본 1.0, mood별 0.95~1.05 |
| `--no_timestamps` | — | 플래그. character alignment 사이드카 생략 |
| `--no-wav-convert` | — | 플래그. MP3→WAV 변환 스킵 (디버깅/단독 호출 용) |
| `--wav-rate` | — | WAV 샘플레이트 (기본 `44100`) |
| `--wav-channels` | — | WAV 채널 (기본 `1`, 내레이션용 mono) |

## How to run

### 장면 단위 WAV 생성 (v4 표준 — 스킬이 WAV 자동 변환)

```bash
python3 ~/.claude/skills/elevenlabs-tts/scripts/tts.py \
  --text "한국인의 87%가 이것을 모르고 있습니다." \
  --output _workspace/05_audio/scene_001.wav \
  --model_id eleven_multilingual_v2 \
  --stability 0.55 \
  --similarity_boost 0.75 \
  --style 0.30 \
  --speed 1.0 \
  --language_code ko
```

→ 산출물:
- `scene_001.wav` (44100 Hz, mono, pcm_s16le — 내부에서 ffmpeg 변환 완료)
- `scene_001.wav.timestamps.json` (character-level alignment 사이드카)

**스크립트 동작:**
1. ElevenLabs API가 MP3를 반환 → `{output}.mp3.tmp` 로 임시 저장
2. `ffmpeg -i tmp.mp3 -ar 44100 -ac 1 -c:a pcm_s16le {output}.wav` 호출
3. 변환 성공 시 임시 MP3 삭제, 실패 시 MP3 원본 유지 + stderr 에러 로그

**디버깅용 원본 MP3 유지:** `--no-wav-convert` 플래그로 MP3 원본 그대로 저장 (기존 동작).

### narration-director 연계

narration-director는 더 이상 별도 `ffmpeg` 호출로 WAV 변환을 수행하지 않는다. `--output *.wav` 만 지정하면 스킬이 완결.

## Output

| 파일 | 설명 |
|------|------|
| `{output}` | `.wav` 확장자 시 스킬이 ffmpeg로 변환한 WAV (44100/mono/pcm_s16le). `.mp3` 확장자 또는 `--no-wav-convert` 시 원본 MP3. |
| `{output}.timestamps.json` | character-level alignment — `--no_timestamps` 시 생략 |
| stdout | `OK {path} {bytes}` (성공) / `ERR {message}` + exit code ≠ 0 (실패) |

## v4 변경 (v3 대비)

- **제거:** MeloTTS 분기, 세션 배치 모드, `--stdin-loop` 호출 방식
- **유지:** character-level alignment 사이드카 (자막/싱크용)
- **유지:** `.env` 자동 로드 (`ELEVENLABS_API_KEY`, `ELEVENLABS_VOICE_ID`)
- **유지:** `tts.py` 스크립트 원본 (변경 없음)

## Notes

- ElevenLabs는 문자 수 과금. 장면당 평균 30~60자 → 10분 영상 ~100 장면 = 3,000~6,000 자.
- Rate limit: ElevenLabs 구독 플랜 기준 동시 요청 최대 **3개**. narration-director가 **최대 3 병렬**로 호출 관리. 429 수신 시 tts.py가 10→20→40초 지수 백오프로 최대 3회 자동 재시도.
- 정규화되지 않은 라틴 약어/마크다운은 환각 유발 (run2 실측). narration-director가 호출 전에 반드시 TTS 정규화 파이프라인 실행.
- iter 재사용 캐시 (`tts_text_md5 + voice_params_fingerprint`)는 narration-director 책임 — 스킬은 stateless.
- voice_id 기본값 `ZJCNdZEjYwkOElxugmW2`는 VideoAutoMaker 표준 한국어 음성.

## 의존성

- Python 3.8+ (stdlib만 사용, 외부 패키지 불필요)
- FFmpeg (narration-director가 WAV 변환 시 필요)
- `.env`에 `ELEVENLABS_API_KEY` (필수), `ELEVENLABS_VOICE_ID` (권장)
