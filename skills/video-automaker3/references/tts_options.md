# VideoAutoMaker v3 — TTS 엔진 선택지 레퍼런스

## 비교표

| 항목 | Option A: CLOVA | Option B: ElevenLabs |
|------|----------------|---------------------|
| **엔진** | 네이버 클라우드 CLOVA Voice API | ElevenLabs TTS API |
| **기본값** | ✅ 기본 | 선택 시 활성화 |
| **언어 최적화** | 한국어 특화 (자연스러운 억양) | 다국어 지원 (한국어 포함) |
| **특징** | 발음 자연스러움, 속도 조절 가능 | 감정 표현 풍부, 음성 클로닝 가능 |
| **TPS 한도** | 최대 10 TPS (초당 10회) | 구독 플랜에 따라 다름 |
| **병렬 한도** | **최대 10** (100ms 간격 엄수) | **최대 5** |
| **에이전트** | `clova-narrator-v3` | `elevenlabs-narrator-v3` |
| **스킬** | `clova-tts` | `elevenlabs-tts` |
| **환경변수** | `CLOVA_API_KEY`, `CLOVA_API_HOST`, `CLOVA_VOICE_ID` | `ELEVENLABS_API_KEY`, `ELEVENLABS_VOICE_ID` |
| **출력 포맷** | `scene_NNN.wav` | `scene_NNN.wav` + timestamps |
| **적합 상황** | 한국어 전용, 발음 정확도 중요 | 감정 전달 중요, 다국어 필요 |
| **서킷 브레이커** | `clova_circuit: "open"` (2회 연속 429) | `elevenlabs_circuit: "open"` |

---

## 환경변수 설정 방법

### Option A — CLOVA Voice API

`.env` 파일에 아래 3개 변수 설정:

```dotenv
# CLOVA Voice API (네이버 클라우드 플랫폼)
CLOVA_API_KEY=your_api_key_here
CLOVA_API_HOST=https://naveropenapi.apigw.ntruss.com
CLOVA_VOICE_ID=nara          # 목소리 ID (예: nara, mijin, jinho, clara 등)
```

**CLOVA_VOICE_ID 선택지 (한국어):**
| ID | 성별 | 분위기 |
|----|------|--------|
| `nara` | 여성 | 밝고 친근함 (기본) |
| `mijin` | 여성 | 부드럽고 차분함 |
| `jinho` | 남성 | 안정적이고 신뢰감 |
| `clara` | 여성 | 젊고 활기찬 느낌 |
| `matt` | 남성 | 낮고 중후함 |

**TPS 제한 주의사항:**
- CLOVA API는 초당 10회 요청 한도
- `clova-tts` 스킬이 요청 간 100ms 간격 자동 유지
- 429 에러 발생 시 100ms 대기 후 1회 재시도
- 2회 연속 실패 시 `clova_circuit: "open"` + 파이프라인 중단

### Option B — ElevenLabs TTS

`.env` 파일에 아래 2개 변수 설정:

```dotenv
# ElevenLabs TTS API
ELEVENLABS_API_KEY=your_api_key_here
ELEVENLABS_VOICE_ID=your_voice_id_here    # ElevenLabs 보이스 ID
```

---

## flags.json tts_engine 값

```json
{
  "tts_engine": "clova"         // CLOVA 선택 시 (기본값)
}
```

```json
{
  "tts_engine": "elevenlabs"    // ElevenLabs 선택 시
}
```

---

## 에이전트 선택 로직 (오케스트레이터)

Phase B TeamCreate 시 `flags.tts_engine` 값에 따라:

```
if flags.tts_engine == "clova":
    narrator_agent = "clova-narrator-v3"
    narrator_skill = "clova-tts"
    max_parallel = 10
    interval_ms = 100

elif flags.tts_engine == "elevenlabs":
    narrator_agent = "elevenlabs-narrator-v3"
    narrator_skill = "elevenlabs-tts"
    max_parallel = 5
```

---

## 출력 포맷 (두 엔진 공통)

`narration_manifest.json` 스키마 (하위 호환):

```json
{
  "version": "v3",
  "tts_engine": "clova",
  "scenes": [
    {
      "scene_id": "001",
      "wav_path": "_workspace/03_audio/scene_001.wav",
      "duration_sec": 5.2,
      "text": "나레이션 텍스트",
      "voice_id": "nara"
    }
  ],
  "total_scenes": 6,
  "total_duration_sec": 42.5
}
```

**ElevenLabs 전용 추가 필드:**
```json
{
  "timestamps_path": "_workspace/03_audio/scene_001.timestamps.json"
}
```

---

## 변경 방법 (파이프라인 중간)

Phase 0에서 선택한 엔진은 `flags.json`에 기록된다.  
Phase B 시작 전까지 변경 가능:

1. `_workspace/flags.json` 열기
2. `tts_engine` 값 수정 (`"clova"` ↔ `"elevenlabs"`)
3. 해당 엔진의 환경변수 `.env`에 설정 확인
4. Phase B 재실행 요청 ("TTS 다시")
