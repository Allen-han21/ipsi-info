"""경쟁률 및 합격선 데이터 모델"""

from datetime import datetime

from pydantic import BaseModel, Field


class CompetitionRate(BaseModel):
    id: str = Field(description="고유 ID")
    university_id: str = Field(description="대학 ID")
    department_id: str | None = Field(default=None, description="학과 ID")
    year: int = Field(description="입시 연도")
    category: str = Field(description="수시/정시")
    method: str = Field(description="전형 방법")
    plan_name: str | None = Field(default=None, description="전형명")
    capacity: int | None = Field(default=None, description="모집인원")
    applicants: int | None = Field(default=None, description="지원자수")
    competition_rate: float | None = Field(default=None, description="경쟁률")
    updated_at: datetime = Field(default_factory=datetime.now)
    source: str = Field(description="데이터 출처")


class CutoffScore(BaseModel):
    id: str = Field(description="고유 ID")
    university_id: str = Field(description="대학 ID")
    department_id: str | None = Field(default=None, description="학과 ID")
    year: int = Field(description="입시 연도")
    category: str = Field(description="수시/정시")
    method: str = Field(description="전형 방법")
    cutoff_type: str = Field(description="합격선 유형 (최초합격, 추가합격 등)")
    score: float | None = Field(default=None, description="합격선 점수")
    percentile: float | None = Field(default=None, description="백분위")
    grade: float | None = Field(default=None, description="내신 등급")
    notes: str | None = Field(default=None, description="비고")
    updated_at: datetime = Field(default_factory=datetime.now)
    source: str = Field(description="데이터 출처")
