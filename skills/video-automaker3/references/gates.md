# VideoAutoMaker v3 — GATE 상세 레퍼런스

## GATE 개요

v3의 GATE는 **사용자 직접 수행 단계 전환점** 역할.  
**채팅 인라인 질문 절대 금지.** 모든 검수/선택은 파일 기반.

| GATE | 위치 | 생성자 | 목적 | 파일 경로 |
|------|------|--------|------|----------|
| GATE 1 | Phase A 완료 | `script-analyzer-v3` (또는 Writers' Room: A3) | 대본·장면 계획 승인 | `_workspace/gates/gate_1_checklist.md` |
| GATE 2 | Phase B 완료 | 오케스트레이터 직접 생성 | 음성·BGM/SFX 검토 + 타입별 BGM 1개씩 선택 | `_workspace/gates/gate_2_checklist.md` |
| GATE 3 | Phase C 완료 (사용자 알림) | 오케스트레이터 직접 생성 | claude.ai/design 작업 완료 + prompt.md 저장 확인 | `_workspace/gates/gate_3_checklist.md` |
| GATE 4a | Phase D1 완료 | `media-asset-director-v3` | Pixabay 이미지/영상 검토 (적합/부적합 분류) | `_workspace/gates/gate_4a_checklist.md` |
| GATE 4b | Phase D2 완료 | `media-asset-director-v3` | Gemini 이미지 검증 (재생성 요청 가능) | `_workspace/gates/gate_4b_checklist.md` |
| GATE 4c | Phase D3 완료 | `media-asset-director-v3` | Gemini 영상 검증 (재생성 요청 가능) | `_workspace/gates/gate_4c_checklist.md` |

---

## GATE 공통 절차

1. 담당 에이전트(또는 오케스트레이터)가 체크리스트 마크다운 생성
2. 오케스트레이터가 파일 생성 감지 → 사용자에게 파일 경로 안내 (채팅)
3. 파이프라인 일시정지
4. 사용자 응답 파싱 (아래 각 GATE별 상세 참조)
5. 다음 Phase 진행 또는 재실행

---

## GATE 1 — 대본·장면 계획 승인

### 생성자
- Writers' Room OFF: `script-analyzer-v3`
- Writers' Room ON: `scene-planner-v3` (A3)

### 파일 경로
`_workspace/gates/gate_1_checklist.md`

### 체크리스트 형식

```markdown
# GATE 1 체크리스트 — 대본·장면 계획 검수

## 생성된 산출물
- [ ] `_workspace/02_script/narration_script.md` — 확정 대본
- [ ] `_workspace/01_scenes/scene_plan.md` — 장면 계획
- [ ] `_workspace/guides/claude_design_reference/project_brief.md` — 프로젝트 브리프

## 검수 항목
- [ ] 대본 내용이 의도와 일치하는가?
- [ ] 장면 구성 흐름이 자연스러운가? (도입→질문→통계→전환→마무리)
- [ ] 각 장면의 나레이션 길이가 적절한가?
- [ ] 미디어 asset 방향 힌트가 명확한가?
- [ ] project_brief.md가 claude.ai/design 업로드에 적합한가?

## 수정 요청 (있으면 기재)
<!-- 수정 요청 내용을 여기에 기재하세요 -->

## 응답 방법
이 파일을 열어 아래 중 하나를 입력 후 저장:
- "진행" 또는 "승인" → Phase B (TTS + BGM) 시작
- 수정 지시 → 구체적 내용 기재 → Phase A 재실행
- "취소" → 파이프라인 중단
```

### 사용자 응답 처리

| 응답 | 오케스트레이터 행동 |
|------|-------------------|
| "진행" / "승인" | Phase B TeamCreate + 킥오프 SendMessage |
| 수정 지시 | Phase A 재실행 (script-analyzer-v3 또는 Writers' Room 재시작) |
| "취소" | 현재 산출물 보존 후 중단 보고 |

### 다음 Phase 진행 조건
- `gate1_status: "passed"` 갱신
- Phase B (TTS + BGM/SFX 병렬) 시작

---

## GATE 2 — 음성·BGM/SFX 검토 + BGM 선택

### 생성자
오케스트레이터 직접 생성 (B1 + B2 모두 완료 후)

### 파일 경로
`_workspace/gates/gate_2_checklist.md`

### 체크리스트 형식

```markdown
# GATE 2 체크리스트 — 음성·BGM/SFX 검수

## TTS 산출물
- 생성 장면 수: {N}개
- 파일 경로: `_workspace/03_audio/scene_NNN.wav`
- narration_manifest: `_workspace/03_audio/narration_manifest.json`

## BGM 후보 (타입별 5개씩, 총 15개)
### Type A — 잔잔한 앰비언트 (정보 전달 장면용)
- `_workspace/03_audio/bgm_candidates/typeA/`
- 1번: {파일명}
- 2번: {파일명}
- 3번: {파일명}
- 4번: {파일명}
- 5번: {파일명}

### Type B — 과학적·다큐멘터리 (데이터·통계 장면용)
- `_workspace/03_audio/bgm_candidates/typeB/`
- 1번~5번: ...

### Type C — 희망적·업리프팅 (오프닝·클로징용)
- `_workspace/03_audio/bgm_candidates/typeC/`
- 1번~5번: ...

## SFX 후보 (장면 전환용, 5개)
- `_workspace/03_audio/sfx_candidates/`

## 응답 방법
이 파일을 열어 아래 형식으로 입력:

**BGM 선택 (필수):**
Type A: {번호} 선택
Type B: {번호} 선택
Type C: {번호} 선택

**추가 요청 (선택):**
- "TTS 다시" → Phase B1 재실행
- "BGM 다시" → Phase B2 재실행
- "진행" → Phase C (claude.ai/design 안내) 시작
- "취소" → 파이프라인 중단
```

### 사용자 응답 처리

| 응답 | 오케스트레이터 행동 |
|------|-------------------|
| BGM 타입별 번호 선택 + "진행" | `flags.json` bgm_selected 갱신 → Phase C 시작 |
| "TTS 다시" | clova-narrator-v3 또는 elevenlabs-narrator-v3 재실행 |
| "BGM 다시" | sound-director-v3 재실행 |
| "취소" | 중단 보고 |

### 다음 Phase 진행 조건
- BGM 3타입 각 1개 선택 완료
- `gate2_status: "passed"` 갱신
- Phase C (upload_guide.md 생성 + gate_3 생성) 시작

---

## GATE 3 — claude.ai/design 작업 완료 확인

### 생성자
오케스트레이터 직접 생성 (upload_guide.md 생성과 동시)

### 파일 경로
`_workspace/gates/gate_3_checklist.md`

### 체크리스트 형식

```markdown
# GATE 3 체크리스트 — claude.ai/design 작업 완료 확인

## 업로드 가이드
상세 절차: `_workspace/guides/upload_guide.md`

## 수행 항목 확인
- [ ] claude.ai/design 접속 완료
- [ ] 새 프로젝트 생성 완료
- [ ] 필수 파일 5개 업로드 완료:
  - [ ] narration_script.md
  - [ ] scene_plan.md
  - [ ] claude_design_guide.md
  - [ ] prompt_output_format.md
  - [ ] project_brief.md
- [ ] Claude Design AI에게 prompt.md 생성 요청 완료
- [ ] Remotion JSON 스크립트 별도 저장 완료
- [ ] prompt.md 다운로드 후 `_workspace/04_assets/prompt.md` 저장 완료

## 응답 방법
이 파일을 열어 아래 중 하나를 입력:
- "완료" 또는 "진행" → Phase D (Pixabay 수집) 시작
- "취소" → 파이프라인 중단
```

### 사용자 응답 처리

| 응답 | 오케스트레이터 행동 |
|------|-------------------|
| "완료" / "진행" | `_workspace/04_assets/prompt.md` 존재 확인 → Phase D 시작 |
| prompt.md 미존재 | 저장 경로 재안내 (`_workspace/04_assets/prompt.md`) |
| "취소" | 중단 보고 |

### 다음 Phase 진행 조건
- `_workspace/04_assets/prompt.md` 파일 존재 확인
- `gate3_status: "passed"` 갱신
- Phase D (media-asset-director-v3 실행) 시작

---

## GATE 4a — Pixabay 수집물 검토 (적합/부적합 분류)

### 생성자
`media-asset-director-v3` (Phase D1 완료 후)

### 파일 경로
`_workspace/gates/gate_4a_checklist.md`

### 체크리스트 형식

```markdown
# GATE 4a 체크리스트 — Pixabay 수집물 검토

## 수집 결과 요약
- 이미지: {N}개 (`_workspace/04_assets/pixabay/images/`)
- 영상: {N}개 (`_workspace/04_assets/pixabay/videos/`)
- 상세 목록: `_workspace/04_assets/pixabay/pixabay_list.md`

## 슬롯별 검토 표
| Code | Scene | Type | Pixabay 파일 | 적합 여부 |
|------|-------|------|-------------|---------|
| MD-001 | S01 Opening | VIDEO | opening_nature.mp4 | ☐ 적합 / ☐ 부적합 |
| MD-002 | S02 Question | STILL | question_bg.jpg | ☐ 적합 / ☐ 부적합 |
| ... | | | | |

## 응답 방법
각 슬롯의 적합/부적합 체크 후:
- "진행" → GATE 4a 통과: 부적합 슬롯 → Gemini 생성 (D2: STILL, D3: VIDEO)
- "Pixabay 다시" → Phase D1 재실행
- "취소" → 파이프라인 중단
```

### 사용자 응답 처리

| 응답 | 오케스트레이터 행동 |
|------|-------------------|
| "진행" | 부적합 STILL 슬롯 목록 추출 → Phase D2 시작 |
| "Pixabay 다시" | Phase D1 재실행 |
| "취소" | 중단 보고 |

### 다음 Phase 진행 조건
- 부적합 슬롯 목록 확정
- `gate4a_status: "passed"` 갱신
- 부적합 STILL → Phase D2 / 부적합 VIDEO → Phase D3 (D2 완료 후)

---

## GATE 4b — Gemini 이미지 검증

### 생성자
`media-asset-director-v3` (Phase D2 완료 후)

### 파일 경로
`_workspace/gates/gate_4b_checklist.md`

### 체크리스트 형식

```markdown
# GATE 4b 체크리스트 — Gemini 이미지 검증

## 생성 결과
- 이미지: {N}개 (`_workspace/04_assets/generated/images/`)

## 슬롯별 검토
| Code | Scene | 생성 파일 | 검토 |
|------|-------|---------|------|
| MD-XXX | {씬} | generated_001.png | ☐ 확정 / ☐ 재생성 요청 |

## 응답 방법
- "진행" → GATE 4b 통과: Phase D3 (Gemini 영상 생성) 시작
- "MD-XXX 재생성" → 해당 슬롯 이미지 재생성 (프롬프트 단순화 1회)
- "취소" → 파이프라인 중단
```

### 사용자 응답 처리

| 응답 | 오케스트레이터 행동 |
|------|-------------------|
| "진행" | `gate4b_status: "passed"` → Phase D3 시작 |
| "MD-XXX 재생성" | 해당 슬롯만 Gemini 이미지 재생성 → 재검토 |
| "취소" | 중단 보고 |

---

## GATE 4c — Gemini 영상 검증

### 생성자
`media-asset-director-v3` (Phase D3 완료 후)

### 파일 경로
`_workspace/gates/gate_4c_checklist.md`

### 체크리스트 형식

```markdown
# GATE 4c 체크리스트 — Gemini 영상 검증

## 생성 결과
- 영상: {N}개 (`_workspace/04_assets/generated/videos/`)

## 슬롯별 검토
| Code | Scene | 생성 파일 | 검토 |
|------|-------|---------|------|
| MD-XXX | {씬} | generated_001.mp4 | ☐ 확정 / ☐ 재생성 요청 |

## 응답 방법
- "진행" → GATE 4c 통과: Phase E (미디어 통합 가이드) 시작
- "MD-XXX 재생성" → 해당 슬롯 영상 재생성 (해상도 축소 1회)
- "취소" → 파이프라인 중단
```

### 사용자 응답 처리

| 응답 | 오케스트레이터 행동 |
|------|-------------------|
| "진행" | `gate4c_status: "passed"` → Phase E 시작 (media_integration_guide.md 생성) |
| "MD-XXX 재생성" | 해당 슬롯만 Gemini 영상 재생성 → 재검토 |
| "취소" | 중단 보고 |

---

## 공통 취소 처리

어느 GATE에서든 "취소" 응답 시:
1. 현재까지 생성된 모든 산출물 보존 (`_workspace/` 유지)
2. 오케스트레이터 채팅으로 중단 보고:
   - 중단 GATE 번호
   - 보존된 산출물 경로 목록
   - 재개 방법 안내 ("재개하려면 해당 GATE 파일에 '진행' 입력")
