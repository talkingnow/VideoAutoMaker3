# gemini-generate

Google Gemini API로 이미지 또는 영상을 생성하는 스킬.

## 환경변수

| 변수 | 설명 |
|------|------|
| `GEMINI_API_KEY` | Google AI Studio API 키 (`.env` 또는 환경변수로 제공) |

## 지원 모델

| 타입 | 모델 ID | 특징 |
|------|---------|------|
| 이미지 | `gemini-2.0-flash-preview-image-generation` | 동기 응답, base64 PNG |
| 영상 | `veo-002` | 비동기 LongRunning, MP4 |

## 스크립트 경로

```
~/.claude/skills/gemini-generate/scripts/generate.py
```

## 사용법

### 이미지 생성

```bash
python3 ~/.claude/skills/gemini-generate/scripts/generate.py \
  --type image \
  --prompt "Wide shot of a quiet laboratory at dawn, soft natural light streaming through windows, no people, photorealistic" \
  --negative "text, watermarks, neon, cartoon" \
  --output _workspace/04_assets/generated/images/MD-001.png
```

### 영상 생성

```bash
python3 ~/.claude/skills/gemini-generate/scripts/generate.py \
  --type video \
  --prompt "Slow push-in of laboratory interior, morning light, microscopes on benches, cinematic depth of field" \
  --output _workspace/04_assets/generated/videos/MD-007.mp4 \
  --duration 5
```

## 인수 레퍼런스

| 인수 | 타입 | 필수 | 기본값 | 설명 |
|------|------|------|--------|------|
| `--type` | `image` \| `video` | 필수 | — | 생성 타입 |
| `--prompt` | str | 필수 | — | 생성 프롬프트 |
| `--negative` | str | 선택 | `""` | 제외 키워드 (이미지만 유효) |
| `--output` | str | 필수 | — | 출력 파일 경로 (.png / .mp4) |
| `--duration` | int | 선택 | `5` | 영상 길이 (초, video만) |

## 출력 규약

- 성공: stdout에 `OK {절대경로}` 출력
- 실패: stderr에 `ERR {메시지}` 출력 후 exit 1
- 실패 시 프롬프트 첫 100자로 단순화해 1회 재시도

## API 엔드포인트

### 이미지

```
POST https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash-preview-image-generation:generateContent
```

요청 바디:
```json
{
  "contents": [{"parts": [{"text": "<prompt>"}]}],
  "generationConfig": {"responseModalities": ["TEXT", "IMAGE"]}
}
```

응답: `candidates[0].content.parts[N].inlineData.data` (base64 PNG)

### 영상

1. 작업 시작:
```
POST https://generativelanguage.googleapis.com/v1beta/models/veo-002:predictLongRunning
```

요청 바디:
```json
{
  "instances": [{"prompt": "<prompt>"}],
  "parameters": {"durationSeconds": 5, "aspectRatio": "16:9"}
}
```

응답: `{ "name": "operations/{operationId}" }`

2. 폴링 (10초 간격, 최대 10분):
```
GET https://generativelanguage.googleapis.com/v1beta/{name}
```

완료 조건: `response.done == true`

3. 완료 시 다운로드:
`response.response.videos[0].uri` → HTTP GET → MP4 저장

## 사용 시나리오

이 스킬은 VideoAutoMaker v3의 `gemini-visual-director` 에이전트가 장면별 이미지/영상 생성에 사용한다.

```
scene_plan.md 장면 → gemini-generate 스킬 → 04_assets/generated/{images|videos}/
```

## 주의사항

- Veo 2 영상 생성은 통상 2~5분 소요 (최대 10분 폴링)
- 이미지의 `--negative` 파라미터는 프롬프트 끝에 `"Avoid: {negative}"` 형태로 추가됨
- API 키 없으면 즉시 `ERR GEMINI_API_KEY not set` 출력 후 종료
