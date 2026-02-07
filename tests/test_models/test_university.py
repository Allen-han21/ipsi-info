"""University 모델 테스트"""

from ipsi_info.models.university import Department, Region, University, UniversityType


def test_university_creation():
    univ = University(
        id="test001",
        name="서울대학교",
        university_type=UniversityType.UNIVERSITY,
        region=Region.SEOUL,
        is_national=True,
        source="test",
    )
    assert univ.name == "서울대학교"
    assert univ.region == Region.SEOUL
    assert univ.is_national is True


def test_department_creation():
    dept = Department(
        id="dept001",
        university_id="test001",
        name="컴퓨터공학부",
        college="공과대학",
        field="공학",
        source="test",
    )
    assert dept.name == "컴퓨터공학부"
    assert dept.field == "공학"


def test_university_json_serialization():
    univ = University(
        id="test001",
        name="서울대학교",
        university_type=UniversityType.UNIVERSITY,
        region=Region.SEOUL,
        source="test",
    )
    data = univ.model_dump(mode="json")
    assert data["name"] == "서울대학교"
    assert data["region"] == "서울"
    assert data["university_type"] == "university"
