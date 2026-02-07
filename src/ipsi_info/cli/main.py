"""ipsi-info CLI 도구"""

from __future__ import annotations

import asyncio

import typer
from rich.console import Console
from rich.table import Table

app = typer.Typer(name="ipsi-collect", help="대입 정보 수집 CLI", no_args_is_help=True)
console = Console()


@app.command()
def collect(
    source: str = typer.Option("all", help="수집 소스 (all, data-go-kr)"),
    year: int = typer.Option(2027, help="입시 연도"),
):
    """데이터 수집 실행"""
    asyncio.run(_collect(source, year))


async def _collect(source: str, year: int):
    from ipsi_info.collectors.data_go_kr import DataGoKrCollector
    from ipsi_info.store.database import Database
    from ipsi_info.store.repository import DepartmentRepository, UniversityRepository

    async with Database() as db:
        if source in ("all", "data-go-kr"):
            collector = DataGoKrCollector()

            # 대학 수집
            console.print("[bold blue]대학 정보 수집 중...[/]")
            result = await collector.collect_universities()

            if result.success:
                repo = UniversityRepository(db)
                universities = result.metadata.get("universities", [])
                from ipsi_info.models.university import University
                count = 0
                for u_data in universities:
                    univ = University(**u_data)
                    await repo.upsert(univ)
                    count += 1
                console.print(f"  [green]✓[/] {count}개 대학 저장")
            else:
                console.print(f"  [red]✗[/] 수집 실패: {result.errors}")

            # 학과 수집
            console.print("[bold blue]학과 정보 수집 중...[/]")
            dept_result = await collector.collect_departments()

            if dept_result.success:
                dept_repo = DepartmentRepository(db)
                departments = dept_result.metadata.get("departments", [])
                from ipsi_info.models.university import Department
                count = 0
                for d_data in departments:
                    dept = Department(**d_data)
                    await dept_repo.upsert(dept)
                    count += 1
                console.print(f"  [green]✓[/] {count}개 학과 저장")
            else:
                console.print(f"  [red]✗[/] 학과 수집 실패: {dept_result.errors}")

            await collector.close()

        console.print("\n[bold green]수집 완료![/]")


@app.command()
def status():
    """데이터베이스 현황 조회"""
    asyncio.run(_status())


async def _status():
    from ipsi_info.store.database import Database
    from ipsi_info.store.repository import (
        CompetitionRepository,
        DepartmentRepository,
        NewsRepository,
        ScheduleRepository,
        UniversityRepository,
    )

    try:
        async with Database() as db:
            table = Table(title="ipsi-info 데이터 현황")
            table.add_column("테이블", style="cyan")
            table.add_column("건수", justify="right", style="green")

            counts = {
                "대학 (universities)": await UniversityRepository(db).count(),
                "학과 (departments)": await DepartmentRepository(db).count(),
                "일정 (schedule_events)": await ScheduleRepository(db).count(),
                "경쟁률 (competition_rates)": await CompetitionRepository(db).count(),
                "뉴스 (news)": await NewsRepository(db).count(),
            }

            for name, count in counts.items():
                table.add_row(name, str(count))

            console.print(table)
    except Exception as e:
        console.print(f"[red]DB 접근 오류: {e}[/]")
        console.print("힌트: 먼저 'ipsi-collect collect'을 실행하세요.")


@app.command()
def search(query: str = typer.Argument(help="검색어 (대학명/학과명)")):
    """대학/학과 빠른 검색"""
    asyncio.run(_search(query))


async def _search(query: str):
    from ipsi_info.store.database import Database
    from ipsi_info.store.repository import DepartmentRepository, UniversityRepository

    try:
        async with Database() as db:
            # 대학 검색
            univ_repo = UniversityRepository(db)
            univs = await univ_repo.search(query=query, limit=10)

            if univs:
                table = Table(title=f"대학 검색: '{query}'")
                table.add_column("대학명", style="cyan")
                table.add_column("지역", style="yellow")
                table.add_column("유형")
                table.add_column("설립", justify="right")
                table.add_column("정원", justify="right")

                for u in univs:
                    table.add_row(
                        u.name,
                        u.region.value,
                        u.university_type.value,
                        "국공립" if u.is_national else "사립",
                        str(u.total_capacity or "-"),
                    )
                console.print(table)
            else:
                console.print(f"[yellow]'{query}'에 해당하는 대학이 없습니다.[/]")

            # 학과 검색
            dept_repo = DepartmentRepository(db)
            depts = await dept_repo.search(query=query, limit=10)

            if depts:
                table = Table(title=f"학과 검색: '{query}'")
                table.add_column("학과명", style="cyan")
                table.add_column("계열", style="yellow")
                table.add_column("정원", justify="right")

                for d in depts:
                    table.add_row(
                        d.name,
                        d.field or "-",
                        str(d.capacity or "-"),
                    )
                console.print(table)

    except Exception as e:
        console.print(f"[red]검색 오류: {e}[/]")
        console.print("힌트: 먼저 'ipsi-collect collect'을 실행하세요.")


@app.command()
def init():
    """데이터베이스 초기화"""
    asyncio.run(_init())


async def _init():
    from ipsi_info.store.database import Database

    async with Database() as db:
        console.print("[green]✓ 데이터베이스 초기화 완료[/]")
        console.print(f"  경로: {db.db_path}")


if __name__ == "__main__":
    app()
