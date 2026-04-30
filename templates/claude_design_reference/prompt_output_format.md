# prompt.md 출력 형식 명세

Claude Design AI가 생성하는 `prompt.md`의 정확한 형식을 정의합니다.  
이 형식을 따라야 이후 Pixabay 검색·Gemini 생성 파이프라인이 자동으로 처리할 수 있습니다.

---

## 1. 전체 문서 구조

```
# {프로젝트명} · 영상
## Media Asset Prompts (for Generative AI)

{문서 소개 1~2줄}

---

## 0. Master Brand Direction (모든 자산 공통)

{전체 비주얼 톤 방향 — 표 형식}

---

## 1. Asset List · Quick Reference

{자산 목록 표}

---

## {Code} · {자산명} ({씬 정보})

{개별 자산 상세}

---
```

---

## 2. Master Brand Direction 표 형식

```markdown
| 항목 | 설정 |
|---|---|
| **Visual key** | {분위기 키워드} |
| **Color palette** | {주요 색상 설명} |
| **Lighting** | {조명 방향} |
| **Camera** | {카메라 스타일} |
| **Pace (video)** | {영상 속도·길이 기준} |
| **People** | {인물 등장 방식} |
| **Output spec** | Video: 1920×1080, 24fps, 5s, H.264. Still: 3840×2160, 16:9, sRGB |
| **Negative prompt** | {전체 공통 네거티브} |
```

---

## 3. Asset List 표 형식

```markdown
| Code | Scene | Type | Slot | Title | Duration |
|---|---|---|---|---|---|
| MD-001 | S01 Opening | VIDEO | side · right | {자산명} | 5s |
| MD-005 | S05 Stats | STILL | bg · veil light | {자산명} | — |
```

**Code 규칙:** `MD-{씬번호 3자리}` (예: MD-001, MD-012)  
**Type:** `VIDEO` 또는 `STILL`  
**Slot:** `side · right` / `bg · veil light` / `bg · veil dark` / `strip · top`  
**Duration:** VIDEO는 `5s` 등 초 단위, STILL은 `—`

---

## 4. 개별 자산 섹션 형식

```markdown
## MD-{번호} · {자산명}  ({씬번호} · {씬타입}, {슬롯})

**Scene context** — {이 장면에서 읽히는 나레이션 내용 또는 맥락 요약}
**Intent** — {이 미디어 자산이 전달해야 하는 시각적 의도}

**Prompt (EN)**
> {영문 생성 프롬프트. 구체적이고 서술적으로 작성. 피사체, 구도, 조명, 분위기, 카메라 움직임 포함}

**Negative** — {이 자산에 나타나면 안 되는 요소들. 쉼표 구분}

**Duration / output** — {VIDEO: Xs, 1920×1080, 24fps. STILL: 3840×2160}
```

---

## 5. 작성 예시

```markdown
## MD-001 · 연구소 내부  (S01 · Opening, side · right)

**Scene context** — 영상 오프닝. 시청자를 연구의 공간으로 안내하는 첫 장면.
**Intent** — 차분하고 사색적인 연구 환경을 연출. 위압적이지 않은 톤.

**Prompt (EN)**
> Wide static shot of a quiet, modern biotech research laboratory in early morning light.
> Pale concrete floor, white-grey cabinetry, frosted glass partitions.
> A long stainless-steel bench runs into the right two-thirds of frame.
> No people on screen. Camera: locked-off 35mm, slight slow push-in over 5s.
> Color: warm off-whites and cool slate shadows. 35mm film grain, gentle halation.
> Cinematic, documentary, observational.

**Negative** — text, captions, scientists posing, fluorescent green lighting, sci-fi neon, fast camera move

**Duration / output** — 5s, 1920×1080, 24fps. Loopable preferred.
```

---

## 6. 주의사항

- **Code는 씬 순서에 맞게** 부여한다. 건너뛰어도 되지만 중복 불가.
- **Prompt는 반드시 영문**으로 작성한다. (Pixabay 검색 키워드 추출 및 Gemini API 입력에 사용됨)
- **Negative**는 Master Brand Direction의 공통 네거티브와 중복되어도 괜찮다. 자산별 특수 사항을 추가로 명시.
- VIDEO 자산의 경우 **"Loopable preferred"** 여부를 Duration 줄에 명시한다.
- 미디어가 필요 없는 scene(bridge, 일부 closing)은 Asset List에서 제외한다.
