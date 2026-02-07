"""데이터 수집기 베이스 클래스"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class CollectResult:
    """수집 결과"""

    success: bool
    source: str
    collected_count: int = 0
    errors: list[str] = field(default_factory=list)
    collected_at: datetime = field(default_factory=datetime.now)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "success": self.success,
            "source": self.source,
            "collected_count": self.collected_count,
            "errors": self.errors,
            "collected_at": self.collected_at.isoformat(),
            "metadata": self.metadata,
        }


class BaseCollector(ABC):
    """데이터 수집기 기본 클래스

    모든 수집기는 이 클래스를 상속받아 구현합니다.
    각 수집기는 자신이 지원하는 메서드만 구현하면 됩니다.
    """

    @property
    @abstractmethod
    def source_name(self) -> str:
        """데이터 소스 이름"""
        ...

    @abstractmethod
    async def collect_universities(self) -> CollectResult:
        """대학 정보 수집"""
        ...

    async def collect_departments(self, university_id: str | None = None) -> CollectResult:
        """학과 정보 수집"""
        return CollectResult(
            success=False, source=self.source_name,
            errors=[f"{self.source_name}은(는) 학과 수집을 지원하지 않습니다"],
        )

    async def collect_admissions(self, university_id: str, year: int) -> CollectResult:
        """전형 정보 수집"""
        return CollectResult(
            success=False, source=self.source_name,
            errors=[f"{self.source_name}은(는) 전형 수집을 지원하지 않습니다"],
        )

    async def collect_schedules(self, year: int) -> CollectResult:
        """입시 일정 수집"""
        return CollectResult(
            success=False, source=self.source_name,
            errors=[f"{self.source_name}은(는) 일정 수집을 지원하지 않습니다"],
        )

    async def collect_competition_rates(
        self, university_id: str, year: int
    ) -> CollectResult:
        """경쟁률 수집"""
        return CollectResult(
            success=False, source=self.source_name,
            errors=[f"{self.source_name}은(는) 경쟁률 수집을 지원하지 않습니다"],
        )

    async def collect_news(self) -> CollectResult:
        """뉴스 수집"""
        return CollectResult(
            success=False, source=self.source_name,
            errors=[f"{self.source_name}은(는) 뉴스 수집을 지원하지 않습니다"],
        )

    @abstractmethod
    async def health_check(self) -> bool:
        """API 연결 상태 확인"""
        ...
