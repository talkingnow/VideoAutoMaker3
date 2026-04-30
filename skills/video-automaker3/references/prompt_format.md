# VideoAutoMaker v3 — prompt.md 포맷 레퍼런스

## 개요

`prompt.md`는 Claude Design AI가 생성하는 파일이다.  
v3 시스템이 직접 생성하지 않으며, Phase C에서 사용자가 claude.ai/design에서 받아 `_workspace/04_assets/prompt.md`에 저장한다.

`media-asset-director-v3`는 이 파일을 파싱하여 슬롯별 Pixabay 검색 및 Gemini 생성을 수행한다.

---

## 포맷 구조

### Section 1 — Asset List (Quick Reference 표)

파일 최상단에 전체 자산 목록을 표 형식으로 요약.

```markdown
# Media Prompts — {프로젝트명}

## Asset List

| Code | Scene | Type | Slot | Title | Duration |
|------|-------|------|------|-------|----------|
| MD-001 | S01 Opening | VIDEO | side · right | {자산명} | 5s |
| MD-002 | S02 Question | STILL | bg · veil light | {자산명} | — |
| MD-003 | S03 Stats | STILL | bg · veil dark | {자산명} | — |
| MD-004 | S04 Transition | VIDEO | side · right | {자산명} | 3s |
| MD-005 | S05 Closing | VIDEO | strip · top | {자산명} | 6s |
```

**Code 필드 규칙:**
- 형식: `MD-{3자리 숫자}` (MD-001, MD-002, ...)
- Phase E에서 미디어 파일명과 1:1 매핑 (`MD-001.mp4`, `MD-001.png`)

**Type 필드 값:**
- `VIDEO` — 영상 자산 (mp4)
- `STILL` — 이미지 자산 (png/jpg)

**Slot 필드 값:**
- `side · right` — 우측 46% 영역 (주 시각 콘텐츠)
- `bg · veil light` — 전체 배경 (밝은 오버레이)
- `bg · veil dark` — 전체 배경 (어두운 오버레이)
- `strip · top` — 상단 띠 영역

**Duration 필드:**
- VIDEO 슬롯: 초 단위 (`5s`, `3s`, `6s`)
- STILL 슬롯: `—` (정지 이미지, 길이 없음)

---

### Section 2 — 개별 자산 섹션

각 자산별 상세 정보. Asset List 표 아래 순서대로 나열.

```markdown
## MD-001 · {자산명} (S01 · Opening, side · right)

**Scene context** — {나레이션 맥락: 해당 장면에서 말하는 내용과 분위기}
**Intent** — {시각적 의도: 이 자산이 장면에서 수행하는 시각적 역할}

**Prompt (EN)**
> {영문 생성 프롬프트 — 구체적이고 시각적인 묘사}

**Negative** — {생성 시 배제할 요소 (한 줄, 쉼표 구분)}

**Duration / output** — {출력 스펙: 예) 5s · 1280×704 · 30fps / PNG 1280×704}
```

---

## 실제 예시

```markdown
## MD-001 · Morning Healthcare Routine (S01 · Opening, side · right)

**Scene context** — 영상 오프닝. "매일 아침, 우리가 놓치고 있는 것"이라는 문장으로 시작.
**Intent** — 따뜻하고 일상적인 아침 장면으로 시청자의 공감을 유도.

**Prompt (EN)**
> Soft morning light through sheer white curtains, a person's hands gently holding a white ceramic mug,
> steam rising slowly, warm beige background, minimal and clean composition, documentary style,
> shallow depth of field

**Negative** — text, watermark, logo, dark background, cluttered scene, cartoon

**Duration / output** — 5s · 1280×704 · 30fps
```

```markdown
## MD-002 · Healthcare Statistics Background (S03 · Stats, bg · veil light)

**Scene context** — 통계 데이터 표시 장면. 화면 전체에 밝은 배경으로 사용.
**Intent** — 텍스트 가독성을 위해 밝고 절제된 배경 제공.

**Prompt (EN)**
> Clean white hospital corridor, soft diffused light, minimal medical equipment visible,
> light and airy atmosphere, slightly out of focus background, professional documentary feel

**Negative** — people, text, graphic overlay, dark areas, busy composition

**Duration / output** — PNG 1280×704
```

---

## media-asset-director-v3 파싱 규칙

파싱 시 추출할 필드:

| 필드 | 추출 방법 | 용도 |
|------|---------|------|
| `Code` | Asset List 표 1열 | 출력 파일명 접두사 |
| `Type` | Asset List 표 3열 | Pixabay 검색 전략 결정 |
| `Slot` | Asset List 표 4열 | 검색 키워드 힌트 |
| `Prompt (EN)` | 개별 섹션 | Pixabay 키워드 추출 + Gemini 생성 프롬프트 |
| `Negative` | 개별 섹션 | Gemini negative prompt |
| `Duration / output` | 개별 섹션 | 다운로드/생성 스펙 결정 |

**VIDEO 슬롯 처리:**
- Pixabay 영상 API 우선 검색
- Pixabay 이미지 API 병행 검색 (fallback용)
- GATE 4a에서 부적합 → Gemini Veo 2 영상 생성 (D3)

**STILL 슬롯 처리:**
- Pixabay 이미지 API 우선 검색
- Pixabay 영상 API 병행 검색 (선택지 확장)
- GATE 4a에서 부적합 → Gemini Imagen 이미지 생성 (D2)

---

## pixabay_list.md 출력 포맷

`media-asset-director-v3`가 D1 완료 후 생성:

```markdown
# Pixabay 수집 결과 목록

생성일: {날짜}
수집 건수: 이미지 {N}개 / 영상 {N}개

## MD-001 · Morning Healthcare Routine (VIDEO 슬롯)

### 영상 후보
| 순위 | 파일 | 출처 | 해상도 | 길이 |
|------|------|------|--------|------|
| 1 | pixabay/videos/MD-001_v1.mp4 | Pixabay #123456 | 1920×1080 | 8s |
| 2 | pixabay/videos/MD-001_v2.mp4 | Pixabay #234567 | 1280×720 | 5s |

### 이미지 후보 (fallback)
| 순위 | 파일 | 출처 | 해상도 |
|------|------|------|--------|
| 1 | pixabay/images/MD-001_i1.jpg | Pixabay #345678 | 4000×2667 |

## MD-002 · Healthcare Statistics Background (STILL 슬롯)

### 이미지 후보
...
```

---

## Phase E 미디어 파일명 규칙

GATE 4c 통과 후 Phase E에서 최종 확정 자산에 적용:

```
MD-{Code번호}.{확장자}

예시:
MD-001.mp4    ← VIDEO 슬롯 확정 자산
MD-002.png    ← STILL 슬롯 확정 자산 (이미지)
MD-003.jpg    ← STILL 슬롯 확정 자산 (JPEG)
```

이 파일명은 claude.ai/design의 Remotion 프로젝트에서 prompt.md Code 필드와 자동 매핑된다.
