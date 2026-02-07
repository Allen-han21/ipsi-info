"""입시 일정 데이터 모델"""

from datetime import date, datetime
from enum import Enum

from pydantic import BaseModel, Field


class ScheduleType(str, Enum):
    APPLICATION = "원서접수"
    DOCUMENT = "서류제출"
    EXAM = "시험"
    INTERVIEW = "면접"
    PRACTICAL = "실기"
    RESULT = "합격자발표"
    REGISTRATION = "등록"
    SUNEUNG = "수능"
    SUNEUNG_SCORE = "수능성적발표"
    OTHER = "기타"


class ScheduleEvent(BaseModel):
    id: str = Field(description="일정 고유 ID")
    university_id: str | None = Field(default=None, description="대학 ID (전체 일정은 None)")
    year: int = Field(description="입시 연도")
    schedule_type: ScheduleType = Field(description="일정 유형")
    title: str = Field(description="일정 제목")
    description: str | None = Field(default=None, description="상세 설명")
    start_date: date = Field(description="시작일")
    end_date: date | None = Field(default=None, description="종료일")
    category: str | None = Field(default=None, description="수시/정시/공통")
    is_national: bool = Field(default=False, description="전국 공통 일정 여부")
    source_url: str | None = Field(default=None, description="출처 URL")
    updated_at: datetime = Field(default_factory=datetime.now)
    source: str = Field(description="데이터 출처")
