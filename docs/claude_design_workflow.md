# Claude Design 워크플로우 상세 절차

VideoAutoMaker v3의 Phase C (Claude Design 시각화) 및 Phase E (미디어 통합) 단계의 상세 운영 절차.

---

## Phase C: Claude Design 시각화

### C-1. 업로드 자산 준비

claude.ai/design에 업로드할 파일 목록:

| 파일 | 위치 | 용도 |
|------|------|------|
| `script.md` | `user_input/script/script.md` | 전체 내레이션 스크립트 |
| `prompt.md` | `output/phase_b/prompt.md` | 장면별 시각 지시서 |
| `style_guide.md` | `references/style_guide.md` | 색상·폰트·톤 가이드 |
| 레퍼런스 이미지 (선택) | `user_input/references/*.{jpg,png}` | 분위기 참조 이미지 (최대 5장) |

### C-2. Claude Design AI 요청문 작성

업로드 완료 후 다음 형식으로 요청한다:

```
첨부된 prompt.md의 각 장면(Scene)에 대해 고품질 시각 이미지를 생성해 주세요.

요청 사항:
1. 각 장면의 [Visual Description] 항목을 정확히 반영할 것
2. [Mood/Tone] 항목의 분위기를 색조·조명으로 표현할 것
3. [Negative Constraints] 항목은 반드시 배제할 것
4. 생성 이미지는 1280×720 (16:9) 가로형으로 설정할 것
5. 장면 번호(MD-001, MD-002 …)를 파일명 접두사로 사용할 것

style_guide.md의 색상 팔레트와 폰트 방향성을 모든 장면에 일관 적용해 주세요.
```

### C-3. 결과물 저장 위치

Claude Design이 생성한 이미지를 다음 경로에 저장한다:

```
output/
  phase_c/
    images/
      MD-001.png
      MD-002.png
      ...
    claude_design_session.md   ← 세션 URL 및 생성 파라미터 기록
```

`claude_design_session.md` 최소 기재 항목:
- 세션 날짜/시간
- 업로드한 파일 목록
- 요청문 원문
- 생성 이미지 수 및 장면별 파일명 매핑

### C-4. prompt.md 저장 위치

Phase B에서 생성된 `prompt.md`는 아래 두 위치에 모두 보존한다:

| 목적 | 경로 |
|------|------|
| 작업 원본 (Phase B 출력) | `output/phase_b/prompt.md` |
| Claude Design 업로드용 복사본 | `output/phase_c/upload/prompt.md` |

복사본은 Phase C 시작 시 자동 복사한다. Phase B 원본은 절대 수정하지 않는다.

---

## Phase E: 미디어 통합

### E-1. 통합 대상 자산

Phase E 진입 시점에 수집 완료되어야 할 파일:

| 유형 | 출처 Phase | 경로 패턴 |
|------|-----------|-----------|
| 장면 이미지 | Phase C | `output/phase_c/images/MD-NNN.png` |
| 내레이션 오디오 | Phase D | `output/phase_d/audio/scene_NNN.wav` |
| TTS 타임스탬프 | Phase D | `output/phase_d/audio/scene_NNN.json` (ElevenLabs만 해당) |
| BGM | Phase D | `output/phase_d/bgm/bgm_main.mp3` |
| SFX (선택) | Phase D | `output/phase_d/sfx/*.wav` |

### E-2. 이미지-오디오 싱크 방식

각 장면의 이미지 표시 시간 = 해당 장면 내레이션 오디오 duration + 장면 간 전환 여백(기본 0.3s).

```
장면 N 이미지 표시 시간 = duration(scene_N.wav) + 0.3s
```

단, 마지막 장면은 여백을 1.0s로 적용하여 엔딩 여운을 확보한다.

### E-3. Remotion 로컬 렌더링 선택 방법

Remotion 렌더링을 로컬에서 실행하는 경우 아래 절차를 따른다:

1. 프로젝트 루트에서 Remotion 구성 확인:
   ```bash
   cat remotion.config.ts
   ```

2. 컴포지션 목록 확인:
   ```bash
   npx remotion compositions
   ```

3. 원하는 컴포지션을 로컬 렌더링:
   ```bash
   npx remotion render <CompositionId> output/final/output.mp4 \
     --codec=h264 \
     --crf=18 \
     --fps=30
   ```

4. 렌더링 중 프레임 수 확인 (`--log=verbose` 추가 시 상세 출력):
   ```bash
   npx remotion render <CompositionId> output/final/output.mp4 \
     --codec=h264 --crf=18 --fps=30 --log=verbose
   ```

5. 출력 파일 확인:
   ```bash
   ffprobe -v quiet -print_format json -show_format output/final/output.mp4
   ```

Remotion 미사용 시 FFmpeg 직접 조합 방식(Phase E 에이전트의 기본 대안 경로)으로 전환한다.

---

## 참고: Phase 전체 흐름 요약

```
A. 스크립트 분석
B. prompt.md 생성 (wan-prompt-engineer 에이전트)
C. Claude Design 시각화 (본 문서)
D. 오디오 생성 (CLOVA/ElevenLabs TTS + BGM)
E. 미디어 통합 (본 문서)
F. 최종 렌더링 및 QA
```
