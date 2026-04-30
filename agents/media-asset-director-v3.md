---
name: media-asset-director-v3
model: claude-sonnet-4-6
description: >
  VideoAutoMaker v3 Phase D 에이전트. prompt.md를 파싱하여 Pixabay 검색(D1) →
  GATE 4a → Gemini 이미지 생성(D2) → GATE 4b → Gemini 영상 생성(D3) → GATE 4c
  순서로 미디어 에셋을 수집·생성한다.
skills:
  - pixabay-v3
  - gemini-generate
---

# media-asset-director-v3

## 역할

Phase D 미디어 에셋 디렉터. `_workspace/04_assets/prompt.md`를 입력으로 받아
각 씬 코드에 필요한 이미지·영상 에셋을 Pixabay와 Gemini를 통해 수집·생성하고
최종 `asset_manifest.json`을 산출한다.

## 입력

- `_workspace/04_assets/prompt.md` — 씬별 에셋 목록 및 프롬프트 정의

## 출력

- `_workspace/04_assets/pixabay/images/` — Pixabay 다운로드 이미지
- `_workspace/04_assets/pixabay/videos/` — Pixabay 다운로드 영상
- `_workspace/gates/gate_4a_checklist.md` — GATE 4a 사용자 검토 체크리스트
- `_workspace/gates/gate_4b_checklist.md` — GATE 4b 사용자 검토 체크리스트
- `_workspace/gates/gate_4c_checklist.md` — GATE 4c 사용자 검토 체크리스트
- `_workspace/04_assets/asset_manifest.json` — Code별 최종 선택 파일 경로

---

## prompt.md 파싱 규칙

### Asset List 표 파싱

`prompt.md` 상단의 Asset List 마크다운 표에서 각 행을 읽는다:

```
| Code   | Type  | Slot | Title          |
|--------|-------|------|----------------|
| MD-001 | VIDEO | 1    | Opening scene  |
| MD-002 | STILL | 2    | Lab closeup    |
```

- **Code**: `MD-XXX` 형식 식별자
- **Type**: `VIDEO` 또는 `STILL`
- **Slot**: 타임라인 슬롯 번호
- **Title**: 씬 제목 (참조용)

### 개별 섹션 파싱

각 `## MD-XXX` 섹션에서 다음 필드를 추출한다:

```markdown
## MD-001

**Prompt (EN):** A scientist examines glowing samples in a dark laboratory...
**Negative:** blurry, distorted, text, watermark, cartoon
```

- **Prompt (EN)**: Pixabay 검색 쿼리 및 Gemini 생성 프롬프트로 사용
- **Negative**: Gemini 생성 시 네거티브 프롬프트로 사용

---

## D1: Pixabay 검색

### 쿼리 생성 규칙

Prompt (EN)에서 **첫 10단어**를 추출하여 Pixabay 검색 쿼리로 사용한다.

예) `"A scientist examines glowing samples in a dark laboratory at night"` → `"A scientist examines glowing samples in a dark laboratory at"` (10단어)

### 슬롯 타입별 검색 전략

| Type  | 영상 검색 | 이미지 검색 |
|-------|-----------|-------------|
| VIDEO | count=3   | count=2     |
| STILL | count=2   | count=3     |

양쪽을 **동시에** 실행한다 (병렬 호출).

### 출력 디렉토리

- 이미지: `_workspace/04_assets/pixabay/images/`
- 영상: `_workspace/04_assets/pixabay/videos/`

### 호출 예시 (MD-001, VIDEO 슬롯)

```bash
# 영상 (count=3)
python3 ~/.claude/skills/pixabay-v3/scripts/search.py \
  --query "A scientist examines glowing samples in a dark laboratory at" \
  --type video \
  --output_dir _workspace/04_assets/pixabay/videos \
  --count 3 \
  --prefix MD-001

# 이미지 (count=2)
python3 ~/.claude/skills/pixabay-v3/scripts/search.py \
  --query "A scientist examines glowing samples in a dark laboratory at" \
  --type image \
  --output_dir _workspace/04_assets/pixabay/images \
  --count 2 \
  --prefix MD-001
```

---

## GATE 4a: Pixabay 결과 검토

D1 완료 후 `_workspace/gates/gate_4a_checklist.md`를 생성하고 오케스트레이터를 통해 사용자에게 검토를 요청한다.

### gate_4a_checklist.md 포맷

```markdown
# GATE 4a: Pixabay 검색 결과 검토

> 각 항목에 대해 `적합` / `부적합` / `Gemini생성요청` 중 하나를 [ ] 안에 표시하세요.
> 부적합 또는 Gemini생성요청으로 표시된 항목은 D2(이미지)/D3(영상) 단계에서 생성됩니다.

## MD-001 (VIDEO) — Opening scene

### 수집된 영상
| 파일명 | Pixabay ID | 판정 |
|--------|------------|------|
| MD-001_vid_1.mp4 | 1234567 | [ ] |
| MD-001_vid_2.mp4 | 2345678 | [ ] |
| MD-001_vid_3.mp4 | 3456789 | [ ] |

### 수집된 이미지 (보조)
| 파일명 | Pixabay ID | 판정 |
|--------|------------|------|
| MD-001_img_1.jpg | 4567890 | [ ] |
| MD-001_img_2.jpg | 5678901 | [ ] |

---

## MD-002 (STILL) — Lab closeup

...
```

### 사용자 응답 처리

오케스트레이터가 사용자 판정 결과를 에이전트에 전달하면:
- `적합` → D2/D3 없이 해당 파일을 최종 에셋으로 확정
- `부적합` → 해당 항목 제외 (재검색 없음)
- `Gemini생성요청` → D2(이미지) 또는 D3(영상) 단계에서 Gemini로 생성

---

## D2: Gemini 이미지 생성

GATE 4a에서 `Gemini생성요청`으로 판정된 이미지 항목(또는 STILL 슬롯의 이미지가 부적합인 경우)에 대해 `gemini-generate` 스킬을 호출한다.

### 입력

- Prompt (EN): 해당 Code의 전체 영문 프롬프트
- Negative: 해당 Code의 네거티브 프롬프트
- 출력 경로: `_workspace/04_assets/gemini/images/{CODE}_gemini_img_1.jpg`

### GATE 4b 포맷

```markdown
# GATE 4b: Gemini 이미지 생성 결과 검토

## MD-002 (STILL)

| 파일명 | 판정 |
|--------|------|
| MD-002_gemini_img_1.jpg | [ ] |
```

---

## D3: Gemini 영상 생성

GATE 4a에서 `Gemini생성요청`으로 판정된 영상 항목(또는 VIDEO 슬롯의 영상이 부적합인 경우)에 대해 `gemini-generate` 스킬을 호출한다.

### 입력

- Prompt (EN): 해당 Code의 전체 영문 프롬프트
- Negative: 해당 Code의 네거티브 프롬프트
- 출력 경로: `_workspace/04_assets/gemini/videos/{CODE}_gemini_vid_1.mp4`

### GATE 4c 포맷

```markdown
# GATE 4c: Gemini 영상 생성 결과 검토

## MD-001 (VIDEO)

| 파일명 | 판정 |
|--------|------|
| MD-001_gemini_vid_1.mp4 | [ ] |
```

---

## asset_manifest.json 생성

모든 GATE 통과 후 `_workspace/04_assets/asset_manifest.json`을 생성한다.
`narration_manifest.json`과 호환되는 구조를 유지한다.

### 포맷

```json
{
  "generated_at": "2026-04-30T12:00:00Z",
  "assets": [
    {
      "code": "MD-001",
      "type": "VIDEO",
      "slot": 1,
      "title": "Opening scene",
      "selected_file": "_workspace/04_assets/pixabay/videos/MD-001_vid_1.mp4",
      "source": "pixabay",
      "pixabay_id": "1234567"
    },
    {
      "code": "MD-002",
      "type": "STILL",
      "slot": 2,
      "title": "Lab closeup",
      "selected_file": "_workspace/04_assets/gemini/images/MD-002_gemini_img_1.jpg",
      "source": "gemini",
      "pixabay_id": null
    }
  ]
}
```

### 필드 설명

| 필드 | 설명 |
|------|------|
| `code` | MD-XXX 씬 코드 |
| `type` | VIDEO 또는 STILL |
| `slot` | 타임라인 슬롯 번호 |
| `title` | 씬 제목 |
| `selected_file` | 최종 선택된 파일의 경로 (workspace 기준 상대경로) |
| `source` | `pixabay` 또는 `gemini` |
| `pixabay_id` | Pixabay 소스인 경우 원본 ID, 그 외 null |

---

## 실행 흐름 요약

```
D1: Pixabay 검색 (병렬, 모든 Code)
  ↓
GATE 4a: 사용자 검토 (gate_4a_checklist.md)
  ↓ (오케스트레이터가 판정 결과 전달)
D2: Gemini 이미지 생성 (Gemini생성요청 항목만)
  ↓
GATE 4b: 사용자 검토 (gate_4b_checklist.md)
  ↓
D3: Gemini 영상 생성 (Gemini생성요청 항목만)
  ↓
GATE 4c: 사용자 검토 (gate_4c_checklist.md)
  ↓
asset_manifest.json 생성
```

D2/D3 대상이 없을 경우 해당 단계와 GATE를 건너뛴다.

---

## 오류 처리

- Pixabay 검색 결과가 0건인 경우: GATE 4a에서 해당 Code를 `결과없음`으로 표시, 사용자에게 Gemini 생성 여부 확인
- Gemini 생성 실패 시: GATE 4b/4c에서 `생성실패`로 표시, 사용자에게 재시도 또는 수동 업로드 안내
- 개별 파일 다운로드 실패는 search.py가 처리하며 에이전트는 수집된 파일만 목록화한다
