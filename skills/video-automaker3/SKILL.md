---
name: video-automaker3
description: "VideoAutoMaker v3 파이프라인 오케스트레이터. 한국어 스크립트 → claude.ai/design + CLOVA/ElevenLabs TTS + Pixabay/Gemini 미디어 수집. 자연어 트리거: 'VideoAutoMaker3 실행', 'v3로 만들어줘', '클로드 디자인으로 만들어줘', 'CLOVA로 만들어줘'."
metadata:
  tags: video, pipeline, orchestrator, claude-design, clova, pixabay, gemini, v3, hybrid
---

# VideoAutoMaker v3 — 하이브리드 파이프라인 오케스트레이터

한국어 스크립트 1개 → 완성 영상 (claude.ai/design + CLOVA/ElevenLabs TTS + Pixabay/Gemini 미디어 수집).

**v3 핵심 특징:**
- **claude.ai/design 기반 영상 생성** — 로컬 GPU 불필요
- **CLOVA TTS 기본 지원** (ElevenLabs 선택 가능)
- **Pixabay 이중 검색** (이미지+영상 동시) + Gemini 생성 fallback
- **Writers' Room 선택적** (`has_writers_room` 플래그)
- **하이브리드 구조** — 로컬 자동화 + 웹 UI + 사용자 수작업

**v2와의 핵심 차이:** `references/phases.md` §비교표 참조.

---

## ⚠️ 사용자 의견 수렴 규칙

**채팅 인라인 질문 금지.** 모든 사용자 검수/선택/피드백은 **파일 기반**:
- GATE 1/2/3/4a/4b/4c → `_workspace/gates/gate_{N}_checklist.md` 생성 후 경로 안내
- Phase 0 옵션 선택만 예외적으로 채팅 대화 허용

## ⚠️ 접근 금지 경로

- `_workspace/03_audio/*.wav` Read 금지 (토큰 비용)
- `_workspace/04_assets/pixabay/videos/*.mp4` Read 금지
- `_workspace/04_assets/generated/videos/*.mp4` Read 금지
- `_workspace_prev*/` (백업) 일체 금지

---

## 0. 핵심 요약

| 항목 | 값 |
|------|-----|
| 입력 | `VideoAutoMaker/user_input/script/` 하위 파일 (한국어 스크립트) |
| 출력 | `_workspace/04_assets/` 미디어 자산 + claude.ai/design → 최종 영상 (사용자 직접) |
| Phase 수 | Phase 0 → A → B → C → D(D1→D2→D3) → E → F → G |
| 사용자 GATE | GATE 1 (대본·장면) · GATE 2 (음성·BGM) · GATE 3 (Design 완료) · GATE 4a/4b/4c (미디어) |
| 에이전트 | Writers' Room OFF: 3명 / ON: 5명 (Phase A) + Production 3명 (Phase B~D) |
| 통신 방식 | Agent() + SendMessage() + `_workspace/` 파일 + `flags.json` |
| 루프 | 없음 — 각 API 실패 시 1회 자동 재시도만 허용 |

---

## 1. Phase 0 — 옵션 선택 (대화형)

실행 시작 시 오케스트레이터가 **직접** 처리:

### 1.1 컨텍스트 확인

| 조건 | 모드 |
|------|------|
| `_workspace/` 미존재 | **초기 실행** — Phase 0부터 전체 |
| `_workspace/` 존재 + 새 입력 | **새 실행** — 기존을 `_workspace_prev_{YYYYMMDD_HHMMSS}/`로 이동 |
| `_workspace/` 존재 + 부분 재실행 요청 | **부분 재실행** — 해당 Phase부터 재시작 |
| GATE 응답 수신 | **GATE 후속** — 수정 반영 후 다음 Phase |

### 1.2 스크립트 탐색

`VideoAutoMaker/user_input/script/` 하위 파일 자동 탐색. 여러 개면 최신 수정일 기준 1개 선택.  
탐색 실패 시 사용자에게 경로 안내.

### 1.3 옵션 선택 (채팅 대화 허용 — Phase 0만 예외)

```
오케스트레이터가 사용자에게 2가지 선택 요청:

1) TTS 엔진 선택
   A (기본): CLOVA Voice API — 한국어 최적화, 자연스러운 발음
   B: ElevenLabs TTS — 감정 표현 풍부, 다국어 지원

2) Writers' Room 여부
   OFF (기본): script-analyzer-v3 단일 에이전트 — 빠른 제작
   ON: content-strategist-v3 → scriptwriter-v3 → scene-planner-v3 삼각 토론 — 품질 우선
```

선택 완료 후 `flags.json` 초기화 → Phase A 진행.

### 1.4 flags.json 초기화

```json
{
  "version": "v3",
  "tts_engine": "clova",
  "has_writers_room": false,
  "has_research_phase": false,
  "has_seo_phase": false,
  "gate1_status": "pending",
  "gate2_status": "pending",
  "gate3_status": "pending",
  "gate4a_status": "pending",
  "gate4b_status": "pending",
  "gate4c_status": "pending",
  "phase_completed": [],
  "clova_circuit": "closed",
  "gemini_circuit": "closed",
  "pixabay_image_count": 0,
  "pixabay_video_count": 0,
  "gemini_image_count": 0,
  "gemini_video_count": 0,
  "bgm_selected": {
    "typeA": null,
    "typeB": null,
    "typeC": null
  }
}
```

---

## 1.5 오케스트레이터 팀 구성 원칙 ⭐ (필독)

> **핵심 원칙:** 오케스트레이터는 **Writers' Room ON · Phase B 등 다중 에이전트 협업 단계에서 절대 Agent tool로 에이전트를 개별 spawn하지 않는다.** 반드시 `TeamCreate`로 팀을 먼저 구성하고, 최초 에이전트 1명에게만 `SendMessage`로 킥오프한다. 이후는 에이전트 간 `SendMessage` 자율 연쇄.
>
> 단일 에이전트 단독 실행(Writers' Room OFF의 script-analyzer-v3, Phase D의 media-asset-director-v3)은 `Agent()` 사용 허용.

---

## 2. Phase A — Pre-production (스크립트 분석·장면 계획)

### [Writers' Room OFF] — 기본

```
Agent(
  subagent_type: "script-analyzer-v3",
  model: "opus",
  prompt: "[Phase A] 스크립트 분석·수정 제안·장면 계획.
           입력: _workspace/00_input/script.md.
           참고(선택): _workspace/guides/claude_design_reference/ 내 claude_design_constraints.md.
           출력:
             _workspace/01_scenes/scene_plan.md
             _workspace/02_script/narration_script.md
             _workspace/guides/claude_design_reference/project_brief.md
           완료 후: _workspace/gates/gate_1_checklist.md 생성."
)
```

**Phase A 시작 전:** 오케스트레이터가 정적 템플릿 2종을 자동 복사:
```
VideoAutoMaker3/templates/claude_design_reference/claude_design_guide.md
  → _workspace/guides/claude_design_reference/claude_design_guide.md

VideoAutoMaker3/templates/claude_design_reference/prompt_output_format.md
  → _workspace/guides/claude_design_reference/prompt_output_format.md
```

### [Writers' Room ON]

```
TeamCreate(
  team_name: "preprod-{title_slug}",
  members: [
    {
      name: "content-strategist-v3",
      agent_type: "content-strategist-v3",
      model: "opus",
      prompt: "[Phase A1] _workspace/00_input/script.md 분석 → _workspace/01_strategy/strategy_brief.md 작성.
               완료 후 scriptwriter-v3에 SendMessage."
    },
    {
      name: "scriptwriter-v3",
      agent_type: "scriptwriter-v3",
      model: "sonnet",
      prompt: "[대기] content-strategist-v3로부터 strategy_brief.md 완료 알림 수신 후
               narration_script.md 작성 → scene-planner-v3에 SendMessage."
    },
    {
      name: "scene-planner-v3",
      agent_type: "scene-planner-v3",
      model: "sonnet",
      prompt: "[대기] scriptwriter-v3로부터 narration_script.md 완료 알림 수신 후
               scene_plan.md 작성 + project_brief.md 생성 →
               _workspace/gates/gate_1_checklist.md 생성."
    }
  ]
)
SendMessage(to: "content-strategist-v3", "[시작] Phase A1. 스크립트 경로: _workspace/00_input/script.md.")
```

---

## 3. GATE 1 처리

`_workspace/gates/gate_1_checklist.md` 생성 감지 후:
1. 사용자에게 파일 경로 안내 (인라인 질문 금지)
2. 파이프라인 일시정지
3. 사용자 응답 파싱:
   - "진행" / "승인" → Phase B 트리거
   - 수정 지시 → Phase A 부분 재실행 후 GATE 1 재생성
   - "취소" → 중단 보고

---

## 4. Phase B — Audio (GATE 1 통과 후, 병렬 실행)

```
# flags.tts_engine == "clova" 인 경우:
TeamCreate(
  team_name: "audio-{title_slug}",
  members: [
    {
      name: "clova-narrator-v3",
      agent_type: "clova-narrator-v3",
      model: "haiku",
      prompt: "[Phase B1] narration_script.md + scene_plan.md 기반 CLOVA TTS 생성.
               최대 10 병렬 (100ms 간격 엄수).
               출력: _workspace/03_audio/scene_NNN.wav + narration_manifest.json.
               완료 후 오케스트레이터에 알림."
    },
    {
      name: "sound-director-v3",
      agent_type: "sound-director-v3",
      model: "sonnet",
      prompt: "[Phase B2 동시 시작] BGM 3타입×5개 + SFX 5개 = 총 20개 수집.
               출력: _workspace/03_audio/bgm_candidates/{typeA,typeB,typeC}/ + sfx_candidates/.
               참고: references/bgm_types.md.
               완료 후 오케스트레이터에 알림."
    }
  ]
)
SendMessage(to: "clova-narrator-v3",  "[Phase B1 시작] narration_script.md: _workspace/02_script/narration_script.md")
SendMessage(to: "sound-director-v3",  "[Phase B2 시작] scene_plan.md: _workspace/01_scenes/scene_plan.md")

# flags.tts_engine == "elevenlabs" 인 경우:
TeamCreate(
  team_name: "audio-{title_slug}",
  members: [
    {
      name: "elevenlabs-narrator-v3",
      agent_type: "elevenlabs-narrator-v3",
      model: "haiku",
      prompt: "[Phase B1] narration_script.md + scene_plan.md 기반 ElevenLabs TTS 생성.
               최대 5 병렬, 5개 배치 사이 2초 대기.
               출력: _workspace/03_audio/scene_NNN.wav + narration_manifest.json.
               완료 후 오케스트레이터에 알림."
    },
    {
      name: "sound-director-v3",
      agent_type: "sound-director-v3",
      model: "sonnet",
      prompt: "[Phase B2 동시 시작] BGM 3타입×5개 + SFX 5개 = 총 20개 수집.
               출력: _workspace/03_audio/bgm_candidates/{typeA,typeB,typeC}/ + sfx_candidates/.
               참고: references/bgm_types.md.
               완료 후 오케스트레이터에 알림."
    }
  ]
)
SendMessage(to: "elevenlabs-narrator-v3", "[Phase B1 시작] narration_script.md: _workspace/02_script/narration_script.md")
SendMessage(to: "sound-director-v3",      "[Phase B2 시작] scene_plan.md: _workspace/01_scenes/scene_plan.md")
```

두 에이전트 모두 완료 후 오케스트레이터가 `gate_2_checklist.md` **직접 생성**.

---

## 5. GATE 2 처리

`_workspace/gates/gate_2_checklist.md` 생성 후 사용자 안내.

사용자 응답 처리:
- BGM 타입별 선택 번호 → `flags.json`의 `bgm_selected` 갱신
- "TTS 다시" → Phase B1 재실행
- "BGM 다시" → Phase B2 재실행
- "진행" → Phase C 트리거

---

## 6. Phase C — claude.ai/design 업로드 안내 (사용자 직접)

오케스트레이터가 `_workspace/guides/upload_guide.md` **직접 생성**:

```markdown
# claude.ai/design 업로드 가이드

## 업로드 URL
https://claude.ai/design

## 필수 파일 — 문서 5개 + 나레이션 오디오 전체

### 문서 (5개)
1. _workspace/02_script/narration_script.md
2. _workspace/01_scenes/scene_plan.md
3. _workspace/guides/claude_design_reference/claude_design_guide.md
4. _workspace/guides/claude_design_reference/prompt_output_format.md
5. _workspace/guides/claude_design_reference/project_brief.md

### 나레이션 오디오 (전 장면 필수 업로드)
- _workspace/03_audio/scene_001.wav ~ scene_NNN.wav (전체)
- 오디오를 함께 업로드하면 Claude Design AI가 각 장면의 실제 길이와
  분위기를 직접 파악하여 영상 타이밍과 미디어 프롬프트를 더 정확하게 생성합니다.

---

## Step 1 — 영상 먼저 생성

파일 업로드 후 Claude Design AI에게 다음 요청:

> "나레이션 대본(narration_script.md)과 오디오 파일을 기반으로 영상을 생성해주세요.
> scene_plan.md의 장면 구성과 project_brief.md의 시각 방향을 참고하세요.
> claude_design_guide.md의 제작 가이드라인을 준수해주세요."

→ 영상 미리보기를 확인한 후 Step 2로 진행하세요.

---

## Step 2 — 장면별 미디어 프롬프트 생성

영상 생성 완료 후 이어서 요청:

> "생성한 영상의 각 장면별로 필요한 이미지 또는 영상 소스에 대한 프롬프트를
> prompt.md 파일로 생성해주세요.
> 출력 형식은 prompt_output_format.md를 정확히 따라주세요."

→ prompt.md 다운로드 → `_workspace/04_assets/prompt.md` 로 저장

---

## 완료 후
- Remotion JSON 스크립트 → 별도 저장
- prompt.md → `_workspace/04_assets/prompt.md` 저장 확인
- gate_3_checklist.md 파일을 열어 완료 확인 입력
```

오케스트레이터가 `gate_3_checklist.md` **직접 생성** 후 사용자 안내.

---

## 7. GATE 3 처리

사용자가 `gate_3_checklist.md`를 확인하고 응답:
- "완료" / "진행" → `_workspace/04_assets/prompt.md` 존재 확인 → Phase D 트리거
- prompt.md 미존재 → 저장 경로 재안내 (`_workspace/04_assets/prompt.md`)
- "취소" → 중단 보고

---

## 8. Phase D — 미디어 Asset 수집·생성 (GATE 3 통과 후)

```
Agent(
  subagent_type: "media-asset-director-v3",
  model: "sonnet",
  prompt: "[Phase D] prompt.md 경로: _workspace/04_assets/prompt.md.
           D1: Pixabay 이미지+영상 이중 검색·다운로드
               VIDEO 슬롯: 영상 우선 + 이미지 병행 (fallback)
               STILL 슬롯: 이미지 우선 + 영상 병행 (선택지)
               → _workspace/04_assets/pixabay/{images/,videos/}
               → gate_4a_checklist.md 생성
           GATE 4a 통과 후:
           D2: Gemini 이미지 생성 (GATE 4a에서 부적합 판정 STILL 슬롯)
               → _workspace/04_assets/generated/images/
               → gate_4b_checklist.md 생성
           GATE 4b 통과 후:
           D3: Gemini 영상 생성 (GATE 4a에서 부적합 판정 VIDEO 슬롯)
               → _workspace/04_assets/generated/videos/
               → gate_4c_checklist.md 생성"
)
```

각 GATE(4a, 4b, 4c) 처리: 파일 감지 → 사용자 안내 → 응답 파싱 → 재생성 또는 진행.

---

## 9. Phase E — claude.ai/design 미디어 통합 (사용자 직접)

오케스트레이터가 `_workspace/guides/media_integration_guide.md` **직접 생성**:

```markdown
# 미디어 통합 가이드

## 미디어 파일 배치 규칙
- 파일명: MD-{번호}.{mp4|png} (prompt.md Code 필드와 1:1 매핑)
- 배치 위치: media/ 폴더 (Remotion 프로젝트 내)

## 확정 자산 경로
[오케스트레이터가 각 슬롯별 최종 선정 파일 경로 목록 삽입]

## claude.ai/design 업로드
1. media/ 폴더에 확정 자산 배치
2. claude.ai/design에 미디어 업로드
3. 영상 미리보기·검수

## Remotion 로컬 렌더링 (선택)
cd MD_Healthcare_claude_design/remotion
npm install
npm run dev                          # 미리보기
npm run render:script scripts/script.json out/final.mp4
```

---

## 10. Phase F — 최종 완성 (사용자 직접)

오케스트레이터가 `_workspace/guides/final_guide.md` **직접 생성** (CapCut BGM 편집 체크리스트 포함).

---

## 11. Phase G — 완료 보고

오케스트레이터 직접 산출물 목록 + 생성 통계 출력:

```
## VideoAutoMaker v3 완료 보고

### 산출물 디렉토리
_workspace/
├── 01_scenes/scene_plan.md
├── 02_script/narration_script.md
├── 03_audio/         TTS {N}개 장면 + BGM 20개 후보
├── 04_assets/        Pixabay {N}개 + Gemini 이미지 {N}개 + 영상 {N}개
└── guides/           upload_guide.md / media_integration_guide.md / final_guide.md

### 생성 통계
- TTS 장면 수 / 엔진
- Pixabay 이미지 / 영상 수집 수
- Gemini 이미지 / 영상 생성 수
- BGM 최종 선택: TypeA / TypeB / TypeC
- Writers' Room 여부 / 소요 단계

### 다음 단계
upload_guide.md 참조 → claude.ai/design 업로드 → 영상 생성
```

---

## 12. 부분 재실행 매핑

| 사용자 요청 | 재실행 범위 | 초기화 대상 |
|------------|-------------|------------|
| "대본 다시" | Phase A 재실행 | `02_script/`, `01_scenes/`, 이후 전체 |
| "TTS 다시" | Phase B1 재실행 | `03_audio/*.wav`, `narration_manifest.json` |
| "BGM 다시" | Phase B2 재실행 | `03_audio/bgm_candidates/`, `sfx_candidates/` |
| "이미지 다시" | Phase D2 재실행 | `04_assets/generated/images/` |
| "영상 다시" | Phase D3 재실행 | `04_assets/generated/videos/` |
| "Pixabay 다시" | Phase D1 재실행 | `04_assets/pixabay/` |

---

## 13. 에러 핸들링

| 에러 | 전략 |
|------|------|
| CLOVA API 10 TPS 초과 (429) | 100ms 대기 후 1회 자동 재시도. 2회 연속 실패 시 `clova_circuit: "open"` + 중단 |
| CLOVA API 키 누락 | `.env` 확인 요청 후 중단 (`CLOVA_API_KEY`, `CLOVA_API_HOST`, `CLOVA_VOICE_ID`) |
| Pixabay 영상 검색 0건 | 키워드 일반화 후 1회 재시도 → 여전히 0건이면 이미지로 대체 후 GATE 4a |
| Pixabay 이미지 검색 0건 | 키워드 일반화 후 1회 재시도 → Gemini 생성 대상 자동 지정 |
| Gemini 이미지 생성 실패 | 프롬프트 단순화 후 1회 재시도 |
| Gemini 영상 생성 실패 | 해상도 축소 후 1회 재시도 |
| prompt.md 미제공 (GATE 3) | `_workspace/04_assets/prompt.md` 경로 안내 재요청 |
| GATE 응답 "취소" | 현재 산출물 보존 후 중단 보고 |
| API 키 누락 | `.env` 확인 요청 후 중단 |

---

## 14. 자연어 트리거

| 트리거 예시 | 동작 |
|-----------|------|
| "VideoAutoMaker3 실행" | v3 초기 실행 |
| "v3로 만들어줘" | v3 초기 실행 |
| "클로드 디자인으로 만들어줘" | v3 초기 실행 |
| "CLOVA로 만들어줘" | v3 초기 실행 (CLOVA TTS 기본값) |
| "다시 실행" | 기존 `_workspace/` 백업 후 v3 새 실행 |

> v2 트리거("v2로 만들어줘", "애자일 스튜디오"), v4 트리거("영상 만들어줘", "VideoAutoMaker 실행")와 충돌 없음.

---

## 15. 상세 참조

- `references/phases.md` — Phase 0~G 상세 절차 (담당 에이전트, 입출력, 완료 조건)
- `references/gates.md` — GATE 1~4c 체크리스트 형식 + 사용자 응답 처리
- `references/tts_options.md` — CLOVA vs ElevenLabs 비교 + 환경변수
- `references/bgm_types.md` — BGM 3타입 + SFX 5종 쿼리
- `references/prompt_format.md` — prompt.md 포맷 명세
- `references/claude_design_constraints.md` — Claude Design 씬 유형·톤·슬롯 참고

---

*본 스킬은 VideoAutoMaker v3 구축 계획 보고서(2026-04-30)를 기반으로 작성됨. GPU 인프라 불필요, claude.ai/design 기반 하이브리드 파이프라인. 모든 에이전트는 `.claude/agents/` 독립 정의.*
