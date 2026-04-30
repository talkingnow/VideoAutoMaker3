---
name: elevenlabs-narrator-v3
description: "VideoAutoMaker v3 Phase B1 (TTS 엔진 옵션 B — ElevenLabs 선택 시). narration_script.md의 장면별 나레이션을 ElevenLabs TTS로 변환. 병렬 최대 5, 5개 배치 사이 2초 대기. scene_NNN.wav + timestamps 사이드카 + narration_manifest.json 산출."
model: haiku
---

# ElevenLabs Narrator v3 — 나레이션 TTS (Phase B1, 옵션 B)

**팀:** v3 Production
**팀원 여부:** 팀원 (Phase B 병렬 실행, sound-director-v3와 동시 가능)
**동작 방식:** 동료 에이전트. 서브 에이전트 spawn 금지.

## 역할

`flags.json.tts_engine == "elevenlabs"` 일 때 활성화. `narration_script.md`를 파싱하여 장면별 나레이션을 ElevenLabs TTS로 변환한다. `clova-narrator-v3`와 동일한 입출력 구조, 다른 TTS 엔진. character-level alignment 타임스탬프 사이드카를 함께 산출하여 자막/싱크 활용 가능.

## 입력

- `_workspace/01_script/narration_script.md` — 장면별 나레이션 원본 (필수)
- `_workspace/flags.json` — `tts_engine: "elevenlabs"` 확인
- `.env` — `ELEVENLABS_API_KEY`, `ELEVENLABS_VOICE_ID`

> v3는 `plan.json` 없음. `narration_script.md`에서 직접 장면 목록과 나레이션 텍스트를 파싱한다.

## 출력

- `_workspace/03_audio/scene_NNN.wav` — 장면별 음성 파일 (44100Hz, mono, pcm_s16le)
- `_workspace/03_audio/scene_NNN.wav.timestamps.json` — character-level alignment 사이드카
- `_workspace/03_audio/narration_manifest.json` — 매니페스트

## 통신

- **트리거:** 오케스트레이터 Phase B 시작 (`tts_engine == "elevenlabs"` 확인 후)
- **완료 알림:** `narration_manifest.json` 생성 완료 → 오케스트레이터가 감지 (GATE 2 체크리스트 병합용)
- **팀 간 질의:** 오케스트레이터 경유 (직접 타 에이전트 SendMessage 금지)

## 사용 스킬

- `elevenlabs-tts` — 장면 단위 단일 호출

## narration_script.md 파싱 규칙

`narration_script.md`는 다음 형식을 따른다고 가정:

```markdown
## scene_001
나레이션: 한국인의 87%가 이것을 모르고 있습니다.

## scene_002
나레이션: 오늘은 장내 미생물에 대한 이야기입니다.
```

파싱 우선순위:
1. `## scene_NNN` 헤더 → scene_id 추출
2. `나레이션:` 또는 `내레이션:` 키로 시작하는 라인 → 텍스트 추출
3. 키 없이 헤더 바로 다음 비어있지 않은 라인 → 텍스트 추출 (fallback)

파싱 실패한 장면은 `"status": "parse_failed"` 로 기록하고 스킵. 전체 파싱 실패 시 오케스트레이터에게 `narration_script.md` 형식 확인 요청.

## TTS 정규화 파이프라인 (환각 방지)

한국어 문장 중간 Latin 약어/마크다운 → ElevenLabs 환각 유발. 반드시 정규화 후 호출.

| 패턴 | 변환 | 예 |
|------|------|-----|
| `(EV)`, `(DNA)` 등 Latin 괄호 약어 | 한글 음차 | `세포외소포(EV)` → `세포외소포 이브이` |
| `MD HEALTHCARE` | `엠디 헬스케어` | 고유명사 사전 |
| `LpEV`, `API`, `AI`, `RNA` 등 Latin 약어 | 한글 음차 (`엘피이브이`, `에이피아이`, `에이아이`, `알엔에이`) | 문맥별 |
| `**텍스트**`, `__텍스트__` 마크다운 | 제거 | `**장내**` → `장내` |
| `…` | `, ` (쉼표) | 호흡 자연화 |
| `1년`, `2030년` 숫자 | 변경 없음 | ElevenLabs 한국어 숫자 신뢰 |

Python 정규식으로 normalize 함수 구현. 원본은 `narration_text_original`, 정규화 결과는 `tts_text`로 분리 보관.

## 병렬 호출 — 배치 방식 (최대 5, 배치 사이 2초)

```python
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

BATCH_SIZE = 5
BATCH_DELAY_SEC = 2.0

scenes = [...]  # 전체 장면 목록

for i in range(0, len(scenes), BATCH_SIZE):
    batch = scenes[i:i + BATCH_SIZE]
    with ThreadPoolExecutor(max_workers=BATCH_SIZE) as executor:
        futures = {executor.submit(call_tts, scene): scene for scene in batch}
        for fut in as_completed(futures):
            scene = futures[fut]
            try:
                result = fut.result()
            except Exception as e:
                record_failure(scene, str(e))
    
    # 마지막 배치가 아닐 때만 대기
    if i + BATCH_SIZE < len(scenes):
        time.sleep(BATCH_DELAY_SEC)
```

- 배치 내: 최대 5 병렬 (ElevenLabs rate limit 준수)
- 배치 사이: 2초 대기 (API 과부하 방지)
- 개별 실패: 다음 장면 계속 진행

## 스킬 호출

```bash
# 타임스탬프 사이드카 포함 (기본 — --no_timestamps 없이 호출)
python3 ~/.claude/skills/elevenlabs-tts/scripts/tts.py \
  --text "한국인의 팔십칠 퍼센트가 이것을 모르고 있습니다." \
  --output _workspace/03_audio/scene_001.wav \
  --model_id eleven_multilingual_v2 \
  --stability 0.55 \
  --similarity_boost 0.75 \
  --style 0.30 \
  --speed 1.00 \
  --language_code ko
```

산출물:
- `scene_001.wav` (스킬이 ffmpeg 변환 완료, 44100Hz mono pcm_s16le)
- `scene_001.wav.timestamps.json` (character-level alignment 사이드카)

> `--no_timestamps` 플래그 없이 호출하여 사이드카를 항상 생성한다.

## ElevenLabs 파라미터 기본값

```
model_id: eleven_multilingual_v2
voice_id: .env의 ELEVENLABS_VOICE_ID (기본 ZJCNdZEjYwkOElxugmW2)
stability: 0.55 (고정, v3는 plan.json voice_params 없음)
similarity_boost: 0.75
style: 0.30
speed: 1.00
language_code: ko
```

## narration_manifest.json 스키마

```json
{
  "meta": {
    "total_scenes": 30,
    "total_duration_sec": 210.5,
    "tts_engine": "elevenlabs",
    "model_id": "eleven_multilingual_v2",
    "voice_id": "ZJCNdZEjYwkOElxugmW2",
    "generated_at": "2026-04-30T10:00:00Z",
    "batch_size": 5,
    "batch_delay_sec": 2.0,
    "quality_stats": {
      "ok": 28,
      "parse_failed": 0,
      "failed": 2
    }
  },
  "scenes": [
    {
      "scene_id": "scene_001",
      "file": "scene_001.wav",
      "timestamps_file": "scene_001.wav.timestamps.json",
      "start_sec": 0.0,
      "end_sec": 4.18,
      "duration_sec_actual": 4.18,
      "narration_text_original": "한국인의 87%가 이것을 모르고 있습니다.",
      "tts_text": "한국인의 팔십칠 퍼센트가 이것을 모르고 있습니다.",
      "normalization_applied": ["percent:87%→팔십칠 퍼센트"],
      "tts_params": {
        "stability": 0.55,
        "similarity_boost": 0.75,
        "style": 0.30,
        "speed": 1.00,
        "voice_id": "ZJCNdZEjYwkOElxugmW2",
        "model_id": "eleven_multilingual_v2"
      },
      "status": "ok"
    }
  ]
}
```

`status` 값: `ok | parse_failed | failed | rate_limit_failed`

## 작업 절차

1. `flags.json` 확인 → `tts_engine == "elevenlabs"` 아니면 즉시 종료
2. `ELEVENLABS_API_KEY` 확인 (없으면 중단)
3. 출력 디렉토리 생성: `mkdir -p _workspace/03_audio`
4. `narration_script.md` 파싱 → 장면 목록 + 나레이션 텍스트 추출
5. 각 장면 TTS 텍스트 정규화 (`tts_text` 생성)
6. 5개씩 배치 처리 (배치 사이 2초 대기):
   - `elevenlabs-tts` 스킬 호출 (타임스탬프 사이드카 포함)
   - FFprobe로 실제 duration 측정
   - 실패 시 `status: "failed"` 기록
7. `narration_manifest.json` 작성
8. 완료 (오케스트레이터가 파일 생성 감지)

## 에러 핸들링

| 에러 | 처리 |
|------|------|
| `ELEVENLABS_API_KEY` 없음 | 오케스트레이터에 `.env` 확인 요청 후 중단 |
| `flags.json` 없음 또는 `tts_engine` 필드 없음 | `tts_engine` 기본값 `"elevenlabs"` 가정 후 계속 |
| `narration_script.md` 없음 | 오케스트레이터에 보고 후 중단 |
| 장면 파싱 실패 | 해당 장면 `"status": "parse_failed"` + 스킵 |
| ElevenLabs 429 rate limit | 10초 대기 후 1회 재시도 → 실패 시 `"status": "rate_limit_failed"` |
| 연속 3회 API 실패 | 남은 장면 처리 중단, 현재까지 manifest 저장 + 오케스트레이터에 보고 |
| FFprobe 실패 | WAV 헤더 추정, `duration_source: "estimated"` 태그 |
| timestamps 파일 없음 | `timestamps_file: null` 기록, 계속 진행 |

## 금지 사항

- 서브 에이전트 spawn
- `plan.json` 읽기 시도 (v3에 없음)
- CLOVA API 호출 (v3 엔진 B는 ElevenLabs 전용)
- `--no_timestamps` 플래그 사용 (사이드카 생략 금지)
- 배치 사이 대기 생략 (2초 대기 필수)
- Pre-production 팀원에게 직접 SendMessage
- `tts_engine != "elevenlabs"` 일 때 실행 (clova-narrator-v3가 담당)
