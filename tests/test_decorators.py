import unittest

from contextlib import redirect_stdout
from io import StringIO

from budget_app.decorators import (
    measure_time,
    log_operation
)
from budget_app.errors import CSVFormatError


class DecoratorTest(unittest.TestCase):

    def test_execution_time(self):

        @measure_time
        def calculate():
            return 10 + 20

        output = StringIO()

        with redirect_stdout(output):
            result = calculate()

        self.assertEqual(result, 30)
        self.assertIn("[실행 시간]", output.getvalue())

    def test_success_log(self):

        @log_operation
        def calculate():
            return 30

        with self.assertLogs(
            "budget_app.decorators",
            level="INFO"
        ) as logs:
            result = calculate()

        self.assertEqual(result, 30)
        self.assertIn("[실행 시작]", logs.output[0])
        self.assertIn("[실행 성공]", logs.output[1])

    def test_error_log_and_exception(self):

        @log_operation
        def invalid_operation():
            raise CSVFormatError("검증 실패")

        with self.assertLogs(
            "budget_app.decorators",
            level="INFO"
        ) as logs:

            with self.assertRaises(CSVFormatError):
                invalid_operation()

        self.assertIn("[실행 시작]", logs.output[0])
        self.assertIn("[실행 실패]", logs.output[1])
        self.assertIn("CSVFormatError", logs.output[1])

    def test_function_metadata(self):

        @measure_time
        @log_operation
        def calculate():
            """계산 함수."""
            return 30

        self.assertEqual(calculate.__name__, "calculate")
        self.assertEqual(calculate.__doc__, "계산 함수.")


if __name__ == "__main__":
    unittest.main()