import calendar
import csv
from pathlib import Path
from uuid import uuid4

from budget_app.csv_repository import (
    read_rows,
    write_transactions,
)
from budget_app.models import Transaction
from budget_app.repository import TransactionRepository
from budget_app.category_repository import CategoryRepository
from budget_app.service import (
    search_transactions,
    validate_date,
    validate_month,
    validate_amount,
    validate_type,
)
from budget_app.decorators import (
    measure_time,
    log_operation,
)
from budget_app.errors import (
    CSVFormatError,
    CSVStorageError,
)


def month_to_date_range(month: str) -> tuple[str, str]:
    validate_month(month)

    year, month_number = map(int, month.split("-"))
    last_day = calendar.monthrange(year, month_number)[1]

    return f"{month}-01", f"{month}-{last_day:02d}"


# CSV 내보내기
@measure_time
@log_operation
def export_transactions(
    repository: TransactionRepository,
    out_path: str | Path,
    month: str | None = None,
    from_date: str | None = None,
    to_date: str | None = None
) -> int:

    has_from = from_date is not None
    has_to = to_date is not None

    if month is None and not has_from and not has_to:
        raise ValueError(
            "내보낼 기간을 지정하세요. (-month 또는 -from/-to)"
        )

    if month is not None and (has_from or has_to):
        raise ValueError(
            "-month와 -from/-to는 함께 사용할 수 없습니다."
        )

    if has_from != has_to:
        raise ValueError(
            "-from과 -to를 함께 입력해야 합니다."
        )

    if month is not None:
        from_date, to_date = month_to_date_range(month)

    if from_date is not None:
        validate_date(from_date)

    if to_date is not None:
        validate_date(to_date)

    if from_date and to_date and from_date > to_date:
        raise ValueError(
            "시작 날짜는 종료 날짜보다 늦을 수 없습니다."
        )

    output_path = Path(out_path)

    if output_path.is_dir():
        raise CSVStorageError(
            f"저장 경로가 폴더입니다. 파일명을 지정하세요: {out_path}"
        )

    transactions = search_transactions(
        repository,
        from_date=from_date,
        to_date=to_date
    )

    try:
        return write_transactions(output_path, transactions)

    except IsADirectoryError as error:
        raise CSVStorageError(
            f"저장 경로가 폴더입니다: {out_path}"
        ) from error

    except PermissionError as error:
        raise CSVStorageError(
            f"CSV 파일을 저장할 권한이 없습니다: {out_path}"
        ) from error

    except FileNotFoundError as error:
        raise CSVStorageError(
            f"내보낼 폴더를 찾을 수 없습니다: {output_path.parent}"
        ) from error

    except OSError as error:
        raise CSVStorageError(
            f"CSV 파일을 저장하지 못했습니다: {error}"
        ) from error


# 1단계: CSV 데이터 읽기 및 검증
def validate_import_rows(
    csv_path: str | Path,
    categories: set[str]
) -> tuple[list[Transaction], int, list[str]]:

    imported_transactions: list[Transaction] = []
    skipped_count = 0
    errors: list[str] = []

    try:
        for line_number, row in read_rows(csv_path):

            try:
                date = (row.get("date") or "").strip()

                if not date:
                    raise ValueError("날짜가 비어 있습니다.")

                validate_date(date)

                transaction_type = (
                    row.get("type") or ""
                ).strip()

                validate_type(transaction_type)

                category = (
                    row.get("category") or ""
                ).strip()

                if not category:
                    raise ValueError("카테고리가 비어 있습니다.")

                if category not in categories:
                    raise ValueError(
                        f"등록되지 않은 카테고리입니다: {category}"
                    )

                amount_text = (
                    row.get("amount") or ""
                ).strip()

                try:
                    amount = int(amount_text)

                except ValueError:
                    raise ValueError(
                        "금액은 양의 정수로 입력해야 합니다."
                    )

                validate_amount(amount)

                memo = (
                    row.get("memo") or ""
                ).strip()

                tags_input = (
                    row.get("tags") or ""
                )

                tags = [
                    tag.strip()
                    for tag in tags_input.split(",")
                    if tag.strip()
                ]

                transaction = Transaction(
                    id=str(uuid4()),
                    type=transaction_type,
                    date=date,
                    amount=amount,
                    category=category,
                    memo=memo,
                    tags=tags
                )

                imported_transactions.append(transaction)

            except ValueError as error:
                skipped_count += 1
                errors.append(
                    f"{line_number}행: {error}"
                )

    except FileNotFoundError as error:
        raise CSVStorageError(
            f"CSV 파일을 찾을 수 없습니다: {csv_path}"
        ) from error

    except PermissionError as error:
        raise CSVStorageError(
            f"CSV 파일을 읽을 권한이 없습니다: {csv_path}"
        ) from error

    except IsADirectoryError as error:
        raise CSVStorageError(
            f"CSV 파일 경로가 폴더입니다: {csv_path}"
        ) from error

    except UnicodeDecodeError as error:
        raise CSVFormatError(
            "CSV 파일의 인코딩이 올바르지 않습니다. "
            "UTF-8로 저장하세요."
        ) from error

    except csv.Error as error:
        raise CSVFormatError(
            f"CSV 파일 형식을 읽을 수 없습니다: {error}"
        ) from error

    except ValueError as error:
        raise CSVFormatError(
            f"CSV 파일 형식 오류: {error}"
        ) from error

    except OSError as error:
        raise CSVStorageError(
            f"CSV 파일을 읽지 못했습니다: {error}"
        ) from error

    return imported_transactions, skipped_count, errors


# 2단계: 검증된 거래 일괄 저장
def commit_import(
    repository: TransactionRepository,
    transactions: list[Transaction]
) -> None:

    if not transactions:
        return

    try:
        # 임시 파일 작성 후 os.replace()로 원자적 저장
        # 교체 전 저장 실패 시 기존 거래 파일 보존
        repository.add_many(transactions)

    except OSError as error:
        raise CSVStorageError(
            "CSV 가져오기 저장에 실패했습니다. "
            "기존 거래 파일은 유지되며 가져온 거래는 반영되지 않았습니다. "
            "저장 공간과 접근 권한을 확인한 후 다시 시도하세요."
        ) from error


# CSV 가져오기
@measure_time
@log_operation
def import_transactions(
    repository: TransactionRepository,
    category_repository: CategoryRepository,
    csv_path: str | Path,
    *,
    strict: bool = False
) -> tuple[int, int, list[str]]:

    categories = set(category_repository.load())

    if not categories:
        raise ValueError(
            "등록된 카테고리가 없습니다. 먼저 카테고리를 등록하세요."
        )

    # 검증 단계에서는 기존 거래 파일을 수정하지 않는다.
    transactions, skipped_count, errors = validate_import_rows(
        csv_path,
        categories
    )

    # 엄격 모드: 잘못된 행이 하나라도 있으면 전체 저장 취소
    if strict and errors:
        details = "\n".join(errors)

        raise CSVFormatError(
            "CSV 검증 실패로 전체 가져오기를 취소했습니다. "
            "기존 거래 데이터는 변경되지 않았습니다.\n"
            f"{details}"
        )

    # 검증 완료 후에만 정상 거래를 일괄 저장한다.
    commit_import(repository, transactions)

    return (
        len(transactions),
        skipped_count,
        errors
    )