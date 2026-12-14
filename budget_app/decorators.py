
from functools import wraps
from time import perf_counter
from typing import Callable, ParamSpec, TypeVar


P = ParamSpec("P")
R = TypeVar("R")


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
