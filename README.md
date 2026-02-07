# ipsi-info (입시인포)

한국 대입 정보 수집/제공 오픈소스 프로젝트

공공데이터 API 기반으로 대학, 학과, 전형, 일정, 경쟁률, 뉴스 정보를 수집하고 AI 도구와 연동합니다.

## 주요 기능

- **대학/학과 검색** - 전국 대학 및 학과 정보 검색 (FTS5 전문 검색)
- **전형 정보 조회** - 수시/정시 전형 유형, 모집요강
- **입시 일정** - D-day 포함 입시 일정 타임라인
- **경쟁률/합격선** - 대학별 경쟁률 및 과거 합격 데이터
- **입시 뉴스** - 교육부 정책, 전형 변경 등 최신 뉴스
- **MCP Server** - Claude Code 등 AI 도구와 직접 연동
- **CLI 도구** - 터미널에서 데이터 수집 및 검색

## 빠른 시작

### 설치

```bash
# uv 사용 (권장)
uv pip install -e .

# 또는 pip
pip install -e .
```

### API 키 발급

1. [공공데이터포털](https://www.data.go.kr/) 회원가입 → API 키 발급
2. `.env` 파일 생성:

```bash
cp configs/.env.example .env
# .env 파일에 API 키 입력
```

### 데이터 수집

```bash
# DB 초기화
uv run ipsi-collect init

# 대학/학과 데이터 수집
uv run ipsi-collect collect --source data-go-kr

# 수집 현황 확인
uv run ipsi-collect status

# 대학 검색
uv run ipsi-collect search "서울대"
```

### MCP Server 실행

```bash
# stdio 모드 (Claude Code 연동)
uv run ipsi-info
```

#### Claude Code 설정 (`~/.claude/settings.json`)

```json
{
  "mcpServers": {
    "ipsi-info": {
      "command": "uv",
      "args": ["--directory", "/path/to/ipsi-info", "run", "ipsi-info"],
      "env": {
        "DATA_GO_KR_API_KEY": "your_api_key"
      }
    }
  }
}
```

## MCP 도구 목록

| 도구 | 설명 |
|------|------|
| `search_universities` | 대학 검색 (이름, 지역, 유형) |
| `get_departments` | 학과 검색 |
| `get_schedule` | 입시 일정 조회 (D-day 포함) |
| `get_competition_rate` | 경쟁률 조회 |
| `get_news` | 입시 뉴스 (카테고리별) |
| `compare_universities` | 대학 비교 (2~5개) |
| `get_collection_status` | 데이터 수집 현황 |

## 데이터 소스

| 소스 | 유형 | 상태 |
|------|------|------|
| [공공데이터포털](https://www.data.go.kr/) | REST API | ✅ 구현됨 |
| [대학알리미](https://www.academyinfo.go.kr/) | REST API | 🔜 예정 |
| [커리어넷](https://www.career.go.kr/) | REST API | 🔜 예정 |
| 뉴스 RSS | RSS 피드 | 🔜 예정 |
| [대학어디가](https://www.adiga.kr/) | 웹 크롤링 | 📋 계획 |

> 모든 데이터는 합법적 공공 API 또는 robots.txt 준수 방식으로 수집합니다.

## 프로젝트 구조

```
ipsi-info/
├── src/ipsi_info/
│   ├── models/          # Pydantic 데이터 모델
│   ├── collectors/      # 데이터 수집기
│   ├── store/           # SQLite 저장소
│   ├── server/          # MCP Server (FastMCP)
│   └── cli/             # CLI 도구 (typer)
├── plugins/             # Claude Code Skills
├── tests/               # 테스트
└── configs/             # 설정 예시
```

## 개발

```bash
# 개발 의존성 설치
uv pip install -e ".[dev]"

# 테스트
uv run pytest

# 린트
uv run ruff check .
```

## 로드맵

- [x] Phase 1: 기본 구조 + 공공데이터 API
- [ ] Phase 2: MCP Server + 추가 데이터 소스 + Claude Code Skills
- [ ] Phase 3: 카카오톡 채널 챗봇 / Next.js PWA 웹앱

## 라이선스

MIT License
