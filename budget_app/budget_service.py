
from datetime import datetime


def validate_month(month):
    try:
        parsed_month = datetime.strptime(month, "%Y-%m")

        if parsed_month.strftime("%Y-%m") != month:
            raise ValueError

    except ValueError:
        raise ValueError("월은 YYYY-MM 형식으로 입력하세요.")


def set_monthly_budget(budget_repository, month, amount):
    validate_month(month)

    if not isinstance(amount, int) or amount <= 0:
        raise ValueError("예산은 1 이상의 정수로 입력하세요.")

    budgets = budget_repository.load()

    budgets[month] = amount

    budget_repository.save(budgets)

    return amount


def get_monthly_budget(budget_repository, month):
    validate_month(month)

    budgets = budget_repository.load()

    return budgets.get(month)


# 예산 사용률 계산
def calculate_budget_usage(budget, expense):
    if type(budget) is not int or budget <= 0:
        raise ValueError("예산은 1 이상의 정수여야 합니다.")

    if type(expense) is not int or expense < 0:
        raise ValueError("지출은 0 이상의 정수여야 합니다.")

    return expense / budget * 100
