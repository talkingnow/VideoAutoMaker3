---
name: freesound
description: Search and download free sound effects and music from Freesound.org. Use for BGM candidates, SFX, ambient sound. Reads FREESOUND_API_KEY from the project .env.
metadata:
  tags: freesound, bgm, sfx, music, sound-effect, audio, download
---

## When to use

Trigger when:
- BGM 후보 음원 검색·다운로드 (sound-director 단계 H)
- SFX(효과음) 검색·다운로드
- "프리사운드", "배경음악 받아줘", "효과음 다운로드"

Do NOT use for TTS narration (`melo-tts`, `elevenlabs-tts`).

## Inputs

- `--query` (required) — 검색어. 영어 권장 ("ambient piano loop", "whoosh transition")
- `--output_dir` (optional, default `./output/freesound`) — 저장 디렉토리
- `--count` (optional, default `5`, max `15`) — 다운로드할 파일 수
- `--type` (optional, default `any`) — `music` | `sfx` | `any`
  - `music`: `duration:[30 TO *]` 필터 (30초 이상, BGM용)
  - `sfx`: `duration:[0 TO 10]` 필터 (10초 이하, 효과음용)
  - `any`: 필터 없음
- `--license` (optional, default `free`) — `free`(CC0+Attribution) | `cc0`(CC0만)
- `--sort` (optional, default `score`) — `score` | `downloads_desc` | `rating_desc` | `created_desc`
- `--prefix` (optional, default `sound`) — 저장 파일명 접두사 (예: `bgm`, `sfx_whoosh`)

## How to run

```bash
# BGM 후보 5개 검색·다운로드
python3 ~/.claude/skills/freesound/scripts/download.py \
  --query "ambient contemplative piano" \
  --output_dir _workspace/04_sound/bgm_candidates \
  --count 5 \
  --type music \
  --prefix bgm

# SFX 효과음 다운로드
python3 ~/.claude/skills/freesound/scripts/download.py \
  --query "whoosh transition sweep" \
  --output_dir _workspace/04_sound/sfx_candidates \
  --count 3 \
  --type sfx \
  --prefix sfx_whoosh
```

## Output

- `{output_dir}/{prefix}_{rank:02d}_{name}.mp3` — HQ MP3 프리뷰 파일
- `{output_dir}/metadata.json` — 검색 결과 전체 메타데이터 (id·name·duration·license·pageURL)
- Stdout: `OK {path} {bytes}` per file; `ERR {message}` on failure

## Notes

- Freesound는 **프리뷰 MP3**를 다운로드한다 (HQ: 128kbps). 풀 파일은 OAuth2 필요.
- 프리뷰는 상업적 사용 가능 여부가 원본 라이선스를 따른다. `license: free` 필터로 CC0/Attribution만 선택.
- Attribution 라이선스 파일 사용 시 `metadata.json`의 `username`·`pageURL`을 크레딧에 표기.
- Rate limit: 2,000 req/day (token auth 기준). 같은 쿼리 반복 호출 금지.
- 검색 결과 0건 시 쿼리를 단순화 후 재시도 (예: "ambient contemplative piano" → "ambient piano").
