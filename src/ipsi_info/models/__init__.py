"""대입 정보 데이터 모델"""

from ipsi_info.models.admission import AdmissionCategory, AdmissionMethod, AdmissionPlan
from ipsi_info.models.competition import CompetitionRate, CutoffScore
from ipsi_info.models.news import News, NewsCategory
from ipsi_info.models.schedule import ScheduleEvent, ScheduleType
from ipsi_info.models.university import Department, Region, University, UniversityType

__all__ = [
    "University",
    "UniversityType",
    "Region",
    "Department",
    "AdmissionPlan",
    "AdmissionCategory",
    "AdmissionMethod",
    "ScheduleEvent",
    "ScheduleType",
    "CompetitionRate",
    "CutoffScore",
    "News",
    "NewsCategory",
]
