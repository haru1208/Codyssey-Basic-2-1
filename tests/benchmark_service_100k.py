
import sys
import tempfile
import time

from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from budget_app.models import Transaction
from budget_app.repository import TransactionRepository
from budget_app.category_repository import CategoryRepository
from budget_app.service import (
    list_transactions,
    search_transactions,
    monthly_summary,
    update_transaction,
    delete_transaction,
    find_transaction
)


COUNT = 100_000


def measure(label, operation):
    start = time.perf_counter()
    result = operation()
    elapsed = time.perf_counter() - start
    print(f"{label}: {elapsed:.4f}초")
    return result


def transaction_exists(repository, transaction_id):
    try:
        find_transaction(repository, transaction_id)
        return True
    except ValueError:
        return False


def main():
    with tempfile.TemporaryDirectory() as temp_dir:
        repository = TransactionRepository(temp_dir)
        category_repository = CategoryRepository(temp_dir)
        category_repository.save(["테스트"])

        print(f"서비스 성능 테스트: {COUNT:,}건")

        records = [
            Transaction(
                id=f"PERF-{i:06d}",
                type="expense",
                date=str(date(2000, 1, 1) + timedelta(days=i)),
                amount=10000 + i,
                category="테스트",
                memo=f"테스트 거래 {i}",
                tags=["performance"]
            )
            for i in range(COUNT)
        ]

        measure(
            "테스트 데이터 저장",
            lambda: repository.add_many(records)
        )

        print("\n========== 서비스 성능 측정 ==========")

        listed = measure(
            "목록 조회 (상위 10건)",
            lambda: list(list_transactions(repository, 10))
        )

        searched = measure(
            "조건 검색 (전체 10만 건)",
            lambda: sum(
                1 for _ in search_transactions(
                    repository,
                    category="테스트"
                )
            )
        )

        summary = measure(
            "월별 요약 (2000-01)",
            lambda: monthly_summary(repository, "2000-01")
        )

        target = find_transaction(repository, "PERF-050000")

        updated = measure(
            "거래 수정",
            lambda: update_transaction(
                repository,
                category_repository,
                target.id,
                target.date,
                "expense",
                "테스트",
                60000,
                "수정 테스트",
                ["performance"]
            )
        )

        updated_saved = find_transaction(repository, updated.id)

        deleted = measure(
            "거래 삭제",
            lambda: delete_transaction(
                repository,
                "PERF-050001"
            )
        )

        deleted_absent = not transaction_exists(
            repository,
            deleted.id
        )

        final_count = measure(
            "최종 거래 건수 확인",
            lambda: sum(1 for _ in repository.read_all())
        )

        print("\n========== 정확성 검증 ==========")
        print(f"목록 조회 건수: {len(listed)}")
        print(f"검색 결과 건수: {searched}")
        print(f"월별 요약 지출: {summary['expense']:,}원")
        print(f"수정 거래 ID: {updated.id}")
        print(
            "수정 내용 저장 확인:",
            updated_saved.memo == "수정 테스트"
            and updated_saved.amount == 60000
        )
        print(f"삭제 거래 ID: {deleted.id}")
        print(f"삭제 후 파일에서 제거 확인: {deleted_absent}")
        print(f"최종 거래 건수: {final_count:,}")
        print(f"최종 건수 일치: {final_count == COUNT - 1}")
        print("==================================")


if __name__ == "__main__":
    main()
