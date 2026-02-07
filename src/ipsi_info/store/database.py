"""SQLite 데이터베이스 관리"""

from pathlib import Path

import aiosqlite

from ipsi_info.config import get_settings

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS universities (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    english_name TEXT,
    university_type TEXT NOT NULL,
    region TEXT NOT NULL,
    address TEXT,
    website TEXT,
    admission_website TEXT,
    established_year INTEGER,
    is_national INTEGER DEFAULT 0,
    total_capacity INTEGER,
    updated_at TEXT NOT NULL,
    source TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS departments (
    id TEXT PRIMARY KEY,
    university_id TEXT NOT NULL REFERENCES universities(id),
    name TEXT NOT NULL,
    college TEXT,
    degree_type TEXT DEFAULT '학사',
    capacity INTEGER,
    field TEXT,
    updated_at TEXT NOT NULL,
    source TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS admission_plans (
    id TEXT PRIMARY KEY,
    university_id TEXT NOT NULL REFERENCES universities(id),
    department_id TEXT REFERENCES departments(id),
    year INTEGER NOT NULL,
    category TEXT NOT NULL,
    method TEXT NOT NULL,
    plan_name TEXT NOT NULL,
    capacity INTEGER,
    selection_ratio TEXT,
    requirements TEXT,
    evaluation_criteria TEXT,
    notes TEXT,
    source_url TEXT,
    updated_at TEXT NOT NULL,
    source TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS schedule_events (
    id TEXT PRIMARY KEY,
    university_id TEXT REFERENCES universities(id),
    year INTEGER NOT NULL,
    schedule_type TEXT NOT NULL,
    title TEXT NOT NULL,
    description TEXT,
    start_date TEXT NOT NULL,
    end_date TEXT,
    category TEXT,
    is_national INTEGER DEFAULT 0,
    source_url TEXT,
    updated_at TEXT NOT NULL,
    source TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS competition_rates (
    id TEXT PRIMARY KEY,
    university_id TEXT NOT NULL REFERENCES universities(id),
    department_id TEXT REFERENCES departments(id),
    year INTEGER NOT NULL,
    category TEXT NOT NULL,
    method TEXT NOT NULL,
    plan_name TEXT,
    capacity INTEGER,
    applicants INTEGER,
    competition_rate REAL,
    updated_at TEXT NOT NULL,
    source TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS cutoff_scores (
    id TEXT PRIMARY KEY,
    university_id TEXT NOT NULL REFERENCES universities(id),
    department_id TEXT REFERENCES departments(id),
    year INTEGER NOT NULL,
    category TEXT NOT NULL,
    method TEXT NOT NULL,
    cutoff_type TEXT NOT NULL,
    score REAL,
    percentile REAL,
    grade REAL,
    notes TEXT,
    updated_at TEXT NOT NULL,
    source TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS news (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    summary TEXT,
    content TEXT,
    url TEXT NOT NULL UNIQUE,
    category TEXT DEFAULT '일반',
    published_at TEXT,
    source_name TEXT NOT NULL,
    tags TEXT,
    collected_at TEXT NOT NULL
);

-- 인덱스
CREATE INDEX IF NOT EXISTS idx_dept_univ ON departments(university_id);
CREATE INDEX IF NOT EXISTS idx_admission_univ_year ON admission_plans(university_id, year);
CREATE INDEX IF NOT EXISTS idx_schedule_year ON schedule_events(year, start_date);
CREATE INDEX IF NOT EXISTS idx_competition_univ_year ON competition_rates(university_id, year);
CREATE INDEX IF NOT EXISTS idx_news_published ON news(published_at DESC);

-- FTS5 전문검색
CREATE VIRTUAL TABLE IF NOT EXISTS universities_fts USING fts5(
    name, english_name, region,
    content='universities', content_rowid='rowid'
);
CREATE VIRTUAL TABLE IF NOT EXISTS departments_fts USING fts5(
    name, college, field,
    content='departments', content_rowid='rowid'
);
CREATE VIRTUAL TABLE IF NOT EXISTS news_fts USING fts5(
    title, summary, content,
    content='news', content_rowid='rowid'
);
"""


class Database:
    """SQLite 데이터베이스"""

    def __init__(self, db_path: Path | None = None):
        if db_path is None:
            settings = get_settings()
            db_path = settings.db_path
        self.db_path = db_path
        self._db: aiosqlite.Connection | None = None

    async def connect(self) -> None:
        self._db = await aiosqlite.connect(self.db_path)
        self._db.row_factory = aiosqlite.Row
        await self._db.execute("PRAGMA journal_mode=WAL")
        await self._db.execute("PRAGMA foreign_keys=ON")

    async def initialize(self) -> None:
        """테이블 생성"""
        assert self._db is not None, "connect() 먼저 호출하세요"
        await self._db.executescript(SCHEMA_SQL)
        await self._db.commit()

    @property
    def db(self) -> aiosqlite.Connection:
        assert self._db is not None, "connect() 먼저 호출하세요"
        return self._db

    async def close(self) -> None:
        if self._db:
            await self._db.close()
            self._db = None

    async def __aenter__(self):
        await self.connect()
        await self.initialize()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()
