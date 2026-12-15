
import argparse
import sys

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
            "조회 개수는 1 이상의 정수로 입력하세요."
        )


def positive_amount(value: str) -> int:
    try:
        number = int(value)
        if number <= 0:
            raise ValueError
        return number
    except ValueError:
        raise argparse.ArgumentTypeError(
            "예산은 1 이상의 정수로 입력하세요."
        )


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="python -m budget_app",
        description="나만의 용돈 기입장",
        add_help=False
    )

    parser.add_argument("-help", action="help")
    subparsers = parser.add_subparsers(dest="command")

    subparsers.add_parser("add")

    list_parser = subparsers.add_parser("list")
    list_parser.add_argument("-limit", type=positive_int, default=10)

    delete_parser = subparsers.add_parser("delete")
    delete_parser.add_argument("-id", required=True)

    update_parser = subparsers.add_parser("update")
    update_parser.add_argument("-id", required=True)

    search_parser = subparsers.add_parser("search")
    search_parser.add_argument("-from", dest="from_date")
    search_parser.add_argument("-to", dest="to_date")
    search_parser.add_argument("-category")
    search_parser.add_argument("-type", dest="transaction_type")
    search_parser.add_argument("-q")
    search_parser.add_argument("-tag")

    summary_parser = subparsers.add_parser("summary")
    summary_parser.add_argument("-month", required=True)

    category_parser = subparsers.add_parser("category")
    category_subparsers = category_parser.add_subparsers(
        dest="category_command"
    )

    category_add_parser = category_subparsers.add_parser("add")
    category_add_parser.add_argument("-name", required=True)

    category_subparsers.add_parser("list")

    category_remove_parser = category_subparsers.add_parser("remove")
    category_remove_parser.add_argument("-name", required=True)

    budget_parser = subparsers.add_parser("budget")
    budget_subparsers = budget_parser.add_subparsers(
        dest="budget_command"
    )

    budget_set_parser = budget_subparsers.add_parser("set")
    budget_set_parser.add_argument("-month", required=True)
    budget_set_parser.add_argument(
        "-amount",
        type=positive_amount,
        required=True
    )

    budget_show_parser = budget_subparsers.add_parser("show")
    budget_show_parser.add_argument("-month", required=True)

    export_parser = subparsers.add_parser("export")
    export_parser.add_argument("-out", required=True)
    export_parser.add_argument("-month")
    export_parser.add_argument("-from", dest="from_date")
    export_parser.add_argument("-to", dest="to_date")

    import_parser = subparsers.add_parser("import")
    import_parser.add_argument(
        "-from",
        dest="from_path",
        required=True
    )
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

    recurring_generate_parser = recurring_subparsers.add_parser(
        "generate"
    )
    recurring_generate_parser.add_argument("-month", required=True)

    args = parser.parse_args()

    try:
        repository = TransactionRepository()
        category_repository = CategoryRepository()
        budget_repository = BudgetRepository()
        recurring_repository = RecurringRepository()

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
            handle_summary(repository, args.month, budget_repository)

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
            print(f"[백업 완료] {create_backup()}")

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

    except CSVFormatError as e:
        print(f"[CSV 형식 오류] {e}", file=sys.stderr)
        print(
            "[안내] CSV 헤더, 인코딩 및 데이터 형식을 확인하세요.",
            file=sys.stderr
        )
        return ExitCode.CSV_ERROR

    except CSVStorageError as e:
        print(f"[CSV 저장소 오류] {e}", file=sys.stderr)
        print(
            "[안내] 파일 경로, 접근 권한 및 저장 공간을 확인하세요.",
            file=sys.stderr
        )
        return ExitCode.FILE_ERROR

    except ValueError as e:
        print(f"[입력 오류] {e}", file=sys.stderr)
        print(
            "[안내] 입력값 또는 거래 ID를 확인하세요.",
            file=sys.stderr
        )
        return ExitCode.INVALID_INPUT

    except OSError as e:
        print(f"[파일 오류] {e}", file=sys.stderr)
        print(
            "[안내] 데이터 파일의 경로와 접근 권한을 확인하세요.",
            file=sys.stderr
        )
        return ExitCode.FILE_ERROR

    except Exception as e:
        print(f"[실행 오류] {e}", file=sys.stderr)
        return ExitCode.GENERAL_ERROR


if __name__ == "__main__":
    sys.exit(main())
