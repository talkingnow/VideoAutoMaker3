# VideoAutoMaker v3 — BGM 3타입 + SFX 상세 레퍼런스

## 개요

Phase B2에서 `sound-director-v3`가 `freesound` 스킬을 사용하여 수집하는 오디오 자산.

**총 수집 목표: 20개**
- BGM: 3타입 × 5개 = 15개
- SFX: 장면 전환용 5개

---

## BGM Type A — 잔잔한 앰비언트

| 항목 | 내용 |
|------|------|
| **분위기** | 조용하고 집중적인, 잔잔한, 미니멀한 |
| **용도** | 정보 전달 장면 BGM (stats, question, transition 씬) |
| **BPM 범위** | 60~90 BPM |
| **악기** | 피아노, 현악기, 패드, 앰비언트 신스 |
| **출력 경로** | `_workspace/03_audio/bgm_candidates/typeA/` |
| **수집 개수** | 5개 |

**Freesound 검색 쿼리 (순서대로 시도):**
1. `"ambient calm minimal documentary"`
2. `"soft ambient piano background"`
3. `"minimal background calm focus"`
4. `"documentary ambient loop"`
5. `"calm atmospheric pad"`

**필터 조건:**
- 라이선스: Creative Commons (상업 이용 가능 우선)
- 길이: 30초 이상
- 포맷: WAV 또는 MP3

---

## BGM Type B — 과학적·다큐멘터리

| 항목 | 내용 |
|------|------|
| **분위기** | 지적이고 탐구적인, 진지하고 분석적인 |
| **용도** | 데이터·통계 장면 BGM (stats, question 씬) |
| **BPM 범위** | 80~110 BPM (moderate tempo) |
| **악기** | 오케스트라 현악, 피치카토, 리듬감 있는 타악 |
| **출력 경로** | `_workspace/03_audio/bgm_candidates/typeB/` |
| **수집 개수** | 5개 |

**Freesound 검색 쿼리:**
1. `"science documentary moderate tempo"`
2. `"investigative documentary music"`
3. `"technology corporate background"`
4. `"modern orchestral documentary"`
5. `"analytical background music"`

**필터 조건:**
- 라이선스: Creative Commons
- 길이: 30초 이상
- 리듬이 명확한 트랙 우선

---

## BGM Type C — 희망적·업리프팅

| 항목 | 내용 |
|------|------|
| **분위기** | 따뜻하고 희망적인, 감동적이고 결의에 찬 |
| **용도** | 오프닝·클로징 BGM (opening, closing 씬) |
| **BPM 범위** | 80~100 BPM |
| **악기** | 현악 앙상블, 피아노, 스트링, 따뜻한 패드 |
| **출력 경로** | `_workspace/03_audio/bgm_candidates/typeC/` |
| **수집 개수** | 5개 |

**Freesound 검색 쿼리:**
1. `"hopeful warm cinematic resolve"`
2. `"uplifting inspirational background"`
3. `"warm emotional piano strings"`
4. `"cinematic hopeful documentary"`
5. `"positive uplifting corporate"`

**필터 조건:**
- 라이선스: Creative Commons
- 길이: 30초 이상
- 긍정적·상승하는 멜로디라인 우선

---

## SFX — 장면 전환용 (5개)

| 항목 | 내용 |
|------|------|
| **용도** | 씬 전환, 강조, 페이드 처리 |
| **출력 경로** | `_workspace/03_audio/sfx_candidates/` |
| **수집 개수** | 5개 |

**Freesound 검색 쿼리:**
1. `"whoosh transition cinematic"`
2. `"subtle accent pulse"`
3. `"light sweep transition"`
4. `"soft chime transition"`
5. `"minimal click accent"`

**SFX 필터 조건:**
- 길이: 0.5초~5초
- 부드럽고 절제된 느낌 (과하지 않게)
- 라이선스: Creative Commons

---

## sound_manifest_v3.json 경로 및 스키마

**경로:** `_workspace/03_audio/sound_manifest_v3.json`

```json
{
  "version": "v3",
  "bgm": {
    "typeA": {
      "description": "잔잔한 앰비언트 — 정보 전달 장면용",
      "candidates": [
        {
          "rank": 1,
          "filename": "typeA_001.mp3",
          "path": "_workspace/03_audio/bgm_candidates/typeA/typeA_001.mp3",
          "freesound_id": 123456,
          "title": "Calm Ambient Loop",
          "duration_sec": 45.2,
          "license": "CC0"
        }
      ],
      "selected": null
    },
    "typeB": {
      "description": "과학적·다큐멘터리 — 데이터·통계 장면용",
      "candidates": [...],
      "selected": null
    },
    "typeC": {
      "description": "희망적·업리프팅 — 오프닝·클로징용",
      "candidates": [...],
      "selected": null
    }
  },
  "sfx": {
    "description": "장면 전환용 SFX",
    "candidates": [
      {
        "rank": 1,
        "filename": "sfx_001.mp3",
        "path": "_workspace/03_audio/sfx_candidates/sfx_001.mp3",
        "freesound_id": 234567,
        "title": "Whoosh Transition",
        "duration_sec": 1.2,
        "license": "CC BY"
      }
    ]
  },
  "collected_at": "2026-04-30T00:00:00Z",
  "total_bgm": 15,
  "total_sfx": 5
}
```

---

## GATE 2에서의 BGM 선택 프로세스

1. sound-director-v3가 sound_manifest_v3.json 생성 완료
2. 오케스트레이터가 gate_2_checklist.md에 타입별 후보 목록 삽입
3. 사용자가 타입별로 각 1개 선택 (예: "Type A: 3번, Type B: 1번, Type C: 5번")
4. 오케스트레이터가 `flags.json` bgm_selected 갱신:

```json
{
  "bgm_selected": {
    "typeA": "typeA_003.mp3",
    "typeB": "typeB_001.mp3",
    "typeC": "typeC_005.mp3"
  }
}
```

5. Phase E (media_integration_guide.md)에서 최종 BGM 경로 포함

---

## 수집 실패 처리

| 상황 | 처리 |
|------|------|
| 특정 쿼리 결과 0건 | 다음 쿼리 시도 (5개 쿼리 순서 대로) |
| 5개 쿼리 모두 0건 | 쿼리 단순화 ("ambient", "documentary", "uplifting") 후 1회 재시도 |
| 여전히 0건 | gate_2_checklist.md에 해당 타입 수집 실패 표시, 사용자 수동 제공 요청 |
| 다운로드 실패 | 다음 후보로 대체 |
