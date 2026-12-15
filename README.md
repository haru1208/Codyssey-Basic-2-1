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
- 대량 데이터 처리 및 성능 검증
- 백업과 원자적 저장을 통한 데이터 안정성 확보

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

| 기능 요구사항 | 구현 파일 | 주요 역할 |
|---|---|---|
| 거래 추가 | `cli.py` | 사용자 입력 |
| 거래 데이터 생성 | `service.py` | 거래 생성 및 검증 |
| 거래 데이터 저장 | `repository.py` | 거래 파일 저장 |
| 거래 목록 조회 | `service.py` | 최신순 조회 |
| 거래 검색 | `service.py` | 조건별 검색 |
| 거래 수정 및 삭제 | `service.py` | 거래 변경 및 제거 |
| 월별 거래 요약 | `service.py` | 수입·지출 분석 |
| 카테고리 관리 | `category_service.py` | 카테고리 관리 |
| 예산 관리 | `budget_service.py` | 예산 등록 및 사용률 계산 |
| CSV 가져오기·내보내기 | `csv_service.py` | 외부 데이터 교환 |
| 반복 거래 | `recurring_service.py` | 반복 규칙 및 거래 생성 |
| 자동 백업 | `backup_service.py` | 데이터 ZIP 백업 |
| 테이블 출력 | `table_formatter.py` | 정렬된 표 출력 |
| 실행 시간 측정 | `decorators.py` | 함수 실행 시간 측정 |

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
│   ├── backup_service.py
│   ├── recurring_cli.py
│   ├── recurring_repository.py
│   ├── recurring_service.py
│   ├── table_cli.py
│   ├── table_formatter.py
│   ├── category_repository.py
│   ├── category_service.py
│   ├── budget_repository.py
│   ├── budget_service.py
│   ├── csv_repository.py
│   └── csv_service.py
│
├── tests/
│   ├── test_atomicity.py
│   ├── test_backup.py
│   ├── test_recurring.py
│   ├── test_table.py
│   ├── benchmark_100k.py
│   └── benchmark_service_100k.py
│
├── data/
│   ├── transactions.jsonl
│   ├── categories.json
│   ├── budgets.json
│   └── recurring.json
│
├── backups/
├── images/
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
| `backup_service.py` | 데이터 백업 생성 |
| `recurring_service.py` | 반복 거래 생성 및 중복 방지 |
| `recurring_repository.py` | 반복 규칙 저장 및 조회 |
| `table_formatter.py` | 한글 폭을 고려한 표 정렬 |
| `tests/` | 자동 테스트 및 성능 측정 |

## 6. 프로그램 데이터 처리 흐름

사용자가 입력한 거래 데이터가 어떤 과정을 거쳐 저장되는지 나타낸 구조입니다.

```mermaid
flowchart TD
    A[사용자 입력] --> B[__main__.py]
    B --> C[cli.py]
    C --> D[service.py]
    D --> E[데이터 검증]
    E --> F[repository.py]
    F --> G[(transactions.jsonl)]

    C --> H[budget_service.py]
    H --> I[(budgets.json)]

    C --> J[category_service.py]
    J --> K[(categories.json)]

    C --> L[csv_service.py]
    L --> M[csv_repository.py]
    M --> N[CSV 파일]

    C --> O[recurring_service.py]
    O --> P[(recurring.json)]

    C --> Q[backup_service.py]
    Q --> R[ZIP 백업]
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
| Decorator | 데코레이터 | 함수 실행 시간 측정 |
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

`decorators.py`의 실행 시간 측정 데코레이터를 활용하여 함수 실행 시간을 확인할 수 있도록 구현했습니다.

**④ Type Hint**

함수의 매개변수와 반환값에 자료형을 명시하여 코드의 가독성과 유지보수성을 높였습니다.

## 8. 데이터 저장 방식 및 JSONL과 CSV 비교

프로그램 내부 데이터는 JSONL과 JSON 파일로 관리하고, 외부 데이터 교환에는 CSV를 사용합니다.

### 저장 파일 구성

| 파일 | 저장 내용 | 용도 |
|---|---|---|
| `transactions.jsonl` | 거래 내역 | 수입 및 지출 기록 |
| `categories.json` | 카테고리 목록 | 거래 카테고리 관리 |
| `budgets.json` | 월별 예산 | 예산 설정 및 조회 |
| `recurring.json` | 반복 규칙 | 반복 거래 관리 |

### JSONL과 CSV의 차이

| 구분 | JSONL | CSV |
|---|---|---|
| 데이터 구조 | JSON 객체를 한 줄씩 저장 | 행과 열로 구성된 표 형식 |
| 데이터 표현 | 다양한 자료형 및 중첩 구조 지원 | 기본적으로 평면적인 데이터 구조 |
| 가독성 | 구조화된 데이터 확인에 적합 | 스프레드시트에서 확인하기 편리 |
| 데이터 처리 | 한 줄씩 순차 처리 가능 | 행 단위로 읽고 쓰기 가능 |
| 주요 활용 | 프로그램 내부 데이터 저장 | 외부 프로그램과 데이터 교환 |

### JSONL을 내부 저장 형식으로 선택한 이유

이 프로젝트에서는 거래 데이터를 JSONL 형식으로 저장하기로 결정했습니다.

1. 거래 한 건을 하나의 JSON 객체로 표현할 수 있습니다.
2. 태그와 같은 배열 형태의 데이터를 그대로 저장할 수 있습니다.
3. 제너레이터를 활용하여 거래 데이터를 한 줄씩 순차적으로 읽을 수 있습니다.
4. Python의 JSON 표준 라이브러리만으로 읽기와 쓰기를 처리할 수 있습니다.

반면 CSV는 엑셀 등 외부 프로그램에서 확인하고 데이터를 교환하기에 편리하므로 가져오기와 내보내기 기능에 사용했습니다.

**최종적으로 JSONL은 내부 데이터 저장용, CSV는 외부 데이터 교환용으로 역할을 구분했습니다.**

### 원자적 저장 방식

거래, 카테고리 및 반복 규칙 데이터를 저장할 때 임시 파일에 먼저 기록한 다음 `os.replace()`를 이용하여 기존 파일을 교체하는 방식을 적용했습니다.

이를 통해 저장 도중 문제가 발생했을 때 기존 데이터가 바로 덮어써지는 위험을 줄이도록 구현했습니다.

## 9. 보너스 과제 및 추가 구현

기본 기능 외에도 데이터 안정성과 사용 편의성을 높이기 위한 네 가지 기능을 추가했습니다.

### BONUS 01. 자동 백업 및 무결성 검증

거래 내역과 관련 설정 파일을 ZIP 파일로 백업하는 기능입니다.

- 거래 내역 백업
- 카테고리 백업
- 예산 백업
- 반복 규칙 백업
- ZIP 파일 무결성 검사
- 백업 데이터와 원본 데이터 일치 여부 확인

백업에 포함되는 네 가지 파일을 확인하고, ZIP 무결성 및 원본 데이터 일치 여부를 검증했습니다.

![BONUS 01 - 백업 생성 및 무결성 검증](images/BONUS01_Backup_Creation_and_Integrity_Test.png)

### BONUS 02. 반복 거래 자동 생성

매월 반복되는 지출이나 수입을 규칙으로 등록하고, 지정한 월에 거래 내역을 자동 생성하는 기능입니다.

- 반복 날짜 및 금액 설정
- 반복 규칙 저장 및 조회
- 월별 거래 자동 생성
- 이미 생성된 거래의 중복 방지
- 해당 월의 마지막 날짜를 고려한 날짜 처리
- 잘못된 날짜와 카테고리 입력 검증

![BONUS 02 - 반복 거래 테스트](images/BONUS02_Recurring_Test.png)

### BONUS 03. 한글 지원 테이블 출력

터미널에서 거래 목록을 표 형태로 출력하는 기능입니다.

- 한글과 영문을 고려한 출력 폭 계산
- 금액 및 거래 정보 열 정렬
- 긴 텍스트 처리
- 제너레이터를 활용한 순차 출력

![BONUS 03 - 테이블 출력](images/BONUS03_Table_Output.png)

### BONUS 04. 데이터 원자성 검증

거래 수정 및 삭제 과정에서 오류가 발생하더라도 기존 데이터가 보존되는지 확인하는 기능입니다.

- 수정 성공 여부 확인
- 삭제 성공 여부 확인
- 수정 실패 시 원본 데이터 보존
- 삭제 실패 시 원본 데이터 보존

![BONUS 04 - 원자성 테스트](images/BONUS04_Atomicity_Test.png)

## 10. 실행 방법

별도의 외부 라이브러리 설치 없이 Python 환경에서 실행할 수 있습니다.

프로젝트 폴더에서 터미널을 열고 다음 명령어를 입력합니다.

```bash
python -m budget_app -help
```

## 11. 주요 명령어 및 사용 예시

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

### 반복 거래 관리

```bash
# 반복 규칙 등록
python -m budget_app recurring add

# 반복 규칙 조회
python -m budget_app recurring list

# 지정 월 반복 거래 생성
python -m budget_app recurring generate -month 2027-01
```

### 데이터 백업

```bash
python -m budget_app backup
```

## 12. CSV 파일 형식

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

## 13. 테스트 및 검증

프로그램의 주요 기능을 실제 터미널과 자동 테스트를 통해 검증했습니다.

### 자동 테스트 결과

총 16개의 자동 테스트를 실행했으며 모두 통과했습니다.

| 테스트 파일 | 검증 내용 | 통과 |
|---|---|---:|
| `test_backup.py` | 백업 파일 구성 및 오류 상황 | 3/3 |
| `test_recurring.py` | 반복 거래 및 중복 방지 | 6/6 |
| `test_table.py` | 한글 폭, 정렬 및 텍스트 처리 | 3/3 |
| `test_atomicity.py` | 수정·삭제 성공 및 실패 상황 | 4/4 |
| **합계** | **전체 자동 테스트** | **16/16** |

전체 테스트는 다음 명령어로 실행할 수 있습니다.

```bash
python -m unittest discover -s tests -v
```

![전체 자동 테스트 결과](images/FINAL_Automated_Tests.png)

### 10만 건 데이터 성능 검증

10만 건의 가상 거래 데이터를 생성하여 저장, 조회 및 서비스 기능의 처리 시간을 측정했습니다.

**① 저장 및 전체 조회 성능**

| 측정 항목 | 결과 |
|---|---:|
| 저장 데이터 | 100,000건 |
| 실제 조회 데이터 | 100,000건 |
| 저장 시간 | 6.933초 |
| 조회 시간 | 1.621초 |
| 저장 중 추가 메모리 최고치 | 1.53 MB |
| 조회 중 메모리 최고치 | 0.05 MB |
| 파일 크기 | 16.40 MB |
| 날짜 정렬 | 정상 |
| 데이터 건수 일치 | True |

![10만 건 저장 및 조회 성능 테스트](images/FINAL_Performance_100K.png)

**② 서비스 기능별 성능**

동일한 10만 건 규모의 가상 거래 데이터를 사용하여 주요 서비스 기능의 처리 시간을 측정했습니다.

| 기능 | 처리 시간 |
|---|---:|
| 테스트 데이터 저장 | 1.224초 |
| 상위 10건 목록 조회 | 0.407초 |
| 조건 검색 | 0.498초 |
| 월별 요약 | 0.415초 |
| 거래 수정 | 2.074초 |
| 거래 삭제 | 1.864초 |
| 최종 건수 확인 | 0.365초 |

![10만 건 서비스 기능별 성능 테스트](images/FINAL_Service_Performance_100K.png)

**③ 데이터 정확성 검증**

- 검색 결과 100,000건 확인
- 수정된 거래 내용이 실제 파일에 저장되는지 확인
- 삭제한 거래 ID가 실제 파일에서 제거되는지 확인
- 최종 거래 건수가 99,999건인지 확인

모든 정확성 검증이 정상적으로 통과했습니다.

### 성능 분석 및 개선 방향

이번 테스트를 통해 데이터 규모가 10만 건인 환경에서도 거래 조회, 검색 및 월별 요약 기능이 정상적으로 작동하는 것을 확인했습니다.

현재 구현의 장점은 다음과 같습니다.

- 제너레이터를 이용한 순차적인 거래 데이터 처리
- `heapq`를 활용한 상위 거래 조회
- 임시 파일과 `os.replace()`를 이용한 저장 안정성
- 반복 거래 생성 시 중복 방지

반면 다음과 같은 개선 가능성도 확인했습니다.

- 조건 검색 시 전체 거래 데이터를 순회하는 구조
- 월별 요약 시 전체 거래 데이터를 확인하는 구조
- 수정 및 삭제 시 기존 파일을 다시 작성하는 구조

향후 데이터 규모가 더 커질 경우 날짜 및 카테고리별 색인(Index)을 도입하거나 데이터베이스를 활용하여 검색 및 수정 성능을 개선할 수 있습니다.

※ 성능 측정 결과는 해당 테스트 환경에서 한 차례 실행한 측정값이며, 실제 사용 환경과 데이터 구성에 따라 달라질 수 있습니다. 메모리 수치는 `tracemalloc`으로 측정한 Python 추가 메모리 할당량이며, 저장 중 추가 메모리는 사전에 생성한 거래 객체 목록의 메모리를 포함하지 않습니다.

## 14. 프로젝트를 마치며

이번 프로젝트를 통해 Python의 문법을 학습하는 것에서 나아가 여러 기능을 하나의 프로그램으로 연결하는 과정을 경험했습니다.

특히 거래 데이터를 입력하고 검증한 뒤 파일에 저장하는 과정, 기능별로 모듈을 분리하는 방법, 제너레이터와 데코레이터를 실제 기능에 적용하는 방법을 익힐 수 있었습니다.

또한 CSV 데이터 가져오기와 내보내기를 구현하면서 프로그램 내부 데이터와 외부 파일이 서로 연결되는 구조도 이해할 수 있었습니다.

추가로 백업과 원자적 저장을 구현하고, 10만 건의 가상 데이터를 이용해 성능을 측정하면서 단순히 기능이 동작하는 것뿐만 아니라 데이터의 안정성과 처리 효율도 중요하다는 점을 확인했습니다.

이번 미션은 Python의 여러 개념을 실제로 동작하는 작은 서비스에 적용하고, 프로그램의 전체적인 데이터 흐름을 이해하는 경험이 되었습니다.