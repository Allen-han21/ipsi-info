# ipsi-info 프로젝트 가이드

## 프로젝트 개요
한국 대입 정보 수집/제공 오픈소스. 공공데이터 API 기반.

## 기술 스택
- Python 3.11+ / Pydantic v2 / FastMCP
- SQLite (aiosqlite) + FTS5 전문검색
- httpx (async HTTP) / typer (CLI) / rich (UI)

## 핵심 규칙
- 합법적 데이터만 수집 (공공 API, robots.txt 준수)
- 민간 사이트(진학사/유웨이/메가스터디) 크롤링 금지
- Pydantic 모델로 데이터 검증
- async/await 패턴 사용

## 구조
- `models/` - 데이터 모델 (University, Department, Admission, Schedule, Competition, News)
- `collectors/` - BaseCollector ABC + 소스별 구현
- `store/` - SQLite DB + Repository CRUD
- `server/` - FastMCP 도구 7개
- `cli/` - typer CLI (collect, status, search, init)
