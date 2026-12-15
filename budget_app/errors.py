from enum import IntEnum


class ExitCode(IntEnum):
    SUCCESS = 0
    GENERAL_ERROR = 1
    INVALID_INPUT = 2
    FILE_ERROR = 3
    CSV_ERROR = 4


class CSVFormatError(ValueError):
    """CSV 파일 형식 또는 데이터 검증 오류."""


class CSVStorageError(OSError):
    """CSV 파일 읽기, 쓰기 또는 거래 저장 오류."""