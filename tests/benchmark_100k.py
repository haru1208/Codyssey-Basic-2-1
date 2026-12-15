
import gc
import sys
import tempfile
import time
import tracemalloc

from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from budget_app.models import Transaction
from budget_app.repository import TransactionRepository


COUNT = 100_000


def main():
    with tempfile.TemporaryDirectory() as temp_dir:
        repository = TransactionRepository(temp_dir)

        print(f"성능 테스트 시작: {COUNT:,}건")

        records = [
            Transaction(
                id=f"PERF-{i:06d}",
                type="expense",
                date=str(date(2000, 1, 1) + timedelta(days=i)),
                amount=10000 + i,
                category="테스트",
                memo=f"성능 테스트 거래 {i}",
                tags=["performance"]
            )
            for i in range(COUNT)
        ]

        # 1. 저장 시간 및 추가 메모리 측정
        gc.collect()
        tracemalloc.start()

        start = time.perf_counter()
        repository.add_many(records)
        write_time = time.perf_counter() - start

        _, write_peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        file_size = repository.file_path.stat().st_size

        # 2. 스트리밍 조회 시간 및 메모리 측정
        gc.collect()
        tracemalloc.start()

        start = time.perf_counter()

        read_count = 0
        previous_date = "9999-12-31"
        ordered = True

        for transaction in repository.read_all():
            read_count += 1

            if transaction.date > previous_date:
                ordered = False

            previous_date = transaction.date

        read_time = time.perf_counter() - start

        _, read_peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        # 3. 결과 출력
        print("\n========== 성능 측정 결과 ==========")
        print(f"저장 건수: {COUNT:,}건")
        print(f"실제 조회 건수: {read_count:,}건")
        print(f"저장 시간: {write_time:.3f}초")
        print(f"조회 시간: {read_time:.3f}초")
        print(f"저장 중 추가 메모리 최고치: {write_peak / 1024 / 1024:.2f} MB")
        print(f"조회 중 메모리 최고치: {read_peak / 1024 / 1024:.2f} MB")
        print(f"파일 크기: {file_size / 1024 / 1024:.2f} MB")
        print(f"정렬 정상: {ordered}")
        print(f"건수 일치: {read_count == COUNT}")

        print("====================================")


if __name__ == "__main__":
    main()
