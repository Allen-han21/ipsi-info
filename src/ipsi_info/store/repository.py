"""CRUD Repository 패턴"""

from __future__ import annotations

import json
from datetime import datetime
from typing import Any

from ipsi_info.models.competition import CompetitionRate
from ipsi_info.models.news import News
from ipsi_info.models.schedule import ScheduleEvent
from ipsi_info.models.university import Department, University
from ipsi_info.store.database import Database


class UniversityRepository:
    """대학 데이터 CRUD"""

    def __init__(self, db: Database):
        self.db = db

    async def upsert(self, univ: University) -> None:
        await self.db.db.execute(
            """INSERT OR REPLACE INTO universities
            (id, name, english_name, university_type, region, address, website,
             admission_website, established_year, is_national, total_capacity,
             updated_at, source)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                univ.id, univ.name, univ.english_name,
                univ.university_type.value, univ.region.value,
                univ.address, univ.website, univ.admission_website,
                univ.established_year, int(univ.is_national),
                univ.total_capacity,
                univ.updated_at.isoformat(), univ.source,
            ),
        )
        await self.db.db.commit()

    async def upsert_many(self, universities: list[University]) -> int:
        count = 0
        for univ in universities:
            await self.upsert(univ)
            count += 1
        return count

    async def get_by_id(self, id: str) -> University | None:
        cursor = await self.db.db.execute(
            "SELECT * FROM universities WHERE id = ?", (id,)
        )
        row = await cursor.fetchone()
        if row is None:
            return None
        return self._row_to_university(row)

    async def search(
        self,
        query: str = "",
        region: str | None = None,
        university_type: str | None = None,
        limit: int = 20,
    ) -> list[University]:
        if query:
            sql = """SELECT u.* FROM universities u
                     JOIN universities_fts fts ON u.rowid = fts.rowid
                     WHERE universities_fts MATCH ?"""
            params: list[Any] = [query]
        else:
            sql = "SELECT * FROM universities WHERE 1=1"
            params = []

        if region:
            sql += " AND region = ?"
            params.append(region)
        if university_type:
            sql += " AND university_type = ?"
            params.append(university_type)
        sql += " ORDER BY name LIMIT ?"
        params.append(limit)

        cursor = await self.db.db.execute(sql, params)
        rows = await cursor.fetchall()
        return [self._row_to_university(row) for row in rows]

    async def list_all(self, region: str | None = None) -> list[University]:
        if region:
            cursor = await self.db.db.execute(
                "SELECT * FROM universities WHERE region = ? ORDER BY name",
                (region,),
            )
        else:
            cursor = await self.db.db.execute(
                "SELECT * FROM universities ORDER BY name"
            )
        rows = await cursor.fetchall()
        return [self._row_to_university(row) for row in rows]

    async def count(self) -> int:
        cursor = await self.db.db.execute("SELECT COUNT(*) FROM universities")
        row = await cursor.fetchone()
        return row[0] if row else 0

    def _row_to_university(self, row: Any) -> University:
        return University(
            id=row["id"],
            name=row["name"],
            english_name=row["english_name"],
            university_type=row["university_type"],
            region=row["region"],
            address=row["address"],
            website=row["website"],
            admission_website=row["admission_website"],
            established_year=row["established_year"],
            is_national=bool(row["is_national"]),
            total_capacity=row["total_capacity"],
            updated_at=datetime.fromisoformat(row["updated_at"]),
            source=row["source"],
        )


class DepartmentRepository:
    """학과 데이터 CRUD"""

    def __init__(self, db: Database):
        self.db = db

    async def upsert(self, dept: Department) -> None:
        await self.db.db.execute(
            """INSERT OR REPLACE INTO departments
            (id, university_id, name, college, degree_type, capacity, field,
             updated_at, source)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                dept.id, dept.university_id, dept.name,
                dept.college, dept.degree_type, dept.capacity,
                dept.field, dept.updated_at.isoformat(), dept.source,
            ),
        )
        await self.db.db.commit()

    async def upsert_many(self, departments: list[Department]) -> int:
        count = 0
        for dept in departments:
            await self.upsert(dept)
            count += 1
        return count

    async def search(
        self,
        query: str = "",
        university_id: str | None = None,
        field: str | None = None,
        limit: int = 20,
    ) -> list[Department]:
        if query:
            sql = """SELECT d.* FROM departments d
                     JOIN departments_fts fts ON d.rowid = fts.rowid
                     WHERE departments_fts MATCH ?"""
            params: list[Any] = [query]
        else:
            sql = "SELECT * FROM departments WHERE 1=1"
            params = []

        if university_id:
            sql += " AND university_id = ?"
            params.append(university_id)
        if field:
            sql += " AND field = ?"
            params.append(field)
        sql += " ORDER BY name LIMIT ?"
        params.append(limit)

        cursor = await self.db.db.execute(sql, params)
        rows = await cursor.fetchall()
        return [self._row_to_department(row) for row in rows]

    async def count(self) -> int:
        cursor = await self.db.db.execute("SELECT COUNT(*) FROM departments")
        row = await cursor.fetchone()
        return row[0] if row else 0

    def _row_to_department(self, row: Any) -> Department:
        return Department(
            id=row["id"],
            university_id=row["university_id"],
            name=row["name"],
            college=row["college"],
            degree_type=row["degree_type"],
            capacity=row["capacity"],
            field=row["field"],
            updated_at=datetime.fromisoformat(row["updated_at"]),
            source=row["source"],
        )


class ScheduleRepository:
    """입시 일정 CRUD"""

    def __init__(self, db: Database):
        self.db = db

    async def upsert(self, event: ScheduleEvent) -> None:
        await self.db.db.execute(
            """INSERT OR REPLACE INTO schedule_events
            (id, university_id, year, schedule_type, title, description,
             start_date, end_date, category, is_national, source_url,
             updated_at, source)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                event.id, event.university_id, event.year,
                event.schedule_type.value, event.title, event.description,
                event.start_date.isoformat(),
                event.end_date.isoformat() if event.end_date else None,
                event.category, int(event.is_national),
                event.source_url, event.updated_at.isoformat(), event.source,
            ),
        )
        await self.db.db.commit()

    async def get_by_year(
        self,
        year: int,
        category: str | None = None,
        month: int | None = None,
    ) -> list[ScheduleEvent]:
        sql = "SELECT * FROM schedule_events WHERE year = ?"
        params: list[Any] = [year]

        if category:
            sql += " AND category = ?"
            params.append(category)
        if month:
            sql += " AND CAST(substr(start_date, 6, 2) AS INTEGER) = ?"
            params.append(month)

        sql += " ORDER BY start_date"
        cursor = await self.db.db.execute(sql, params)
        rows = await cursor.fetchall()
        return [self._row_to_event(row) for row in rows]

    async def count(self) -> int:
        cursor = await self.db.db.execute("SELECT COUNT(*) FROM schedule_events")
        row = await cursor.fetchone()
        return row[0] if row else 0

    def _row_to_event(self, row: Any) -> ScheduleEvent:
        from datetime import date

        return ScheduleEvent(
            id=row["id"],
            university_id=row["university_id"],
            year=row["year"],
            schedule_type=row["schedule_type"],
            title=row["title"],
            description=row["description"],
            start_date=date.fromisoformat(row["start_date"]),
            end_date=date.fromisoformat(row["end_date"]) if row["end_date"] else None,
            category=row["category"],
            is_national=bool(row["is_national"]),
            source_url=row["source_url"],
            updated_at=datetime.fromisoformat(row["updated_at"]),
            source=row["source"],
        )


class CompetitionRepository:
    """경쟁률 CRUD"""

    def __init__(self, db: Database):
        self.db = db

    async def upsert(self, rate: CompetitionRate) -> None:
        await self.db.db.execute(
            """INSERT OR REPLACE INTO competition_rates
            (id, university_id, department_id, year, category, method,
             plan_name, capacity, applicants, competition_rate,
             updated_at, source)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                rate.id, rate.university_id, rate.department_id,
                rate.year, rate.category, rate.method,
                rate.plan_name, rate.capacity, rate.applicants,
                rate.competition_rate,
                rate.updated_at.isoformat(), rate.source,
            ),
        )
        await self.db.db.commit()

    async def get_by_university(
        self,
        university_id: str,
        year: int | None = None,
        category: str | None = None,
    ) -> list[CompetitionRate]:
        sql = "SELECT * FROM competition_rates WHERE university_id = ?"
        params: list[Any] = [university_id]

        if year:
            sql += " AND year = ?"
            params.append(year)
        if category:
            sql += " AND category = ?"
            params.append(category)

        sql += " ORDER BY department_id, method"
        cursor = await self.db.db.execute(sql, params)
        rows = await cursor.fetchall()
        return [self._row_to_rate(row) for row in rows]

    async def count(self) -> int:
        cursor = await self.db.db.execute("SELECT COUNT(*) FROM competition_rates")
        row = await cursor.fetchone()
        return row[0] if row else 0

    def _row_to_rate(self, row: Any) -> CompetitionRate:
        return CompetitionRate(
            id=row["id"],
            university_id=row["university_id"],
            department_id=row["department_id"],
            year=row["year"],
            category=row["category"],
            method=row["method"],
            plan_name=row["plan_name"],
            capacity=row["capacity"],
            applicants=row["applicants"],
            competition_rate=row["competition_rate"],
            updated_at=datetime.fromisoformat(row["updated_at"]),
            source=row["source"],
        )


class NewsRepository:
    """뉴스 CRUD"""

    def __init__(self, db: Database):
        self.db = db

    async def upsert(self, news: News) -> None:
        await self.db.db.execute(
            """INSERT OR REPLACE INTO news
            (id, title, summary, content, url, category, published_at,
             source_name, tags, collected_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                news.id, news.title, news.summary, news.content,
                news.url, news.category.value,
                news.published_at.isoformat() if news.published_at else None,
                news.source_name, json.dumps(news.tags, ensure_ascii=False),
                news.collected_at.isoformat(),
            ),
        )
        await self.db.db.commit()

    async def get_latest(
        self,
        category: str | None = None,
        query: str | None = None,
        limit: int = 10,
    ) -> list[News]:
        if query:
            sql = """SELECT n.* FROM news n
                     JOIN news_fts fts ON n.rowid = fts.rowid
                     WHERE news_fts MATCH ?"""
            params: list[Any] = [query]
        else:
            sql = "SELECT * FROM news WHERE 1=1"
            params = []

        if category:
            sql += " AND category = ?"
            params.append(category)

        sql += " ORDER BY collected_at DESC LIMIT ?"
        params.append(limit)

        cursor = await self.db.db.execute(sql, params)
        rows = await cursor.fetchall()
        return [self._row_to_news(row) for row in rows]

    async def count(self) -> int:
        cursor = await self.db.db.execute("SELECT COUNT(*) FROM news")
        row = await cursor.fetchone()
        return row[0] if row else 0

    def _row_to_news(self, row: Any) -> News:
        return News(
            id=row["id"],
            title=row["title"],
            summary=row["summary"],
            content=row["content"],
            url=row["url"],
            category=row["category"],
            published_at=(
                datetime.fromisoformat(row["published_at"])
                if row["published_at"] else None
            ),
            source_name=row["source_name"],
            tags=json.loads(row["tags"]) if row["tags"] else [],
            collected_at=datetime.fromisoformat(row["collected_at"]),
        )
