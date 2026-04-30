# VideoAutoMaker v3 — Claude Design 참고 정보

> **용도:** Phase A 에이전트(`script-analyzer-v3` 등)가 필요 시 참고할 수 있는 배경 정보.  
> **준수 의무 없음.** 에이전트는 scene 구조와 톤을 자유롭게 판단한다.  
> Claude Design AI가 scene_plan.md를 읽고 알아서 매핑하므로, Phase A 에이전트가 특정 scene type을 강제 지정할 필요는 없다.

---

## Scene Types

Claude Design(Remotion 기반)이 사용하는 씬 유형:

| Type | 역할 | 일반적 길이 |
|------|------|-----------|
| `opening` | 영상 도입부 — 주제 제시, 호기심 유발 | 5~8s |
| `question` | 핵심 질문 제시 — 시청자 참여 유도 | 4~6s |
| `stats` | 통계·데이터 표시 — 근거 제공 | 6~10s |
| `transition` | 전환 장면 — 파트 간 연결 | 2~4s |
| `closing` | 마무리 — 결론, CTA | 5~8s |

**흐름 예시:** opening → question → stats → transition → closing

> 에이전트는 이 흐름을 참고할 수 있으나, 콘텐츠에 맞게 자유롭게 변형 가능.

---

## Tone Palette

Minimal Light 디자인 기조에서 사용하는 톤 이름:

| 톤 | 색감 | 어울리는 씬 |
|----|------|-----------|
| `white` | 순백 | stats 배경, 클린한 정보 표시 |
| `paper` | 아이보리 | 부드러운 오프닝 |
| `stone` | 회색빛 베이지 | 중립적 전환 |
| `sand` | 따뜻한 베이지 | 따뜻한 분위기 |
| `mist` | 안개빛 회색 | 신비로운 도입 |
| `linen` | 리넨 크림 | 고급스러운 느낌 |
| `sage` | 연한 세이지 그린 | 자연·건강 주제 |
| `sky` | 연한 하늘색 | 희망적·개방적 |
| `blush` | 연한 핑크 | 따뜻한 마무리 |
| `clay` | 테라코타 | 에너지감 있는 전환 |
| `slate` | 어두운 청회색 | 진지한 데이터 씬 |
| `ink` | 거의 검정 | 강한 임팩트 |

**기본 색상 강조 포인트:** `#f5b800` (단일 옐로)

---

## Bridge Kinds

씬 사이 전환 효과:

| Kind | 설명 | 길이 |
|------|------|------|
| `crossFade` | 부드러운 페이드 오버 | ~0.4s |
| `paperWipe` | 종이 넘기는 느낌의 와이프 | ~0.6s |
| `accentPulse` | 강조 포인트 펄스 | ~0.3s |
| `motifMorph` | 모티프 형태 변형 | ~0.5s |

---

## Media Slots

Claude Design이 사용하는 미디어 배치 영역:

| Slot | 배치 | 크기 | 용도 |
|------|------|------|------|
| `side · right` | 우측 | 화면의 46% | 주 시각 콘텐츠 (인물, 사물, 장면) |
| `bg · veil light` | 전체 배경 | 100% + 밝은 오버레이 | 배경 이미지/영상 (텍스트 가독성 유지) |
| `bg · veil dark` | 전체 배경 | 100% + 어두운 오버레이 | 어두운 분위기의 배경 |
| `strip · top` | 상단 띠 | 화면 상단 20% | 보조 시각 요소, 브랜딩 |

---

## 비주얼 방향 — Minimal Light

**기조:** 밝고 절제된 미니멀리즘

| 원칙 | 설명 |
|------|------|
| 배경 | 밝은 색상 (white, paper, linen, mist 등) |
| 색상 | 절제된 2~3색 조합 (배경 + 강조 포인트) |
| 강조 포인트 | 단일 옐로 `#f5b800` — 텍스트 밑줄, 카운터, 아이콘 |
| 폰트 | 산세리프, 크고 명확한 타이포그래피 |
| 미디어 | 우측 배치 또는 전체 배경 (텍스트 공간 확보) |
| 그래픽 요소 | 단순한 선, 최소한의 아이콘 |

**금지 요소 (일반적):**
- 과도한 색상 사용 (3색 초과)
- 복잡한 배경 패턴
- 작은 글씨 / 빽빽한 텍스트
- 어두운 전체 배경 (특별한 의도 없는 경우)

---

## Remotion JSON 구조 참고

Claude Design이 자동 생성하는 JSON 구조 (v3 시스템은 직접 편집하지 않음):

```jsonc
{
  "project": "my_video_v1",
  "fps": 30,
  "items": [
    {
      "type": "opening",
      "tone": "mist",
      "duration": 6,
      "media": {
        "slot": "side · right",
        "code": "MD-001"
      }
    },
    {
      "type": "bridge",
      "kind": "paperWipe",
      "from": "mist",
      "to": "linen",
      "duration": 0.6
    },
    {
      "type": "question",
      "tone": "linen",
      "duration": 6,
      "media": {
        "slot": "bg · veil light",
        "code": "MD-002"
      }
    },
    {
      "type": "stats",
      "tone": "white",
      "duration": 8,
      "media": {
        "slot": "bg · veil dark",
        "code": "MD-003"
      }
    },
    {
      "type": "transition",
      "tone": "clay",
      "duration": 3,
      "media": {
        "slot": "side · right",
        "code": "MD-004"
      }
    },
    {
      "type": "closing",
      "tone": "blush",
      "duration": 6,
      "media": {
        "slot": "strip · top",
        "code": "MD-005"
      }
    }
  ]
}
```

---

## Phase A 에이전트 활용 가이드

`script-analyzer-v3`가 이 문서를 참고할 때:

1. **scene 구조 힌트만 사용** — 억지로 scene type을 배정하지 말 것
2. **scene_plan.md에서 자연스러운 흐름 유도** — 도입→전개→마무리 흐름
3. **미디어 slot 힌트 제공 가능** — 각 장면의 성격에 맞는 배치 추천 (강제 아님)
4. **tone 추천 가능** — 분위기에 맞는 색조 방향 기재 (Claude Design AI 참고용)

**예시 scene_plan.md 항목:**
```markdown
### 장면 2 — 핵심 질문 (S02)
- 나레이션: "하루 30분의 차이가 이렇게나 클까요?"
- 성격: 시청자에게 직접 질문 던지기, 호기심 극대화
- 분위기 힌트: 밝고 집중된 (linen 계열)
- 미디어 힌트: 배경 이미지 (bg · veil light), 질문 텍스트 부각
```
