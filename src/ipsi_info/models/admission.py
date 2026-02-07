"""입시 전형 데이터 모델"""

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class AdmissionCategory(str, Enum):
    SUSI = "수시"
    JEONGSI = "정시"


class AdmissionMethod(str, Enum):
    HAKBU_GYOGWA = "학생부교과"
    HAKBU_JONGHAP = "학생부종합"
    NONSEUL = "논술"
    SILGI = "실기/실적"
    SUNEUNG = "수능"
    SUNEUNG_PLUS = "수능+학생부"
    OTHER = "기타"


class AdmissionPlan(BaseModel):
    id: str = Field(description="전형 고유 ID")
    university_id: str = Field(description="대학 ID")
    department_id: str | None = Field(default=None, description="학과 ID")
    year: int = Field(description="입시 연도 (2027학년도 등)")
    category: AdmissionCategory = Field(description="수시/정시")
    method: AdmissionMethod = Field(description="전형 방법")
    plan_name: str = Field(description="전형명 (예: 학생부종합-네오르네상스)")
    capacity: int | None = Field(default=None, description="모집인원")
    selection_ratio: str | None = Field(default=None, description="선발 비율 정보")
    requirements: str | None = Field(default=None, description="지원 자격 요약")
    evaluation_criteria: str | None = Field(default=None, description="평가 요소")
    notes: str | None = Field(default=None, description="비고")
    source_url: str | None = Field(default=None, description="원본 URL")
    updated_at: datetime = Field(default_factory=datetime.now)
    source: str = Field(description="데이터 출처")
