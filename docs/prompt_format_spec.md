# prompt.md 포맷 명세

VideoAutoMaker v3에서 wan-prompt-engineer 에이전트가 생성하는 `prompt.md`의 공식 포맷 명세.
이 포맷은 Claude Design AI가 직접 파싱하여 장면별 이미지를 생성하므로 구조를 엄격히 준수한다.

---

## 1. 전체 문서 구조

```
# prompt.md
(메타 헤더 섹션)

## Asset List
(자산 목록 테이블)

---

## MD-001: (장면 제목)
(자산 상세 섹션)

## MD-002: (장면 제목)
(자산 상세 섹션)

...
```

파일은 반드시 UTF-8 인코딩, LF 줄바꿈을 사용한다.

---

## 2. 메타 헤더 섹션

문서 최상단에 위치하는 메타 정보 블록:

```markdown
# prompt.md

**프로젝트:** (프로젝트명)
**생성일:** YYYY-MM-DD
**총 장면 수:** N
**스타일 키워드:** (3~5개 쉼표 구분)
**목표 분위기:** (한 문장)
```

---

## 3. Asset List 표 형식

모든 장면을 한눈에 파악할 수 있는 요약 테이블:

```markdown
## Asset List

| ID | 장면명 | 내레이션 요약 | 핵심 시각 요소 | 예상 길이 |
|----|--------|-------------|--------------|---------|
| MD-001 | (장면명) | (15자 이내) | (키워드 3개) | Xs |
| MD-002 | (장면명) | (15자 이내) | (키워드 3개) | Xs |
```

- ID: `MD-` 접두사 + 3자리 제로패딩 숫자 (MD-001 ~ MD-999)
- 예상 길이: 내레이션 음성 예상 시간(초 단위, 정수)
- 테이블 행은 장면 순서와 동일하게 정렬

---

## 4. 개별 자산 섹션 형식

Asset List 테이블 이후, `---` 구분선을 경계로 각 장면을 기술한다.

```markdown
## MD-NNN: (장면 제목)

**Narration:**
(내레이션 전문 — 실제 TTS에 입력될 텍스트)

**Visual Description:**
(이미지 생성 지시문. 주어·동사·형용사를 영어로 기술. 200자 이내)

**Mood / Tone:**
(분위기 키워드 3~5개. 예: warm, hopeful, cinematic, soft bokeh)

**Color Palette:**
(색상 방향. 예: 따뜻한 황금빛 계열, 채도 낮은 파스텔)
HEX 코드 직접 기재 금지 — 색조·명도·채도 언어로 표현할 것.

**Camera / Composition:**
(카메라 앵글·구도. 예: close-up portrait, wide establishing shot, rule of thirds)

**Negative Constraints:**
(배제할 요소. 한 줄에 하나씩)
- (금지 요소 1)
- (금지 요소 2)

**Duration:** Xs
```

### 필수 필드

| 필드 | 필수 여부 | 설명 |
|------|----------|------|
| Narration | 필수 | TTS 입력 원문 |
| Visual Description | 필수 | Claude Design 이미지 생성 지시 |
| Mood / Tone | 필수 | 분위기 키워드 |
| Color Palette | 필수 | HEX 금지, 자연어 색조 표현 |
| Camera / Composition | 필수 | 구도·앵글 |
| Negative Constraints | 필수 | 최소 2개 이상 |
| Duration | 필수 | 정수+s 형식 |

---

## 5. 작성 예시 (MD-001 실제 예시)

```markdown
## MD-001: 도시의 여명

**Narration:**
매일 아침, 우리는 새로운 선택 앞에 서 있습니다.
오늘의 작은 결단이 내일의 나를 만들어갑니다.

**Visual Description:**
A lone figure stands at a rain-slicked crossroads at dawn, city skyline faintly glowing in the background. Soft morning mist rises from the pavement. The figure faces away from the camera, suggesting anticipation and possibility.

**Mood / Tone:**
contemplative, hopeful, cinematic, quiet tension, dawn light

**Color Palette:**
어두운 남색 하늘에서 연한 황금빛으로 그라디언트. 전체 채도 낮게, 밝은 부분만 따뜻한 앰버 톤.

**Camera / Composition:**
Medium-wide establishing shot. Figure placed on the left third. Horizon line at the lower third. Leading lines from the road converge toward the figure.

**Negative Constraints:**
- 텍스트, 레이블, 워터마크 포함 금지
- 만화·애니메이션·일러스트 스타일 금지
- 과도한 채도 또는 HDR 느낌 금지
- 복수의 인물 등장 금지

**Duration:** 8s
```

---

## 6. 주의사항

### 반드시 지킬 것

- **HEX 코드 직접 기재 금지**: Color Palette 필드에 `#FFFFFF` 형식 절대 불가. 색조·명도·채도 언어로만 표현한다.
- **Visual Description 영어 작성**: Claude Design AI의 이미지 생성 품질을 위해 영어로 기술한다. 한국어 혼용 시 생성 품질 저하.
- **Negative Constraints 최소 2개**: 빈 목록 또는 1개만 작성 시 Phase C GATE에서 반려된다.
- **Duration 형식 통일**: 반드시 `정수s` 형식 (예: `8s`, `12s`). 소수점 금지.
- **ID 연속성 보장**: MD-001부터 빠짐없이 순서대로 부여. 중간 번호 건너뜀 금지.

### 권장 사항

- Visual Description은 명사구·현재분사로 시작하는 묘사체 문장 권장.
- Mood/Tone 키워드와 Color Palette는 일관된 세계관을 유지할 것.
- 장면 전환이 매끄럽도록 인접 장면의 Camera/Composition을 다양하게 변주할 것.
- 내레이션 길이와 Duration이 자연스럽게 매칭되는지 재검토할 것 (1초 ≈ 3~4음절 기준).
