# 나만의 용돈 기입장 프로그램 만들기

**Codyssey Basic 2-1 | Python Programming Project**

## 1. 프로젝트 소개

Python을 활용하여 개발한 파일 기반 콘솔 가계부 프로그램입니다.

수입과 지출을 기록하고, 거래 내역을 검색·수정·삭제할 수 있습니다. 월별 수입과 지출을 분석하고 예산 사용률을 확인할 수 있으며, CSV 파일을 통한 데이터 가져오기와 내보내기도 지원합니다.

단순히 거래 내역을 기록하는 기능을 넘어, 데이터의 입력부터 검증, 처리, 저장, 조회까지 이어지는 작은 서비스를 구현하는 것을 목표로 했습니다.

## 2. 미션 목표 및 개발 방향

이번 미션에서는 Python의 기본 문법과 주요 기능을 활용하여 실제로 사용할 수 있는 용돈 기입장 프로그램을 만드는 것을 목표로 했습니다.

### 주요 개발 목표

- Python을 활용한 콘솔 기반 프로그램 구현
- 파일 입출력을 통한 데이터 영구 저장
- 기능별 모듈 분리를 통한 코드 구조화
- 거래 데이터의 추가, 조회, 검색, 수정 및 삭제
- 월별 수입·지출 분석과 예산 관리
- CSV 파일을 활용한 외부 데이터 교환
- 예외 처리와 입력값 검증을 통한 안정성 확보

### 개발 방향

프로그램을 하나의 파일에 작성하는 대신, 데이터 모델(Model), 데이터 저장소(Repository), 서비스(Service), 사용자 인터페이스(CLI)로 역할을 나누어 구현했습니다.

이를 통해 각 파일이 담당하는 역할을 명확하게 구분하고, 기능을 독립적으로 관리할 수 있도록 구성했습니다.

## 3. 개발 환경

| 항목 | 내용 |
|---|---|
| Programming Language | Python 3.13 |
| Interface | CLI (Command Line Interface) |
| Data Storage | JSONL, JSON |
| Data Exchange | CSV |
| Development Tool | Visual Studio Code |
| Version Control | Git, GitHub |
| External Libraries | 사용하지 않음 |

Python 표준 라이브러리를 활용하여 별도의 외부 패키지 설치 없이 실행할 수 있도록 구현했습니다.

## 4. 기능 요구사항 및 구현 위치

각 기능이 실제 프로젝트의 어느 파일에서 처리되는지 정리했습니다.

| 기능 요구사항 | 구현 파일 | 주요 함수 및 역할 |
|---|---|---|
| 거래 추가 | `cli.py` | `handle_add()` 사용자 입력 |
| 거래 데이터 생성 | `service.py` | `add_transaction()` 거래 생성 및 검증 |
| 거래 데이터 저장 | `repository.py` | `add()` 파일 저장 |
| 거래 목록 조회 | `service.py` | `list_transactions()` 최신순 조회 |
| 거래 검색 | `service.py` | `search_transactions()` 조건별 검색 |
| 거래 수정 | `service.py` | `update_transaction()` 거래 변경 |
| 거래 삭제 | `service.py` | `delete_transaction()` 거래 제거 |
| 월별 거래 요약 | `service.py` | `monthly_summary()` 수입·지출 분석 |
| 카테고리 관리 | `category_service.py` | 추가·조회·삭제 |
| 예산 관리 | `budget_service.py` | 예산 등록·조회·사용률 계산 |
| CSV 내보내기 | `csv_service.py` | `export_transactions()` |
| CSV 가져오기 | `csv_service.py` | `import_transactions()` |

### 주요 기능 설명

**① 거래 관리**

- 수입 및 지출 거래 추가
- UUID 기반 거래 ID 자동 생성
- 최신 날짜순 거래 목록 조회
- 거래 내용 수정 및 삭제
- 날짜, 카테고리, 거래 유형, 메모, 태그를 이용한 검색

**② 월별 거래 분석**

- 월별 총수입 및 총지출 계산
- 월별 잔액 확인
- 지출 카테고리 TOP 3 제공

**③ 카테고리 관리**

- 카테고리 추가 및 조회
- 중복 카테고리 등록 방지
- 기존 거래에서 사용 중인 카테고리 삭제 방지

**④ 예산 관리**

- 월별 예산 등록 및 변경
- 월별 예산 조회
- 예산 사용률 계산
- 예산 초과 금액 및 경고 표시

**⑤ CSV 데이터 관리**

- 월별 또는 지정 기간 거래 내역 내보내기
- CSV 파일을 통한 거래 일괄 가져오기
- 필수 헤더 및 거래 데이터 유효성 검사
- 잘못된 데이터 행 건너뛰기 및 오류 안내

## 5. 프로젝트 구조

```text
Codyssey-Basic-2-1/
│
├── budget_app/
│   ├── __init__.py
│   ├── __main__.py
│   ├── models.py
│   ├── repository.py
│   ├── service.py
│   ├── cli.py
│   ├── decorators.py
│   ├── category_repository.py
│   ├── category_service.py
│   ├── budget_repository.py
│   ├── budget_service.py
│   ├── csv_repository.py
│   └── csv_service.py
│
├── data/
│   ├── transactions.jsonl
│   ├── categories.json
│   └── budgets.json
│
├── sample_transactions.csv
├── README.md
└── .gitignore
```

### 파일별 역할

| 파일 | 역할 |
|---|---|
| `__main__.py` | 프로그램 시작 및 명령어 해석 |
| `models.py` | 거래 데이터 모델 정의 |
| `cli.py` | 사용자 입력 및 화면 출력 |
| `service.py` | 거래 관련 검증 및 핵심 기능 처리 |
| `repository.py` | 거래 데이터 파일 저장 및 조회 |
| `category_service.py` | 카테고리 관련 기능 처리 |
| `category_repository.py` | 카테고리 데이터 저장 및 조회 |
| `budget_service.py` | 예산 계산 및 관리 |
| `budget_repository.py` | 예산 데이터 저장 및 조회 |
| `csv_service.py` | CSV 가져오기 및 내보내기 처리 |
| `csv_repository.py` | CSV 파일 읽기 및 쓰기 |
| `decorators.py` | 함수 실행 시간 측정 |

## 6. 프로그램 데이터 처리 흐름

사용자가 입력한 거래 데이터가 어떤 과정을 거쳐 저장되는지 나타낸 구조입니다.

```mermaid
flowchart TD
    A[사용자 입력] --> B[__main__.py]
    B --> C[cli.py]
    C --> D[service.py]
    D --> E[repository.py]
    E --> F[(transactions.jsonl)]

    D --> G[데이터 검증]
    G --> E

    C --> H[budget_service.py]
    H --> I[(budgets.json)]

    C --> J[category_service.py]
    J --> K[(categories.json)]

    C --> L[csv_service.py]
    L --> M[csv_repository.py]
    M --> N[CSV 파일]
```

### 데이터 처리 단계

1. 사용자가 터미널에서 명령어와 거래 정보를 입력합니다.
2. `__main__.py`에서 명령어와 옵션을 해석합니다.
3. `cli.py`에서 입력을 받아 해당 기능을 호출합니다.
4. `service.py`에서 데이터 검증 및 핵심 로직을 처리합니다.
5. `repository.py`에서 거래 데이터를 파일에 저장하거나 불러옵니다.
6. 처리 결과를 CLI를 통해 사용자에게 출력합니다.

## 7. Python 주요 학습 기술 및 적용 내용

이번 프로젝트에서는 Python의 주요 기능을 실제 프로그램에 적용했습니다.

| 학습 기술 | 발음 및 의미 | 실제 적용 내용 |
|---|---|---|
| Dataclass | 데이터클래스 | `Transaction` 거래 모델 정의 |
| Class / Object | 클래스 / 객체 | 거래 및 저장소 역할 분리 |
| Type Hint | 타입 힌트 | 함수 입력값과 반환 자료형 명시 |
| TypedDict | 타입드 딕트 | 구조화된 딕셔너리 자료형 정의 |
| Generator | 제너레이터 | 거래 데이터 순차 처리 |
| Decorator | 데코레이터 | CSV 가져오기·내보내기 실행 시간 측정 |
| Exception Handling | 익셉션 핸들링 | 입력값 및 파일 오류 처리 |
| UUID | 유유아이디 | 거래별 고유 ID 자동 생성 |
| Heapq | 힙큐 | 최신 거래 및 지출 TOP 3 조회 |
| JSONL | 제이슨 엘 | 거래 데이터 저장 |
| CSV | 씨에스브이 | 외부 데이터 가져오기 및 내보내기 |

### 주요 기술 적용 예시

**① Dataclass**

`models.py`에서 거래 정보를 하나의 객체로 관리합니다.

```python
@dataclass
class Transaction:
    id: str
    type: str
    date: str
    amount: int
    category: str
    memo: str = ""
    tags: list[str] = field(default_factory=list)
```

**② Generator**

거래 데이터를 한꺼번에 반환하는 대신 하나씩 순차적으로 전달하여 처리할 수 있도록 구현했습니다.

**③ Decorator**

`decorators.py`의 `measure_time` 데코레이터를 CSV Import 및 Export 함수에 적용하여 실행 시간을 측정합니다.

**④ Type Hint**

함수의 매개변수와 반환값에 자료형을 명시하여 코드의 가독성과 유지보수성을 높였습니다.

## 8. 데이터 저장 방식

프로그램 내부 데이터는 JSONL과 JSON 파일로 관리합니다.

| 파일 | 저장 내용 | 용도 |
|---|---|---|
| `transactions.jsonl` | 거래 내역 | 수입 및 지출 기록 |
| `categories.json` | 카테고리 목록 | 거래 카테고리 관리 |
| `budgets.json` | 월별 예산 | 예산 설정 및 조회 |

### 원자적 저장 방식

거래, 카테고리 및 예산 데이터를 저장할 때 임시 파일에 먼저 기록한 다음 `os.replace()`를 이용하여 기존 파일을 교체하는 방식을 적용했습니다.

이를 통해 저장 도중 문제가 발생했을 때 기존 데이터가 바로 덮어써지는 위험을 줄이도록 구현했습니다.

## 9. 실행 방법

별도의 외부 라이브러리 설치 없이 Python 환경에서 실행할 수 있습니다.

프로젝트 폴더에서 터미널을 열고 다음 명령어를 입력합니다.

```bash
python -m budget_app -help
```

## 10. 주요 명령어 및 사용 예시

### 거래 관리

```bash
# 거래 추가
python -m budget_app add

# 최근 거래 10건 조회
python -m budget_app list -limit 10

# 메모 검색
python -m budget_app search -q 점심

# 거래 수정
python -m budget_app update -id 거래ID

# 거래 삭제
python -m budget_app delete -id 거래ID
```

검색은 다음 조건을 조합하여 사용할 수 있습니다.

- `-from`: 시작 날짜
- `-to`: 종료 날짜
- `-category`: 카테고리
- `-type`: 거래 유형
- `-q`: 메모 검색어
- `-tag`: 태그 검색어

### 월별 거래 요약

```bash
python -m budget_app summary -month 2026-12
```

### 카테고리 관리

```bash
# 목록 조회
python -m budget_app category list

# 카테고리 추가
python -m budget_app category add -name 운동

# 카테고리 삭제
python -m budget_app category remove -name 운동
```

### 예산 관리

```bash
# 월 예산 설정
python -m budget_app budget set -month 2026-12 -amount 200000

# 월 예산 조회
python -m budget_app budget show -month 2026-12
```

### CSV 데이터 관리

```bash
# 월별 거래 내역 내보내기
python -m budget_app export -out december.csv -month 2026-12

# 기간별 거래 내역 내보내기
python -m budget_app export -out period.csv -from 2026-12-01 -to 2026-12-31

# CSV 거래 데이터 가져오기
python -m budget_app import -from sample_transactions.csv
```

## 11. CSV 파일 형식

CSV 파일은 다음과 같은 구조를 사용합니다.

```csv
date,type,category,amount,memo,tags
2026-12-01,income,용돈,50000,주간용돈,"테스트,수입"
2026-12-02,expense,식비,8500,아침식사,"테스트,식사"
```

| 필드 | 설명 |
|---|---|
| date | 거래 날짜 (YYYY-MM-DD) |
| type | 거래 유형 (income / expense) |
| category | 거래 카테고리 |
| amount | 거래 금액 |
| memo | 거래 메모 |
| tags | 쉼표로 구분한 태그 |

`date`, `type`, `category`, `amount`는 필수 항목이며 `memo`, `tags`는 생략할 수 있습니다.

CSV 가져오기 시 등록되지 않은 카테고리나 잘못된 거래 데이터가 포함된 행은 건너뛰고 오류 내용을 안내합니다.

## 12. 테스트 및 검증

프로그램의 주요 기능을 실제 터미널에서 실행하여 확인했습니다.

| 테스트 항목 | 확인 내용 |
|---|---|
| 문법 검사 | 전체 Python 파일 컴파일 |
| 거래 관리 | 추가, 조회, 검색, 수정, 삭제 |
| 월별 요약 | 수입, 지출, 잔액 및 TOP 3 |
| 예산 관리 | 예산 등록, 변경, 조회 및 초과 경고 |
| 카테고리 관리 | 추가, 조회 및 사용 중인 카테고리 삭제 방지 |
| CSV Export | 기간별 거래 내역 내보내기 |
| CSV Import | 정상 데이터 가져오기 및 오류 행 건너뛰기 |
| 데이터 저장 | 수정 및 삭제 결과의 실제 파일 반영 |

전체 문법 검사는 다음 명령어로 수행했습니다.

```bash
python -m compileall -f budget_app
```

## 13. 프로젝트를 마치며

이번 프로젝트를 통해 Python의 문법을 학습하는 것에서 나아가 여러 기능을 하나의 프로그램으로 연결하는 과정을 경험했습니다.

특히 거래 데이터를 입력하고 검증한 뒤 파일에 저장하는 과정, 기능별로 모듈을 분리하는 방법, 제너레이터와 데코레이터를 실제 기능에 적용하는 방법을 익힐 수 있었습니다.

또한 CSV 데이터 가져오기와 내보내기를 구현하면서 프로그램 내부 데이터와 외부 파일이 서로 연결되는 구조도 이해할 수 있었습니다.

이번 미션은 Python의 여러 개념을 실제로 동작하는 작은 서비스에 적용하고, 프로그램의 전체적인 데이터 흐름을 이해하는 경험이 되었습니다.