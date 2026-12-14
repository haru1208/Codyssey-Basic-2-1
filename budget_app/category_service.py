
from budget_app.category_repository import CategoryRepository
from budget_app.repository import TransactionRepository


def list_categories(
    category_repository: CategoryRepository
) -> list[str]:

    return category_repository.load()


def add_category(
    category_repository: CategoryRepository,
    category: str
) -> str:

    category = category.strip()

    if not category:
        raise ValueError("카테고리 이름을 입력하세요.")

    categories = category_repository.load()

    if category in categories:
        raise ValueError("이미 등록된 카테고리입니다.")

    categories.append(category)

    category_repository.save(categories)

    return category


def remove_category(
    category_repository: CategoryRepository,
    transaction_repository: TransactionRepository,
    category: str
) -> str:

    categories = category_repository.load()

    if category not in categories:
        raise ValueError("등록되지 않은 카테고리입니다.")

    for transaction in transaction_repository.read_all():
        if transaction.category == category:
            raise ValueError(
                "기존 거래에서 사용 중인 카테고리는 삭제할 수 없습니다."
            )

    categories.remove(category)

    category_repository.save(categories)

    return category
