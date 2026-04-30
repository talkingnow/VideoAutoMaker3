# VideoAutoMaker v3 — Hybrid AI Video Pipeline

**한국어 스크립트 → claude.ai/design + CLOVA TTS + Pixabay/Gemini 미디어 → 완성 영상**

---

## 소개 / Introduction

VideoAutoMaker v3는 로컬 자동화와 claude.ai/design 웹 기반 영상 생성을 결합한 **하이브리드 파이프라인**입니다.

- **로컬 시스템**: 스크립트 분석 · 음성 생성(CLOVA/ElevenLabs) · 미디어 에셋 수집(Pixabay + Gemini)
- **claude.ai/design**: 영상 레이아웃 설계 · Remotion JSON 스크립트 자동 생성
- **사용자 수작업**: GATE별 검수 · BGM 선택 · 최종 편집(CapCut)

GPU 클러스터 없이도 고품질 영상 제작이 가능한 것이 핵심 특징입니다.

### v2와의 주요 차이점

| 항목 | v2 | v3 |
|------|----|----|
| 음성 | ElevenLabs TTS | **CLOVA (기본) / ElevenLabs (선택)** |
| 영상 생성 | Wan 2.2 (로컬 GPU) | **claude.ai/design** (웹) |
| 미디어 보조 | 없음 | **Pixabay + Gemini API** |
| GPU 인프라 | 4-GPU FSDP 필요 | **불필요** |
| Writers' Room | 삼각 토론 (항상 ON) | **선택적** |

---

## 주요 기능 / Features

- **CLOVA Voice API** 기반 고품질 한국어 TTS (최대 10 TPS, 자동 rate limit 준수)
- **ElevenLabs TTS** 선택 가능 (다국어, character-level 타임스탬프 사이드카)
- **Pixabay** 이미지+영상 동시 검색 및 자동 다운로드
- **Gemini API** (이미지: Gemini 2.0 Flash, 영상: Veo 2) 미디어 생성
- **Freesound** BGM 3타입×5개 + SFX 5개 자동 수집
- **6단계 GATE** 시스템으로 사용자 검수 포인트 명확화
- **Writers' Room** 선택 옵션 (OFF: 단일 에이전트, ON: 삼각 토론)
- **claude.ai/design** 연동 가이드 및 업로드 절차 자동 생성

---

## 빠른 시작 / Quick Start

### 1. 사전 요구사항

- Python 3.8+
- FFmpeg (TTS 포맷 변환용)
- Claude Code (claude.ai/design 접속)
- API 키: CLOVA, Pixabay, Gemini, Freesound (각각 선택적)

### 2. 설치 (install.sh 자동)

```bash
git clone https://github.com/talkingnow/VideoAutoMaker3.git
cd VideoAutoMaker3
chmod +x install.sh
./install.sh
```

install.sh가 다음 작업을 자동으로 수행합니다:
- agents/*.md → ~/.claude/agents/
- skills/*/ → ~/.claude/skills/
- .env.example → .env (초기 생성)

### 3. API 키 설정

```bash
# .env 파일 생성 (install.sh가 자동으로 생성하지 않은 경우)
cp .env.example .env

# 실제 API 키 입력
nano .env
```

필수 API 키:
- `CLOVA_API_KEY` + `CLOVA_API_KEY_ID` (TTS 기본)
- `PIXABAY_API_KEY` (미디어 검색)
- `GEMINI_API_KEY` (미디어 생성)
- `FREESOUND_API_KEY` (BGM/SFX)

### 4. 스크립트 준비

```
templates/user_input/script/example_script.md  ← 예시 참고
_workspace/00_input/script.md                  ← 실제 스크립트 위치
```

### 5. 실행

Claude Code에서 다음 트리거 중 하나를 사용:

```
VideoAutoMaker3 실행
v3로 만들어줘
클로드 디자인으로 만들어줘
CLOVA로 만들어줘
```

---

## 파이프라인 흐름 / Pipeline Flow

```
[Phase 0] 옵션 선택
          TTS 엔진 (CLOVA / ElevenLabs)
          Writers' Room (ON / OFF)
          → flags.json 초기화

[Phase A] 스크립트 분석 (로컬 자동)
          script-analyzer-v3
          → narration_script.md + scene_plan.md + project_brief.md

🔴 GATE 1 — 대본·장면 계획 승인

[Phase B] 음성 + BGM/SFX 생성 (로컬 자동, 병렬)
          clova-narrator-v3 또는 elevenlabs-narrator-v3
          sound-director-v3 (BGM 3타입×5개 + SFX 5개)

🔴 GATE 2 — 음성·BGM/SFX 검토 및 선택

[Phase C] claude.ai/design 업로드 (사용자 직접)
          upload_guide.md 생성 → 사용자가 파일 업로드
          → Claude Design AI가 prompt.md 생성

🔴 GATE 3 — Claude Design 완료 확인

[Phase D] 미디어 에셋 수집·생성 (로컬 자동)
          media-asset-director-v3
          D1: Pixabay 검색 → GATE 4a
          D2: Gemini 이미지 생성 → GATE 4b
          D3: Gemini 영상 생성 → GATE 4c

[Phase E] claude.ai/design 미디어 통합 (사용자 직접)
[Phase F] 최종 완성 (CapCut BGM 편집)
[Phase G] 완료 보고
```

---

## 디렉토리 구조 / Directory Structure

```
VideoAutoMaker3/
├── .env.example              ← 환경변수 템플릿
├── README.md
├── index.html                ← 사용 설명서 (GitHub Pages)
├── skills/
│   ├── clova-tts/            ← CLOVA Voice TTS 스킬
│   ├── pixabay-v3/           ← Pixabay 검색 스킬
│   ├── gemini-generate/      ← Gemini 이미지/영상 생성 스킬
│   ├── generate.py           ← Gemini 생성 스크립트
│   └── video-automaker3/     ← 오케스트레이터 스킬
├── agents/
│   ├── script-analyzer-v3.md
│   ├── clova-narrator-v3.md
│   ├── elevenlabs-narrator-v3.md
│   ├── sound-director-v3.md
│   └── media-asset-director-v3.md
└── templates/
    ├── _workspace/flags.json ← 초기 상태 플래그
    ├── user_input/script/    ← 입력 스크립트 예시
    └── claude_design_reference/  ← Claude Design AI 참고 문서
        ├── claude_design_guide.md
        ├── prompt_output_format.md
        └── project_brief_template.md
```

---

## 라이선스 / License

MIT License

Copyright (c) 2026 talkingnow

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
