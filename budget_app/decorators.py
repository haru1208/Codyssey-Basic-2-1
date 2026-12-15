import logging

from functools import wraps
from time import perf_counter
from typing import Callable, ParamSpec, TypeVar


P = ParamSpec("P")
R = TypeVar("R")

logger = logging.getLogger(__name__)


# 공통 실행 시간 측정
def measure_time(func: Callable[P, R]) -> Callable[P, R]:

    @wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:

        start = perf_counter()

        try:
            return func(*args, **kwargs)

        finally:
            end = perf_counter()
            elapsed = end - start

            print(
                f"[실행 시간] {func.__name__}: {elapsed:.4f}초"
            )

    return wrapper


# 공통 실행 로그 및 예외 처리
def log_operation(func: Callable[P, R]) -> Callable[P, R]:

    @wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:

        logger.info("[실행 시작] %s", func.__name__)

        try:
            result = func(*args, **kwargs)

        except Exception as error:
            logger.error(
                "[실행 실패] %s (%s)",
                func.__name__,
                type(error).__name__
            )

            raise

        logger.info("[실행 성공] %s", func.__name__)

        return result

    return wrapper