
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
from budget_app.decorators import measure_time


def month_to_date_range(month: str) -> tuple[str, str]:
    validate_month(month)

    year, month_number = map(int, month.split("-"))
    last_day = calendar.monthrange(year, month_number)[1]

    return f"{month}-01", f"{month}-{last_day:02d}"


# CSV 내보내기
@measure_time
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
        raise ValueError(
            f"저장 경로가 폴더입니다. 파일명을 지정하세요: {out_path}"
        )

    transactions = search_transactions(
        repository,
        from_date=from_date,
        to_date=to_date
    )

    try:
        return write_transactions(output_path, transactions)

    except IsADirectoryError:
        raise ValueError(
            f"저장 경로가 폴더입니다. 파일명을 지정하세요: {out_path}"
        ) from None

    except PermissionError:
        raise ValueError(
            f"CSV 파일을 저장할 권한이 없습니다: {out_path}"
        ) from None

    except FileNotFoundError:
        folder = output_path.parent

        raise ValueError(
            f"내보낼 폴더를 찾을 수 없습니다: {folder}"
        ) from None

    except OSError as error:
        raise ValueError(
            f"CSV 파일을 저장하지 못했습니다: {error}"
        ) from None


# CSV 가져오기
@measure_time
def import_transactions(
    repository: TransactionRepository,
    category_repository: CategoryRepository,
    csv_path: str | Path
) -> tuple[int, int, list[str]]:

    categories = set(category_repository.load())

    if not categories:
        raise ValueError(
            "등록된 카테고리가 없습니다. 먼저 카테고리를 등록하세요."
        )

    imported_transactions = []
    skipped_count = 0
    errors = []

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

    except FileNotFoundError:
        raise ValueError(
            f"CSV 파일을 찾을 수 없습니다: {csv_path}"
        ) from None

    except PermissionError:
        raise ValueError(
            f"CSV 파일을 읽을 권한이 없습니다: {csv_path}"
        ) from None

    except IsADirectoryError:
        raise ValueError(
            f"CSV 파일 경로가 폴더입니다: {csv_path}"
        ) from None

    except UnicodeDecodeError:
        raise ValueError(
            "CSV 파일의 인코딩이 올바르지 않습니다. UTF-8로 저장하세요."
        ) from None

    except csv.Error as error:
        raise ValueError(
            f"CSV 파일 형식을 읽을 수 없습니다: {error}"
        ) from None

    except OSError as error:
        raise ValueError(
            f"CSV 파일을 읽지 못했습니다: {error}"
        ) from None

    if imported_transactions:
        try:
            repository.add_many(imported_transactions)

        except OSError:
            raise ValueError(
                "가져온 거래를 저장하지 못했습니다. 저장 공간과 권한을 확인하세요."
            ) from None

    return (
        len(imported_transactions),
        skipped_count,
        errors
    )
