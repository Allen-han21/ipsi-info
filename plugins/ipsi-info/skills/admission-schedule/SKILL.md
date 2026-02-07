---
name: admission-schedule
description: "입시 일정 조회. '입시 일정', '원서접수 언제', '수능 날짜' 시 활성화."
version: 1.0.0
---

# 입시 일정 조회

입시 일정을 D-day 포함 타임라인으로 조회합니다.

## 사용 시점
- "다음달 입시 일정", "수시 원서접수 언제"
- "수능 날짜", "합격자 발표일"
- `/admission-schedule`

## 워크플로우

### Step 1: MCP 도구 호출
- `get_schedule` 호출 (year, category, month 파라미터)

### Step 2: 결과 정리
- 타임라인 형태로 정리
- D-day 강조 표시
- 이번 달/다음 달 일정 우선

## 예제
```
사용자: 9월 입시 일정 알려줘
→ get_schedule(year=2027, month=9)

사용자: 수시 일정만 보여줘
→ get_schedule(year=2027, category="수시")
```
