import argparse
import logging
import sys
from pathlib import Path

from budget_app.errors import (
    ExitCode,
    CSVFormatError,
    CSVStorageError
)
from budget_app.repository import TransactionRepository
from budget_app.category_repository import CategoryRepository
from budget_app.budget_repository import BudgetRepository
from budget_app.backup_service import create_backup
from budget_app.recurring_repository import RecurringRepository
from budget_app.cli import (
    handle_add,
    handle_delete,
    handle_update,
    handle_summary,
    handle_category_add,
    handle_category_list,
    handle_category_remove,
    handle_budget_set,
    handle_budget_show,
    handle_export,
    handle_import
)
from budget_app.recurring_cli import (
    handle_recurring_add,
    handle_recurring_list,
    handle_recurring_generate
)
from budget_app.table_cli import (
    handle_table_list,
    handle_table_search
)


def positive_int(value: str) -> int:
    try:
        number = int(value)
        if number <= 0:
            raise ValueError
        return number
    except ValueError:
        raise argparse.ArgumentTypeError(
            "1 이상의 정수로 입력하세요."
        ) from None


def positive_amount(value: str) -> int:
    try:
        number = int(value)
        if number <= 0:
            raise ValueError
        return number
    except ValueError:
        raise argparse.ArgumentTypeError(
            "예산은 1 이상의 정수로 입력하세요."
        ) from None


# (메시지에 포함된 키워드, 힌트) 목록입니다.
# 위에서부터 차례로 검사하므로 구체적인 항목을 앞에 둡니다.
ERROR_HINTS: list[tuple[tuple[str, ...], str]] = [
    (
        ("사용 중인 카테고리",),
        "해당 카테고리를 쓰는 거래를 수정하거나 삭제한 뒤 다시 시도하세요."
    ),
    (
        ("이미 등록된 카테고리",),
        "category list로 현재 등록된 카테고리를 확인하세요."
    ),
    (
        ("카테고리",),
        "category list로 목록을 확인하고, 없으면 "
        "category add -name 카테고리명으로 먼저 등록하세요."
    ),
    (
        ("거래 유형",),
        "거래 유형은 income(수입) 또는 expense(지출) 중 하나로 입력하세요."
    ),
    (
        ("시작 날짜는 종료 날짜",),
        "-from 날짜가 -to 날짜보다 늦지 않도록 다시 입력하세요."
    ),
    (
        ("-month", "-from", "-to"),
        "-month 하나만 쓰거나, -from과 -to를 함께 지정하세요."
    ),
    (
        ("날짜",),
        "날짜를 YYYY-MM-DD 형식으로 입력하세요. 예: 2026-12-15"
    ),
    (
        ("월은", "월 형식"),
        "월을 YYYY-MM 형식으로 입력하세요. 예: 2026-12"
    ),
    (
        ("금액", "예산"),
        "금액과 예산은 1 이상의 정수로 입력하세요."
    ),
    (
        ("ID",),
        "list 또는 search로 거래 ID를 확인한 뒤 다시 실행하세요."
    ),
]


def error_hint(error: Exception) -> str:
    message = str(error)

    for keywords, hint in ERROR_HINTS:
        if any(keyword in message for keyword in keywords):
            return hint

    return "명령어의 옵션과 입력값을 확인한 뒤 다시 실행하세요."


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="python -m budget_app",
        description="나만의 용돈 기입장",
        add_help=False
    )
    parser.add_argument("-help", action="help")
    parser.add_argument(
        "-data-dir",
        type=Path,
        default=Path("data"),
        help="데이터 저장 폴더 (기본값: ./data)"
    )

    subparsers = parser.add_subparsers(dest="command")

    subparsers.add_parser("add")

    list_parser = subparsers.add_parser("list")
    list_parser.add_argument(
        "-limit",
        type=positive_int,
        default=10,
        help="조회할 거래 개수 (기본값: 10)"
    )

    delete_parser = subparsers.add_parser("delete")
    delete_parser.add_argument("-id", required=True, help="삭제할 거래 ID")

    update_parser = subparsers.add_parser("update")
    update_parser.add_argument("-id", required=True, help="수정할 거래 ID")

    search_parser = subparsers.add_parser("search")
    search_parser.add_argument("-from", dest="from_date", help="시작 날짜")
    search_parser.add_argument("-to", dest="to_date", help="종료 날짜")
    search_parser.add_argument("-category", help="카테고리")
    search_parser.add_argument("-type", dest="transaction_type", help="income/expense")
    search_parser.add_argument("-q", help="메모 검색어")
    search_parser.add_argument("-tag", help="태그")

    summary_parser = subparsers.add_parser("summary")
    summary_parser.add_argument("-month", required=True, help="요약할 월 (YYYY-MM)")
    summary_parser.add_argument(
        "-top",
        type=positive_int,
        default=3,
        help="지출 카테고리 TOP 개수 (기본값: 3)"
    )

    category_parser = subparsers.add_parser("category")
    category_subparsers = category_parser.add_subparsers(
        dest="category_command"
    )
    category_add_parser = category_subparsers.add_parser("add")
    category_add_parser.add_argument("-name", required=True, help="추가할 카테고리명")
    category_subparsers.add_parser("list")
    category_remove_parser = category_subparsers.add_parser("remove")
    category_remove_parser.add_argument("-name", required=True, help="삭제할 카테고리명")

    budget_parser = subparsers.add_parser("budget")
    budget_subparsers = budget_parser.add_subparsers(
        dest="budget_command"
    )
    budget_set_parser = budget_subparsers.add_parser("set")
    budget_set_parser.add_argument("-month", required=True, help="예산 월 (YYYY-MM)")
    budget_set_parser.add_argument(
        "-amount",
        type=positive_amount,
        required=True,
        help="예산 금액"
    )
    budget_show_parser = budget_subparsers.add_parser("show")
    budget_show_parser.add_argument("-month", required=True, help="조회할 월 (YYYY-MM)")

    export_parser = subparsers.add_parser("export")
    export_parser.add_argument("-out", required=True, help="저장할 CSV 파일")
    export_parser.add_argument("-month", help="내보낼 월 (YYYY-MM)")
    export_parser.add_argument("-from", dest="from_date", help="시작 날짜")
    export_parser.add_argument("-to", dest="to_date", help="종료 날짜")

    import_parser = subparsers.add_parser("import")
    import_parser.add_argument("-from", dest="from_path", required=True, help="가져올 CSV 파일")
    import_parser.add_argument(
        "-strict",
        action="store_true",
        help="오류 행이 있으면 전체 가져오기를 취소합니다."
    )

    subparsers.add_parser("backup")

    recurring_parser = subparsers.add_parser("recurring")
    recurring_subparsers = recurring_parser.add_subparsers(
        dest="recurring_command"
    )
    recurring_subparsers.add_parser("add")
    recurring_subparsers.add_parser("list")
    recurring_generate_parser = recurring_subparsers.add_parser("generate")
    recurring_generate_parser.add_argument("-month", required=True, help="생성할 월 (YYYY-MM)")

    args = parser.parse_args()

    logging.basicConfig(
        level=logging.INFO,
        format="%(message)s"
    )

    try:
        repository = TransactionRepository(args.data_dir)
        category_repository = CategoryRepository(args.data_dir)
        budget_repository = BudgetRepository(args.data_dir)
        recurring_repository = RecurringRepository(args.data_dir)

        if args.command == "add":
            handle_add(repository, category_repository)

        elif args.command == "list":
            handle_table_list(repository, args.limit)

        elif args.command == "delete":
            handle_delete(repository, args.id)

        elif args.command == "update":
            handle_update(repository, args.id, category_repository)

        elif args.command == "search":
            handle_table_search(
                repository,
                from_date=args.from_date,
                to_date=args.to_date,
                category=args.category,
                transaction_type=args.transaction_type,
                q=args.q,
                tag=args.tag
            )

        elif args.command == "summary":
            handle_summary(
                repository,
                args.month,
                budget_repository,
                top_n=args.top
            )

        elif args.command == "category":
            if args.category_command == "add":
                handle_category_add(category_repository, args.name)
            elif args.category_command == "list":
                handle_category_list(category_repository)
            elif args.category_command == "remove":
                handle_category_remove(
                    category_repository,
                    repository,
                    args.name
                )
            else:
                category_parser.print_help()

        elif args.command == "budget":
            if args.budget_command == "set":
                handle_budget_set(
                    budget_repository, args.month, args.amount
                )
            elif args.budget_command == "show":
                handle_budget_show(budget_repository, args.month)
            else:
                budget_parser.print_help()

        elif args.command == "export":
            handle_export(
                repository,
                args.out,
                month=args.month,
                from_date=args.from_date,
                to_date=args.to_date
            )

        elif args.command == "import":
            handle_import(
                repository,
                category_repository,
                args.from_path,
                strict=args.strict
            )

        elif args.command == "backup":
            print(f"[백업 완료] {create_backup(data_dir=args.data_dir)}")

        elif args.command == "recurring":
            if args.recurring_command == "add":
                handle_recurring_add(
                    recurring_repository, category_repository
                )
            elif args.recurring_command == "list":
                handle_recurring_list(recurring_repository)
            elif args.recurring_command == "generate":
                handle_recurring_generate(
                    recurring_repository,
                    repository,
                    category_repository,
                    args.month
                )
            else:
                recurring_parser.print_help()

        else:
            parser.print_help()

        return ExitCode.SUCCESS

    except CSVFormatError as error:
        print(f"[CSV 형식 오류] {error}", file=sys.stderr)
        print(
            "[안내] CSV 헤더, 인코딩, 양수 금액 및 데이터 형식을 확인하세요.",
            file=sys.stderr
        )
        return ExitCode.CSV_ERROR

    except CSVStorageError as error:
        print(f"[CSV 저장소 오류] {error}", file=sys.stderr)
        print(
            "[안내] 파일 경로, 접근 권한 및 저장 공간을 확인하세요.",
            file=sys.stderr
        )
        return ExitCode.FILE_ERROR

    except ValueError as error:
        print(f"[입력 오류] {error}", file=sys.stderr)
        print(f"[힌트] {error_hint(error)}", file=sys.stderr)
        return ExitCode.INVALID_INPUT

    except OSError as error:
        print(f"[파일 오류] {error}", file=sys.stderr)
        print(
            "[힌트] 데이터 폴더의 경로와 접근 권한을 확인하세요.",
            file=sys.stderr
        )
        return ExitCode.FILE_ERROR

    except EOFError:
        print(
            "[입력 중단] 입력이 종료되었습니다. 명령을 다시 실행하세요.",
            file=sys.stderr
        )
        return ExitCode.GENERAL_ERROR

    except KeyboardInterrupt:
        print("\n[실행 취소] 사용자가 작업을 중단했습니다.", file=sys.stderr)
        return ExitCode.GENERAL_ERROR

    except Exception as error:
        print(f"[실행 오류] {error}", file=sys.stderr)
        print(
            "[힌트] 입력값과 데이터 파일을 확인한 뒤 다시 실행하세요.",
            file=sys.stderr
        )
        return ExitCode.GENERAL_ERROR


if __name__ == "__main__":
    sys.exit(main())