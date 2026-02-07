"""입시 뉴스 데이터 모델"""

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class NewsCategory(str, Enum):
    POLICY = "정책변경"
    UNIVERSITY = "대학공지"
    SUNEUNG = "수능"
    ADMISSION = "전형변경"
    STATISTICS = "통계"
    TIPS = "입시팁"
    GENERAL = "일반"


class News(BaseModel):
    id: str = Field(description="뉴스 고유 ID")
    title: str = Field(description="제목")
    summary: str | None = Field(default=None, description="요약")
    content: str | None = Field(default=None, description="본문 일부")
    url: str = Field(description="원본 URL")
    category: NewsCategory = Field(default=NewsCategory.GENERAL, description="카테고리")
    published_at: datetime | None = Field(default=None, description="발행일")
    source_name: str = Field(description="매체명")
    tags: list[str] = Field(default_factory=list, description="태그")
    collected_at: datetime = Field(default_factory=datetime.now)
