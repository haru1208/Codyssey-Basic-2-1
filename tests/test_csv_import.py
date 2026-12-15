import tempfile
import unittest

from pathlib import Path
from unittest.mock import Mock, patch

from budget_app.models import Transaction
from budget_app.repository import TransactionRepository
from budget_app.csv_service import import_transactions
from budget_app.errors import (
    CSVFormatError,
    CSVStorageError
)


class CSVImportTest(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.data_dir = Path(self.temp_dir.name)
        self.repository = TransactionRepository(self.data_dir)

        self.category_repository = Mock()
        self.category_repository.load.return_value = ["식비"]

        self.repository.add(
            Transaction(
                id="TX-001",
                type="expense",
                date="2026-12-01",
                amount=10000,
                category="식비",
                memo="기존 거래",
                tags=[]
            )
        )

        self.original_bytes = (
            self.repository.file_path.read_bytes()
        )

        self.csv_path = self.data_dir / "test_import.csv"

        self.header = "date,type,category,amount,memo,tags\n"

        self.valid_row = (
            "2026-12-02,expense,식비,5000,정상 거래,\n"
        )

        self.invalid_row = (
            "2026-12-03,expense,식비,-1000,오류 거래,\n"
        )

    def write_csv(self, content: str) -> None:
        self.csv_path.write_text(
            content,
            encoding="utf-8-sig"
        )

    def assert_original_preserved(self) -> None:
        self.assertEqual(
            self.repository.file_path.read_bytes(),
            self.original_bytes
        )

        self.assertFalse(
            (self.data_dir / "transactions.tmp").exists()
        )

    # 정상 CSV 가져오기
    def test_valid_import(self):
        self.write_csv(self.header + self.valid_row)

        imported, skipped, errors = import_transactions(
            self.repository,
            self.category_repository,
            self.csv_path,
            strict=True
        )

        self.assertEqual(imported, 1)
        self.assertEqual(skipped, 0)
        self.assertEqual(errors, [])

        transactions = list(self.repository.read_all())

        self.assertEqual(len(transactions), 2)
        self.assertEqual(
            sum(t.amount for t in transactions),
            15000
        )

    # 기본 모드: 오류 행을 건너뛰고 정상 행 저장
    def test_partial_import(self):
        self.write_csv(
            self.header + self.valid_row + self.invalid_row
        )

        imported, skipped, errors = import_transactions(
            self.repository,
            self.category_repository,
            self.csv_path
        )

        self.assertEqual(imported, 1)
        self.assertEqual(skipped, 1)
        self.assertEqual(len(errors), 1)
        self.assertIn("3행", errors[0])

        self.assertEqual(
            len(list(self.repository.read_all())),
            2
        )

    # 엄격 모드: 오류 행 발생 시 전체 저장 취소
    def test_strict_import_rollback(self):
        self.write_csv(
            self.header + self.valid_row + self.invalid_row
        )

        with self.assertRaises(CSVFormatError):
            import_transactions(
                self.repository,
                self.category_repository,
                self.csv_path,
                strict=True
            )

        self.assert_original_preserved()

    # 필수 헤더 누락 시 원본 보존
    def test_invalid_header_preserves_original(self):
        self.write_csv(
            "date,type,category\n"
            "2026-12-02,expense,식비\n"
        )

        with self.assertRaises(CSVFormatError):
            import_transactions(
                self.repository,
                self.category_repository,
                self.csv_path
            )

        self.assert_original_preserved()

    # 깨진 CSV 문법 발견 시 전체 저장 취소
    def test_malformed_csv_preserves_original(self):
        self.write_csv(
            self.header
            + self.valid_row
            + '2026-12-03,expense,식비,3000,"닫히지 않은 메모'
        )

        with self.assertRaises(CSVFormatError):
            import_transactions(
                self.repository,
                self.category_repository,
                self.csv_path
            )

        self.assert_original_preserved()

    # 실제 파일 교체 실패를 가정한 롤백 검증
    def test_storage_failure_rollback(self):
        self.write_csv(self.header + self.valid_row)

        with patch(
            "budget_app.repository.os.replace",
            side_effect=OSError("저장 실패 테스트")
        ):
            with self.assertRaises(CSVStorageError):
                import_transactions(
                    self.repository,
                    self.category_repository,
                    self.csv_path
                )

        self.assert_original_preserved()

    # 존재하지 않는 CSV 파일
    def test_missing_csv_file(self):
        with self.assertRaises(CSVStorageError):
            import_transactions(
                self.repository,
                self.category_repository,
                self.csv_path
            )

        self.assert_original_preserved()


if __name__ == "__main__":
    unittest.main()