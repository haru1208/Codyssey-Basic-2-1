import zipfile
from datetime import datetime
from pathlib import Path


def create_backup(
    data_dir: str | Path = "data",
    backup_dir: str | Path = "backups"
) -> Path:
    data_path = Path(data_dir)
    backup_path = Path(backup_dir)

    required_files = [
        "transactions.jsonl",
        "categories.jsonl",
        "budgets.jsonl"
    ]

    for name in required_files:
        if not (data_path / name).is_file():
            raise FileNotFoundError(
                f"백업할 데이터 파일이 없습니다: {name}"
            )

    backup_path.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    output = backup_path / f"budget_backup_{timestamp}.zip"
    temp = output.with_name(output.name + ".tmp")

    try:
        with zipfile.ZipFile(
            temp,
            "w",
            compression=zipfile.ZIP_DEFLATED
        ) as archive:
            for name in required_files:
                archive.write(
                    data_path / name,
                    arcname=f"data/{name}"
                )

            recurring_file = data_path / "recurring.jsonl"

            if recurring_file.is_file():
                archive.write(
                    recurring_file,
                    arcname="data/recurring.jsonl"
                )
            else:
                archive.writestr("data/recurring.jsonl", b"")

        with zipfile.ZipFile(temp, "r") as archive:
            if archive.testzip() is not None:
                raise OSError("백업 ZIP 무결성 검사에 실패했습니다.")

        temp.replace(output)

    except Exception:
        temp.unlink(missing_ok=True)
        raise

    return output
