"""공공데이터포털 (data.go.kr) 수집기

주요 API:
- 전국대학및전문대학정보표준데이터
- 전국대학별입학정원정보표준데이터
- 전국대학별학과정보표준데이터
"""

from __future__ import annotations

import asyncio
import hashlib
import logging
from datetime import datetime
from typing import Any

import httpx

from ipsi_info.collectors.base import BaseCollector, CollectResult
from ipsi_info.config import get_settings
from ipsi_info.models.university import Department, Region, University, UniversityType

logger = logging.getLogger(__name__)

# 공공데이터포털 표준데이터 API 엔드포인트
UNIVERSITY_API = "https://api.odcloud.kr/api/15107736/v1/uddi:edbc0e01-2522-4084-9f42-2aeaa39e792d"
DEPARTMENT_API = "https://api.odcloud.kr/api/15107737/v1/uddi:28aa5b04-d260-40d5-a8e8-33b0b6b58927"

# 지역명 매핑 (공공데이터 → Region enum)
REGION_MAP: dict[str, Region] = {
    "서울특별시": Region.SEOUL, "서울": Region.SEOUL,
    "부산광역시": Region.BUSAN, "부산": Region.BUSAN,
    "대구광역시": Region.DAEGU, "대구": Region.DAEGU,
    "인천광역시": Region.INCHEON, "인천": Region.INCHEON,
    "광주광역시": Region.GWANGJU, "광주": Region.GWANGJU,
    "대전광역시": Region.DAEJEON, "대전": Region.DAEJEON,
    "울산광역시": Region.ULSAN, "울산": Region.ULSAN,
    "세종특별자치시": Region.SEJONG, "세종": Region.SEJONG,
    "경기도": Region.GYEONGGI, "경기": Region.GYEONGGI,
    "강원특별자치도": Region.GANGWON, "강원도": Region.GANGWON, "강원": Region.GANGWON,
    "충청북도": Region.CHUNGBUK, "충북": Region.CHUNGBUK,
    "충청남도": Region.CHUNGNAM, "충남": Region.CHUNGNAM,
    "전북특별자치도": Region.JEONBUK, "전라북도": Region.JEONBUK, "전북": Region.JEONBUK,
    "전라남도": Region.JEONNAM, "전남": Region.JEONNAM,
    "경상북도": Region.GYEONGBUK, "경북": Region.GYEONGBUK,
    "경상남도": Region.GYEONGNAM, "경남": Region.GYEONGNAM,
    "제주특별자치도": Region.JEJU, "제주": Region.JEJU,
}

# 학교 유형 매핑
TYPE_MAP: dict[str, UniversityType] = {
    "대학": UniversityType.UNIVERSITY,
    "대학교": UniversityType.UNIVERSITY,
    "산업대학": UniversityType.INDUSTRIAL,
    "교육대학": UniversityType.EDUCATION,
    "전문대학": UniversityType.COLLEGE,
    "사이버대학": UniversityType.CYBER,
    "원격대학": UniversityType.CYBER,
}


def _parse_region(raw: str) -> Region:
    """지역명 파싱"""
    for key, region in REGION_MAP.items():
        if key in raw:
            return region
    return Region.SEOUL  # fallback


def _parse_type(raw: str) -> UniversityType:
    """학교 유형 파싱"""
    for key, utype in TYPE_MAP.items():
        if key in raw:
            return utype
    return UniversityType.UNIVERSITY  # fallback


def _make_id(source: str, *parts: str) -> str:
    """고유 ID 생성"""
    raw = f"{source}:" + ":".join(parts)
    return hashlib.md5(raw.encode()).hexdigest()[:12]


class DataGoKrCollector(BaseCollector):
    """공공데이터포털 API 수집기"""

    def __init__(self):
        settings = get_settings()
        self.api_key = settings.api_keys.data_go_kr_api_key
        self.delay = settings.collector.request_delay
        self.max_retries = settings.collector.max_retries
        self.client = httpx.AsyncClient(timeout=settings.collector.timeout)

    @property
    def source_name(self) -> str:
        return "data.go.kr"

    async def health_check(self) -> bool:
        """API 키 유효성 확인"""
        if not self.api_key:
            logger.warning("DATA_GO_KR_API_KEY가 설정되지 않았습니다")
            return False
        try:
            resp = await self._request(UNIVERSITY_API, page=1, per_page=1)
            return resp is not None
        except Exception as e:
            logger.error(f"Health check 실패: {e}")
            return False

    async def collect_universities(self) -> CollectResult:
        """전국 대학 목록 수집"""
        if not self.api_key:
            return CollectResult(
                success=False, source=self.source_name,
                errors=["DATA_GO_KR_API_KEY가 설정되지 않았습니다"],
            )

        universities: list[University] = []
        errors: list[str] = []
        page = 1
        per_page = 100

        while True:
            data = await self._request(UNIVERSITY_API, page=page, per_page=per_page)
            if data is None:
                errors.append(f"페이지 {page} 요청 실패")
                break

            items = data.get("data", [])
            if not items:
                break

            for item in items:
                try:
                    univ = self._parse_university(item)
                    if univ:
                        universities.append(univ)
                except Exception as e:
                    errors.append(f"파싱 오류: {e} - {item.get('학교명', 'unknown')}")

            total = data.get("totalCount", 0)
            if page * per_page >= total:
                break

            page += 1
            await asyncio.sleep(self.delay)

        return CollectResult(
            success=len(universities) > 0,
            source=self.source_name,
            collected_count=len(universities),
            errors=errors,
            metadata={
                "universities": [u.model_dump(mode="json") for u in universities],
            },
        )

    async def collect_departments(self, university_id: str | None = None) -> CollectResult:
        """학과 정보 수집"""
        if not self.api_key:
            return CollectResult(
                success=False, source=self.source_name,
                errors=["DATA_GO_KR_API_KEY가 설정되지 않았습니다"],
            )

        departments: list[Department] = []
        errors: list[str] = []
        page = 1
        per_page = 100

        while True:
            data = await self._request(DEPARTMENT_API, page=page, per_page=per_page)
            if data is None:
                errors.append(f"페이지 {page} 요청 실패")
                break

            items = data.get("data", [])
            if not items:
                break

            for item in items:
                try:
                    dept = self._parse_department(item)
                    if dept:
                        departments.append(dept)
                except Exception as e:
                    errors.append(f"파싱 오류: {e}")

            total = data.get("totalCount", 0)
            if page * per_page >= total:
                break

            page += 1
            await asyncio.sleep(self.delay)

        return CollectResult(
            success=len(departments) > 0,
            source=self.source_name,
            collected_count=len(departments),
            errors=errors,
            metadata={
                "departments": [d.model_dump(mode="json") for d in departments],
            },
        )

    async def _request(
        self, url: str, page: int = 1, per_page: int = 100
    ) -> dict[str, Any] | None:
        """API 요청 (재시도 포함)"""
        params = {
            "serviceKey": self.api_key,
            "page": page,
            "perPage": per_page,
            "returnType": "JSON",
        }

        for attempt in range(self.max_retries):
            try:
                resp = await self.client.get(url, params=params)
                if resp.status_code == 200:
                    return resp.json()
                logger.warning(f"API 응답 {resp.status_code}: {resp.text[:200]}")
            except Exception as e:
                logger.warning(f"요청 실패 (시도 {attempt + 1}): {e}")
                if attempt < self.max_retries - 1:
                    await asyncio.sleep(self.delay * (attempt + 1))

        return None

    def _parse_university(self, item: dict[str, Any]) -> University | None:
        """API 응답 → University 모델 변환"""
        name = item.get("학교명", "").strip()
        if not name:
            return None

        region_raw = item.get("지역", "") or item.get("소재지", "") or ""
        type_raw = item.get("학교종류명", "") or item.get("학교구분", "") or "대학"
        is_national = "국립" in (item.get("설립구분", "") or "")

        return University(
            id=_make_id("datagokr", name),
            name=name,
            english_name=item.get("영문학교명"),
            university_type=_parse_type(type_raw),
            region=_parse_region(region_raw),
            address=item.get("주소") or item.get("소재지주소"),
            website=item.get("홈페이지주소") or item.get("홈페이지"),
            admission_website=None,
            established_year=self._parse_year(item.get("설립일자")),
            is_national=is_national,
            total_capacity=self._parse_int(item.get("입학정원")),
            updated_at=datetime.now(),
            source=self.source_name,
        )

    def _parse_department(self, item: dict[str, Any]) -> Department | None:
        """API 응답 → Department 모델 변환"""
        name = item.get("학과명", "").strip()
        school = item.get("학교명", "").strip()
        if not name or not school:
            return None

        return Department(
            id=_make_id("datagokr", school, name),
            university_id=_make_id("datagokr", school),
            name=name,
            college=item.get("단과대학명"),
            degree_type=item.get("학위과정명", "학사"),
            capacity=self._parse_int(item.get("입학정원")),
            field=item.get("계열명"),
            updated_at=datetime.now(),
            source=self.source_name,
        )

    @staticmethod
    def _parse_year(raw: Any) -> int | None:
        if raw is None:
            return None
        try:
            s = str(raw)[:4]
            return int(s) if s.isdigit() else None
        except (ValueError, TypeError):
            return None

    @staticmethod
    def _parse_int(raw: Any) -> int | None:
        if raw is None:
            return None
        try:
            return int(raw)
        except (ValueError, TypeError):
            return None

    async def close(self) -> None:
        await self.client.aclose()
