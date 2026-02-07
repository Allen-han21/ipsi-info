"""대학 및 학과 데이터 모델"""

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field


class UniversityType(str, Enum):
    UNIVERSITY = "university"
    COLLEGE = "college"
    EDUCATION = "education"
    INDUSTRIAL = "industrial"
    CYBER = "cyber"


class Region(str, Enum):
    SEOUL = "서울"
    BUSAN = "부산"
    DAEGU = "대구"
    INCHEON = "인천"
    GWANGJU = "광주"
    DAEJEON = "대전"
    ULSAN = "울산"
    SEJONG = "세종"
    GYEONGGI = "경기"
    GANGWON = "강원"
    CHUNGBUK = "충북"
    CHUNGNAM = "충남"
    JEONBUK = "전북"
    JEONNAM = "전남"
    GYEONGBUK = "경북"
    GYEONGNAM = "경남"
    JEJU = "제주"


class University(BaseModel):
    id: str = Field(description="대학 고유 ID (공공데이터 코드)")
    name: str = Field(description="대학명")
    english_name: str | None = Field(default=None, description="영문명")
    university_type: UniversityType = Field(description="대학 유형")
    region: Region = Field(description="소재 지역")
    address: str | None = Field(default=None, description="주소")
    website: str | None = Field(default=None, description="홈페이지 URL")
    admission_website: str | None = Field(default=None, description="입학처 URL")
    established_year: int | None = Field(default=None, description="설립연도")
    is_national: bool = Field(default=False, description="국공립 여부")
    total_capacity: int | None = Field(default=None, description="총 입학정원")
    updated_at: datetime = Field(default_factory=datetime.now)
    source: str = Field(description="데이터 출처")


class Department(BaseModel):
    id: str = Field(description="학과 고유 ID")
    university_id: str = Field(description="소속 대학 ID")
    name: str = Field(description="학과명")
    college: str | None = Field(default=None, description="소속 단과대학")
    degree_type: str = Field(default="학사", description="학위 유형")
    capacity: int | None = Field(default=None, description="모집 정원")
    field: str | None = Field(default=None, description="계열 (인문, 자연, 공학 등)")
    updated_at: datetime = Field(default_factory=datetime.now)
    source: str = Field(description="데이터 출처")
