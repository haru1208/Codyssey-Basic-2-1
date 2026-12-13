from budget_app.repository import TransactionRepository

repository = TransactionRepository()

records = sorted(
    enumerate(repository.read_all()),
    key=lambda item: (item[1].date, item[0]),
    reverse=True
)

repository.rewrite(
    transaction for index, transaction in records
)

print("기존 거래 데이터 정렬 완료")