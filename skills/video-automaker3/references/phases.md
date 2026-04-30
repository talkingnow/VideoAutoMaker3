# VideoAutoMaker v3 — Phase 상세 절차 레퍼런스

## v2 vs v3 핵심 차이 요약

| 항목 | v2 | v3 |
|------|----|----|
| 음성 생성 | ElevenLabs TTS | CLOVA (기본) / ElevenLabs (선택) |
| 영상 생성 | Wan 2.2 (로컬 GPU 자동) | claude.ai/design (웹, 사용자 업로드) |
| 이미지/영상 보조 | 없음 | Pixabay(이미지+영상) + Gemini API |
| 영상 조립 | FFmpeg 자동 | claude.ai/design → Remotion 렌더링 |
| Writers' Room | 삼각 토론 필수 | 선택적 (`has_writers_room` 플래그) |
| BGM 수집 | Freesound 후보 다수 | 15개 (3타입 × 5개) + SFX 5개 |
| GPU 인프라 | 4-GPU FSDP 클러스터 필요 | 불필요 |

---

## Phase 0 — 옵션 선택

| 항목 | 내용 |
|------|------|
| **담당** | 오케스트레이터 (직접 처리) |
| **입력** | 사용자 선택 (채팅 대화) |
| **출력** | `_workspace/flags.json` 초기화 |
| **완료 조건** | TTS 엔진 + Writers' Room 여부 선택 완료, flags.json 생성 |
| **GATE** | 없음 |

### 절차
1. `VideoAutoMaker/user_input/script/` 탐색 → 스크립트 파일 확인
2. `_workspace/` 존재 여부 → 모드 결정 (초기/새 실행/부분 재실행)
3. 사용자에게 TTS 엔진 선택 (A: CLOVA / B: ElevenLabs)
4. 사용자에게 Writers' Room 여부 선택 (ON / OFF)
5. 선택 결과 반영 `flags.json` 초기화
6. 스크립트 → `_workspace/00_input/script.md` 복사

---

## Phase A — Pre-production (스크립트 분석·장면 계획)

### [Writers' Room OFF] — 기본

| 항목 | 내용 |
|------|------|
| **담당 에이전트** | `script-analyzer-v3` |
| **모델** | Opus 4.7 |
| **스킬** | `hook-writing` |
| **입력** | `_workspace/00_input/script.md` |
| **출력** | `_workspace/01_scenes/scene_plan.md` |
|          | `_workspace/02_script/narration_script.md` |
|          | `_workspace/guides/claude_design_reference/project_brief.md` |
| **완료 조건** | 3개 파일 생성 완료 |
| **GATE 파일** | `_workspace/gates/gate_1_checklist.md` |

**Phase A 시작 전 오케스트레이터 자동 처리:**
- 정적 템플릿 2종 복사:
  - `claude_design_guide.md` → `_workspace/guides/claude_design_reference/`
  - `prompt_output_format.md` → `_workspace/guides/claude_design_reference/`

**script-analyzer-v3 작업 내용:**
1. 스크립트 분석 (주제, 타겟, 길이, 구조)
2. 수정 제안 (발음·낭독 최적화, 불필요한 구어체 제거)
3. 장면 분해 (도입/질문/통계/전환/마무리 흐름)
4. 타이밍 산출 (장면별 예상 길이)
5. 미디어 asset 방향 힌트 (각 장면 성격)
6. `project_brief.md` 작성 (Claude Design AI 업로드용)
7. `gate_1_checklist.md` 생성

### [Writers' Room ON]

| 항목 | 내용 |
|------|------|
| **담당 에이전트** | `content-strategist-v3` (A1) → `scriptwriter-v3` (A2) → `scene-planner-v3` (A3) |
| **모델** | A1: Opus 4.7 / A2: Sonnet 4.6 / A3: Sonnet 4.6 |
| **스킬** | A2: `hook-writing` |
| **입력** | `_workspace/00_input/script.md` |
| **출력 (A1)** | `_workspace/01_strategy/strategy_brief.md` |
| **출력 (A2)** | `_workspace/02_script/narration_script.md` |
| **출력 (A3)** | `_workspace/01_scenes/scene_plan.md` + `project_brief.md` |
| **완료 조건** | scene-planner-v3가 `gate_1_checklist.md` 생성 |
| **GATE 파일** | `_workspace/gates/gate_1_checklist.md` |

**A3(scene-planner-v3) project_brief.md 포함 항목:**
- 기본 정보 (프로젝트명, 목적, 타겟, 플랫폼)
- 브랜드 정보 (브랜드명, 컬러, 키워드)
- 핵심 메시지 (1~2문장)
- 시각 톤 방향 (분위기, 색감, 금지 요소)
- 장면 구성 요약표 (씬 번호, 나레이션 요약, 장면 성격)
- 특이사항

---

## GATE 1 — 대본·장면 계획 승인

GATE 처리 상세: `gates.md` 참조

---

## Phase B — Audio (TTS + BGM/SFX, GATE 1 통과 후 병렬)

### Phase B1 — TTS 생성

| 항목 | 내용 |
|------|------|
| **담당 에이전트 (CLOVA)** | `clova-narrator-v3` |
| **담당 에이전트 (ElevenLabs)** | `elevenlabs-narrator-v3` |
| **모델** | Haiku 4.5 |
| **스킬 (CLOVA)** | `clova-tts` |
| **스킬 (ElevenLabs)** | `elevenlabs-tts` |
| **입력** | `_workspace/02_script/narration_script.md` + `_workspace/01_scenes/scene_plan.md` |
| **출력** | `_workspace/03_audio/scene_NNN.wav` (장면별) |
|          | `_workspace/03_audio/narration_manifest.json` |
| **병렬 한도** | CLOVA: 최대 10 (100ms 간격 엄수) / ElevenLabs: 최대 5 |
| **완료 조건** | 모든 장면 WAV 생성 + narration_manifest.json 생성 |

### Phase B2 — BGM/SFX 수집

| 항목 | 내용 |
|------|------|
| **담당 에이전트** | `sound-director-v3` |
| **모델** | Sonnet 4.6 |
| **스킬** | `freesound` |
| **입력** | `_workspace/01_scenes/scene_plan.md` (분위기 참고) |
| **출력** | `_workspace/03_audio/bgm_candidates/typeA/` (5개) |
|          | `_workspace/03_audio/bgm_candidates/typeB/` (5개) |
|          | `_workspace/03_audio/bgm_candidates/typeC/` (5개) |
|          | `_workspace/03_audio/sfx_candidates/` (5개) |
|          | `_workspace/03_audio/sound_manifest_v3.json` |
| **완료 조건** | 15개 BGM + 5개 SFX 수집 완료 |

**B1, B2 병렬 실행.** 두 에이전트 모두 완료 후 오케스트레이터가 `gate_2_checklist.md` 직접 생성.

---

## GATE 2 — 음성·BGM/SFX 검토 + 타입별 BGM 선택

GATE 처리 상세: `gates.md` 참조

---

## Phase C — claude.ai/design 업로드 안내 (사용자 직접)

| 항목 | 내용 |
|------|------|
| **담당** | 오케스트레이터 (가이드 생성) + 사용자 (직접 업로드) |
| **입력** | `_workspace/guides/claude_design_reference/` 전체 + `narration_script.md`, `scene_plan.md`, `scene_NNN.wav` 전체 |
| **출력** | `_workspace/guides/upload_guide.md` (오케스트레이터 생성) |
|          | `_workspace/04_assets/prompt.md` (사용자 저장) |
| **완료 조건** | 사용자가 prompt.md를 `_workspace/04_assets/prompt.md`에 저장 후 GATE 3 확인 |
| **GATE 파일** | `_workspace/gates/gate_3_checklist.md` |

**Claude Design AI 요청 절차 (2단계):**

**Step 1 — 영상 먼저 생성:**
1. `claude.ai/design` 접속 → 새 프로젝트
2. 문서 5개 + `_workspace/03_audio/scene_NNN.wav` 전 장면 업로드
   - 오디오 업로드로 AI가 각 장면 길이·분위기를 직접 파악 → 타이밍 정확도 향상
3. AI에게 영상 생성 요청:
   > "나레이션 대본과 오디오 파일을 기반으로 영상을 생성해주세요."
4. 영상 미리보기 확인

**Step 2 — 장면별 미디어 프롬프트 생성:**
5. 영상 완료 후 이어서 요청:
   > "각 장면별로 필요한 이미지/영상 소스 프롬프트를 prompt.md로 생성해주세요. prompt_output_format.md 형식을 따르세요."
6. Remotion JSON 스크립트 별도 저장
7. prompt.md → `_workspace/04_assets/prompt.md` 저장

---

## GATE 3 — Claude Design 작업 완료 + prompt.md 저장 확인

GATE 처리 상세: `gates.md` 참조

---

## Phase D1 — Pixabay 이미지·영상 수집 (GATE 3 통과 후)

| 항목 | 내용 |
|------|------|
| **담당 에이전트** | `media-asset-director-v3` |
| **모델** | Sonnet 4.6 |
| **스킬** | `pixabay-v3` |
| **입력** | `_workspace/04_assets/prompt.md` |
| **출력** | `_workspace/04_assets/pixabay/images/` |
|          | `_workspace/04_assets/pixabay/videos/` |
|          | `_workspace/04_assets/pixabay/pixabay_list.md` |
| **완료 조건** | 슬롯별 수집 완료 + pixabay_list.md 생성 |
| **GATE 파일** | `_workspace/gates/gate_4a_checklist.md` |

**이중 검색 전략:**
- VIDEO 슬롯: 영상 우선 검색 + 이미지도 병행 (fallback 확보)
- STILL 슬롯: 이미지 우선 검색 + 영상도 병행 (선택지 제공)

---

## GATE 4a — Pixabay 수집물 검토 (적합/부적합 분류)

GATE 처리 상세: `gates.md` 참조

---

## Phase D2 — Gemini 이미지 생성 (GATE 4a 부적합 STILL 슬롯)

| 항목 | 내용 |
|------|------|
| **담당 에이전트** | `media-asset-director-v3` (연속 진행) |
| **스킬** | `gemini-generate` |
| **입력** | `_workspace/04_assets/prompt.md` + GATE 4a 부적합 목록 |
| **출력** | `_workspace/04_assets/generated/images/` |
| **완료 조건** | 부적합 STILL 슬롯 전체 이미지 생성 완료 |
| **GATE 파일** | `_workspace/gates/gate_4b_checklist.md` |

---

## GATE 4b — Gemini 이미지 검증 (재생성 요청 가능)

---

## Phase D3 — Gemini 영상 생성 (GATE 4a 부적합 VIDEO 슬롯)

| 항목 | 내용 |
|------|------|
| **담당 에이전트** | `media-asset-director-v3` (연속 진행) |
| **스킬** | `gemini-generate` |
| **입력** | `_workspace/04_assets/prompt.md` + GATE 4a 부적합 목록 |
| **출력** | `_workspace/04_assets/generated/videos/` |
| **완료 조건** | 부적합 VIDEO 슬롯 전체 영상 생성 완료 |
| **GATE 파일** | `_workspace/gates/gate_4c_checklist.md` |

---

## GATE 4c — Gemini 영상 검증 (재생성 요청 가능)

---

## Phase E — claude.ai/design 미디어 통합 (사용자 직접)

| 항목 | 내용 |
|------|------|
| **담당** | 오케스트레이터 (가이드 생성) + 사용자 (직접 업로드) |
| **출력** | `_workspace/guides/media_integration_guide.md` |
| **완료 조건** | 사용자가 claude.ai/design에서 영상 미리보기·검수 완료 |
| **GATE** | 없음 (사용자 자율 진행) |

---

## Phase F — 최종 완성 (사용자 직접)

| 항목 | 내용 |
|------|------|
| **담당** | 오케스트레이터 (가이드 생성) + 사용자 |
| **출력** | `_workspace/guides/final_guide.md` (CapCut BGM 편집 체크리스트) |
| **완료 조건** | 사용자가 최종 영상 + BGM/SFX 믹싱 완료 |
| **GATE** | 없음 |

---

## Phase G — 완료 보고

| 항목 | 내용 |
|------|------|
| **담당** | 오케스트레이터 (직접 처리) |
| **출력** | 산출물 목록 + 생성 통계 채팅 보고 |
| **완료 조건** | 보고 완료 |
| **GATE** | 없음 |

---

## 디렉토리 구조 참고

```
VideoAutoMaker/user_input/script/    ← 입력 스크립트 (고정)
_workspace/
├── 00_input/script.md
├── 01_scenes/scene_plan.md
├── 01_strategy/strategy_brief.md    ← Writers' Room ON 시
├── 02_script/narration_script.md
├── 03_audio/
│   ├── scene_NNN.wav
│   ├── narration_manifest.json
│   ├── bgm_candidates/
│   │   ├── typeA/  (5개)
│   │   ├── typeB/  (5개)
│   │   └── typeC/  (5개)
│   ├── sfx_candidates/  (5개)
│   └── sound_manifest_v3.json
├── 04_assets/
│   ├── prompt.md
│   ├── pixabay/
│   │   ├── images/
│   │   ├── videos/
│   │   └── pixabay_list.md
│   └── generated/
│       ├── images/
│       └── videos/
├── guides/
│   ├── upload_guide.md
│   ├── media_integration_guide.md
│   ├── final_guide.md
│   └── claude_design_reference/
│       ├── claude_design_guide.md     ← 정적 템플릿 복사본
│       ├── prompt_output_format.md    ← 정적 템플릿 복사본
│       └── project_brief.md           ← script-analyzer-v3 생성
├── gates/
│   ├── gate_1_checklist.md
│   ├── gate_2_checklist.md
│   ├── gate_3_checklist.md
│   ├── gate_4a_checklist.md
│   ├── gate_4b_checklist.md
│   └── gate_4c_checklist.md
└── flags.json
```
