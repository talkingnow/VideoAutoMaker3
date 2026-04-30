# pixabay-v3

Pixabay API로 이미지와 영상을 동시 검색·다운로드하는 스킬.

## 환경변수

| 변수명 | 설명 |
|--------|------|
| `PIXABAY_API_KEY` | Pixabay API 키 (프로젝트 `.env` 파일에서 자동 로드) |

## API 엔드포인트

- **이미지**: `https://pixabay.com/api/?key={key}&q={query}&image_type=photo&per_page=5`
- **영상**: `https://pixabay.com/api/videos/?key={key}&q={query}&per_page=5`

## 스크립트

```
~/.claude/skills/pixabay-v3/scripts/search.py
```

### 인자

| 인자 | 필수 | 기본값 | 설명 |
|------|------|--------|------|
| `--query` | 필수 | - | 검색어 (영문) |
| `--type` | 선택 | `image` | `image` 또는 `video` |
| `--output_dir` | 필수 | - | 다운로드 저장 디렉토리 |
| `--count` | 선택 | `5` | 다운로드할 최대 파일 수 |
| `--prefix` | 선택 | `px` | 파일명 접두어 (예: MD-001) |

### 사용 예시

```bash
# 이미지 검색 (최대 3개)
python3 ~/.claude/skills/pixabay-v3/scripts/search.py \
  --query "laboratory research morning light" \
  --type image \
  --output_dir _workspace/04_assets/pixabay/images \
  --count 3 \
  --prefix MD-001

# 영상 검색 (최대 3개)
python3 ~/.claude/skills/pixabay-v3/scripts/search.py \
  --query "laboratory research morning light" \
  --type video \
  --output_dir _workspace/04_assets/pixabay/videos \
  --count 3 \
  --prefix MD-001
```

## 출력

### stdout
다운로드 완료된 파일 경로 목록 (한 줄에 1개):
```
_workspace/04_assets/pixabay/images/MD-001_img_1.jpg
_workspace/04_assets/pixabay/images/MD-001_img_2.jpg
_workspace/04_assets/pixabay/images/MD-001_img_3.jpg
```

### 파일명 규칙
- 이미지: `{prefix}_img_{n}.jpg`
- 영상: `{prefix}_vid_{n}.mp4`

### pixabay_list.md (누적 append)
`{output_dir}/pixabay_list.md`에 결과가 누적으로 기록된다:

```markdown
| Prefix | Type | Filename | Pixabay ID | Tags |
|--------|------|----------|------------|------|
| MD-001 | image | MD-001_img_1.jpg | 1234567 | laboratory, research, science |
| MD-001 | video | MD-001_vid_1.mp4 | 7654321 | morning, light, lab |
```

## 오류 처리

- 개별 파일 다운로드 실패 시 stderr에 오류 출력 후 다음 파일 계속 진행
- API 키 없을 경우 즉시 종료 (exit 1)
- 네트워크 오류 시 해당 파일 건너뜀

## 의존성

- Python 3.6+
- 표준 라이브러리만 사용 (`urllib`, `argparse`, `json`, `os`, `pathlib`)
- python-dotenv 불필요 (`.env` 직접 파싱)
