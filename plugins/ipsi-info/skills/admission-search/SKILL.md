---
name: admission-search
description: "대학/학과/전형 검색. '대학 검색', '학과 찾기', '전형 조회' 시 활성화."
version: 1.0.0
---

# 대학/전형 검색

MCP 도구를 통해 대학, 학과, 전형 정보를 검색합니다.

## 사용 시점
- "서울대 전형", "연세대 학과", "경영학과 있는 대학"
- "수시 학생부종합", "정시 모집요강"
- `/admission-search`

## 워크플로우

### Step 1: 사용자 의도 파악
- 대학 검색 / 학과 검색 / 전형 조회 / 대학 비교 중 판단

### Step 2: MCP 도구 호출
- `search_universities` - 대학 검색
- `get_departments` - 학과 검색
- `compare_universities` - 대학 비교

### Step 3: 결과 정리
- 표 형태로 정리하여 출력
- 관련 일정이 있으면 `get_schedule`도 호출하여 함께 안내

## 예제
```
사용자: 서울에 있는 교육대학 알려줘
→ search_universities(region="서울", university_type="education")

사용자: 서울대와 연세대 비교해줘
→ compare_universities(university_names=["서울대", "연세대"])
```
