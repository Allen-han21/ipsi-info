"""ipsi-info MCP Server

한국 대입 정보를 검색/조회하는 FastMCP 서버.
Claude Code 및 기타 AI 도구에서 사용 가능.
"""

from __future__ import annotations

from typing import Any

from fastmcp import FastMCP

from ipsi_info.store.database import Database
from ipsi_info.store.repository import (
    CompetitionRepository,
    DepartmentRepository,
    NewsRepository,
    ScheduleRepository,
    UniversityRepository,
)

mcp = FastMCP(
    "ipsi-info",
    instructions="한국 대입 정보 검색 - 대학, 학과, 전형, 일정, 경쟁률, 뉴스",
)

# 지연 초기화 싱글톤
_db: Database | None = None


async def _get_db() -> Database:
    global _db
    if _db is None:
        _db = Database()
        await _db.connect()
        await _db.initialize()
    return _db


@mcp.tool()
async def search_universities(
    query: str | None = None,
    region: str | None = None,
    university_type: str | None = None,
    limit: int = 20,
) -> dict[str, Any]:
    """대학 검색

    Args:
        query: 검색어 (대학명)
        region: 지역 필터 (서울, 경기, 부산 등)
        university_type: 대학 유형 (university, college, education)
        limit: 최대 결과 수
    """
    db = await _get_db()
    repo = UniversityRepository(db)
    results = await repo.search(
        query=query or "", region=region,
        university_type=university_type, limit=limit,
    )
    return {
        "count": len(results),
        "results": [u.model_dump(mode="json") for u in results],
    }


@mcp.tool()
async def get_departments(
    query: str | None = None,
    university_name: str | None = None,
    field: str | None = None,
    limit: int = 20,
) -> dict[str, Any]:
    """학과 검색

    Args:
        query: 검색어 (학과명)
        university_name: 대학명으로 필터
        field: 계열 필터 (인문, 자연, 공학, 예체능 등)
        limit: 최대 결과 수
    """
    db = await _get_db()

    # 대학명 → ID 변환
    university_id = None
    if university_name:
        univ_repo = UniversityRepository(db)
        univs = await univ_repo.search(query=university_name, limit=1)
        if univs:
            university_id = univs[0].id

    dept_repo = DepartmentRepository(db)
    results = await dept_repo.search(
        query=query or "", university_id=university_id,
        field=field, limit=limit,
    )
    return {
        "count": len(results),
        "results": [d.model_dump(mode="json") for d in results],
    }


@mcp.tool()
async def get_schedule(
    year: int | None = None,
    category: str | None = None,
    month: int | None = None,
) -> dict[str, Any]:
    """입시 일정 조회

    Args:
        year: 입시 연도 (기본: 2027)
        category: 수시/정시/공통 필터
        month: 특정 월 필터 (1~12)
    """
    from ipsi_info.config import get_settings

    db = await _get_db()
    repo = ScheduleRepository(db)
    target_year = year or get_settings().admission_year
    results = await repo.get_by_year(
        year=target_year, category=category, month=month,
    )

    from datetime import date

    today = date.today()
    events = []
    for e in results:
        event_dict = e.model_dump(mode="json")
        days_left = (e.start_date - today).days
        event_dict["d_day"] = f"D-{days_left}" if days_left > 0 else (
            "D-Day" if days_left == 0 else f"D+{abs(days_left)}"
        )
        events.append(event_dict)

    return {
        "year": target_year,
        "count": len(events),
        "events": events,
    }


@mcp.tool()
async def get_competition_rate(
    university_name: str,
    year: int | None = None,
    category: str | None = None,
) -> dict[str, Any]:
    """경쟁률 조회

    Args:
        university_name: 대학명
        year: 입시 연도
        category: 수시/정시 필터
    """
    from ipsi_info.config import get_settings

    db = await _get_db()

    # 대학명 → ID
    univ_repo = UniversityRepository(db)
    univs = await univ_repo.search(query=university_name, limit=1)
    if not univs:
        return {"error": f"'{university_name}' 대학을 찾을 수 없습니다", "results": []}

    comp_repo = CompetitionRepository(db)
    target_year = year or get_settings().admission_year
    results = await comp_repo.get_by_university(
        university_id=univs[0].id, year=target_year, category=category,
    )
    return {
        "university": univs[0].name,
        "year": target_year,
        "count": len(results),
        "results": [r.model_dump(mode="json") for r in results],
    }


@mcp.tool()
async def get_news(
    category: str | None = None,
    query: str | None = None,
    limit: int = 10,
) -> dict[str, Any]:
    """입시 뉴스 조회

    Args:
        category: 카테고리 (정책변경, 수능, 전형변경, 대학공지, 통계, 입시팁, 일반)
        query: 검색어
        limit: 최대 결과 수
    """
    db = await _get_db()
    repo = NewsRepository(db)
    results = await repo.get_latest(
        category=category, query=query, limit=limit,
    )
    return {
        "count": len(results),
        "news": [n.model_dump(mode="json") for n in results],
    }


@mcp.tool()
async def compare_universities(
    university_names: list[str],
) -> dict[str, Any]:
    """대학 비교 (2~5개)

    Args:
        university_names: 비교할 대학명 목록
    """
    if len(university_names) < 2:
        return {"error": "최소 2개 대학을 입력하세요"}
    if len(university_names) > 5:
        return {"error": "최대 5개 대학까지 비교 가능합니다"}

    db = await _get_db()
    univ_repo = UniversityRepository(db)

    comparison = []
    for name in university_names:
        univs = await univ_repo.search(query=name, limit=1)
        if univs:
            comparison.append(univs[0].model_dump(mode="json"))
        else:
            comparison.append({"name": name, "error": "대학을 찾을 수 없습니다"})

    return {
        "count": len(comparison),
        "universities": comparison,
    }


@mcp.tool()
async def get_collection_status() -> dict[str, Any]:
    """데이터 수집 현황 조회"""
    db = await _get_db()

    univ_repo = UniversityRepository(db)
    dept_repo = DepartmentRepository(db)
    schedule_repo = ScheduleRepository(db)
    comp_repo = CompetitionRepository(db)
    news_repo = NewsRepository(db)

    return {
        "tables": {
            "universities": await univ_repo.count(),
            "departments": await dept_repo.count(),
            "schedule_events": await schedule_repo.count(),
            "competition_rates": await comp_repo.count(),
            "news": await news_repo.count(),
        },
    }


def main():
    mcp.run()


if __name__ == "__main__":
    main()
