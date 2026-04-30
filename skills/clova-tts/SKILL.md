---
name: clova-tts
description: "네이버 클라우드 CLOVA Voice API를 이용한 장면 단위 TTS 생성 스킬. clova-narrator-v3 에이전트가 scene_NNN.wav를 개별 호출로 생성할 때 사용한다. 타임스탬프 사이드카는 CLOVA API 미지원으로 생략. .env의 CLOVA_API_KEY/CLOVA_API_HOST/CLOVA_VOICE_ID를 읽는다."
metadata:
  tags: tts, voice, clova, naver, narration, video-automaker-v3
---

## When to use

`clova-narrator-v3` 에이전트가 `narration_script.md`의 scene을 순회하며 장면 단위로 이 스킬을 호출한다.

- VideoAutoMaker v3는 CLOVA Voice API 전용.
- 호출 단위는 **장면 1개당 1회** — 배치 호출 아님.
- **TPS 제한: 최대 10 TPS.** 요청 간 100ms 간격 필수. clova-narrator-v3가 배치(10개) 단위로 관리.

## Inputs

| 인자 | 필수 | 설명 |
|------|------|------|
| `--text` 또는 `--text-file` | ✅ | TTS 입력 텍스트 (한국어) |
| `--output` | 권장 | 기본 `./output/tts_{timestamp}.wav`. v3에서는 `_workspace/03_audio/scene_NNN.wav` 권장 |
| `--voice` | — | `.env`의 `CLOVA_VOICE_ID` 오버라이드 (기본 `nara`) |
| `--speed` | — | 발화 속도. -5~5, 0=기본 |

## How to run

### 장면 단위 WAV 생성 (v3 표준)

```bash
python3 ~/.claude/skills/clova-tts/scripts/tts.py \
  --text "안녕하세요. 오늘 소개드릴 내용은..." \
  --output _workspace/03_audio/scene_001.wav \
  --voice nara \
  --speed 0
```

→ 산출물:
- `scene_001.wav` (44100 Hz, mono, pcm_s16le)

**스크립트 동작:**
1. CLOVA Voice API가 WAV(또는 MP3)를 반환
2. `format: "wav"` 직접 지원 → 원칙적으로 변환 불필요
3. 반환 포맷이 WAV가 아닌 경우 fallback: `ffmpeg -i {tmp} -ar 44100 -ac 1 -c:a pcm_s16le {output}` 호출
4. 요청 전 `time.sleep(0.1)` 강제 (100ms 간격)

### TPS 제어 (clova-narrator-v3 책임)

- 10개씩 배치 처리, 배치 사이 1초 대기
- 개별 스크립트는 요청 직전 100ms sleep 적용
- 429 수신 시 200ms 대기 후 1회 재시도 → 2회 연속 실패 시 exit code 1

## Output

| 파일 | 설명 |
|------|------|
| `{output}` | WAV (44100Hz, mono, pcm_s16le). CLOVA가 WAV 직접 반환 시 변환 없음, MP3 반환 시 ffmpeg 변환. |
| stdout | `OK {path} {bytes}` (성공) |
| stderr | `ERR {message}` + exit code 1 (실패) |

> 타임스탬프 사이드카 (`.timestamps.json`)는 CLOVA API 미지원으로 생략.

## CLOVA Voice API 스펙

- **엔드포인트:** `POST https://{CLOVA_API_HOST}/tts/v1`
- **헤더:**
  - `X-NCP-APIGW-API-KEY-ID`: 네이버 클라우드 Access Key ID
  - `X-NCP-APIGW-API-KEY`: CLOVA API Key
  - `Content-Type: application/json`
- **바디:**
  ```json
  {
    "speaker": "nara",
    "volume": 0,
    "speed": 0,
    "pitch": 0,
    "text": "...",
    "format": "wav"
  }
  ```
- **응답:** WAV 바이너리 (또는 MP3 바이너리, format 지정에 따름)

## 환경변수 (.env)

| 변수 | 필수 | 기본값 | 설명 |
|------|------|--------|------|
| `CLOVA_API_KEY` | ✅ | — | X-NCP-APIGW-API-KEY 헤더값 |
| `CLOVA_API_KEY_ID` | ✅ | — | X-NCP-APIGW-API-KEY-ID 헤더값 (Access Key ID) |
| `CLOVA_API_HOST` | — | `clovavoice.apigw.ntruss.com` | API 호스트 |
| `CLOVA_VOICE_ID` | — | `nara` | 기본 화자 ID |

## 사용 가능 화자 (주요)

| ID | 성별 | 언어 | 특징 |
|----|------|------|------|
| `nara` | 여 | 한국어 | 표준 내레이션 (기본값) |
| `nminsang` | 남 | 한국어 | 안정적 남성 내레이션 |
| `njiyeon` | 여 | 한국어 | 자연스러운 여성 음성 |
| `nara_call` | 여 | 한국어 | 콜센터 스타일 |

## Rate Limit 처리

- 요청 직전 `time.sleep(0.1)` (100ms 간격 강제)
- 429 수신 시 `time.sleep(0.2)` 후 1회 재시도
- 2회 연속 실패(429 포함) → `ERR` 출력 + exit code 1
- 클라이언트(clova-narrator-v3)가 배치(10개)와 배치 사이 1초 대기 추가 적용

## 의존성

- Python 3.8+ (stdlib만 사용, 외부 패키지 불필요)
- FFmpeg (MP3 fallback 변환 시 필요)
- `.env`에 `CLOVA_API_KEY`, `CLOVA_API_KEY_ID` (필수), `CLOVA_VOICE_ID` (권장)
