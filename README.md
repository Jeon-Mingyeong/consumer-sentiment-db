# Consumer Sentiment & Retail Sales Analysis

## 프로젝트 소개

한국의 **소비자심리지수(CCSI)가 실제 소매판매 변화보다 먼저 움직이는지** 탐색하는 시계열 데이터 분석 프로젝트입니다. 공식 경제통계를 수집하여 PostgreSQL에 저장하고, SQL·Python으로 정제, 연결, 분석하는 과정을 날짜별로 기록합니다.

> **현재 상태 (2026-12-14):** 사용자 확인 기준으로 PostgreSQL DB 생성·연결, 6개 테이블 생성, `calendar_month` 383행 적재, SQL 조회, GitHub 첫 push를 완료했습니다. Excel 5종의 실제 DB 적재는 다음 실습입니다.

## 연구 질문

- 소비자심리 변화가 1~6개월 후 소매판매 변화와 관련 있는가?
- 소비지출전망CSI와 종합 CCSI 중 어떤 지표의 선행성이 더 강한가?
- 소비자물가, 가계대출금리, 실업률 등을 고려해도 관계가 유지되는가?

## 기술 스택

- **DBMS:** PostgreSQL
- **SQL 도구:** DBeaver
- **분석:** Python, pandas (예정)
- **개발 및 버전관리:** VSCode, Git, GitHub

## 데이터

| 수집 데이터 | 공식 출처 | 역할 |
|---|---|---|
| 소비자동향조사 | 한국은행 ECOS | 소비자심리 및 전망 지표 |
| 소매판매액지수 | 국가데이터처 | 실제 소비의 대리 지표 |
| 소비자물가지수 | KOSIS | 물가 통제 |
| 예금은행 가계대출금리 | 한국은행 ECOS | 금융비용 통제 |
| 성·연령별 실업률 | KOSIS | 고용 상황 통제 |

원본 Excel 파일은 현재 `data/`에 저장되어 있습니다. 공식 데이터 출처와 이용 조건, 변경 이력은 앞으로 문서화할 예정입니다.

## 데이터베이스 설계

테이블 정의: [sql/01_create_tables.sql](sql/01_create_tables.sql)

- `calendar_month`: 월별 기준 날짜
- `consumer_sentiment`: CCSI 및 소비·소득 전망
- `retail_sales_index`: 월별 소매판매액지수
- `consumer_prices`: 소비자물가지수
- `loan_rates`: 가계대출금리
- `unemployment_rates`: 월 × 성별 × 연령별 실업률

**설계 파일 작성과 실제 DB 생성·적재는 구별해 기록합니다.**

## 진행 상황

- [x] 공식 경제통계 Excel 5개 수집
- [x] SQL 테이블 정의 파일 작성
- [x] 로컬 Git 저장소 및 GitHub `main` 브랜치 연결
- [x] `consumer_economy_db` 생성 및 연결 (사용자 확인)
- [x] SQL 테이블 6개 생성 및 조회 (사용자 확인)
- [x] `calendar_month` 383행 적재 (사용자 확인)
- [ ] Excel 전처리
- [ ] PostgreSQL 데이터 적재 및 무결성 검증
- [ ] SQL EDA와 JOIN
- [ ] 시차 분석 및 결과 해석

## 학습 기록 (실제 날짜 기준)

| 날짜 | 주제 | 진행 상황 |
|---|---|---|
| [2026-12-14](docs/2026-12-14_postgresql_setup.md) | DB 생성·연결, 6개 테이블 생성, 383개월 날짜 적재, GitHub 연결 | 완료(사용자 확인) |
| [2026-12-14](docs/2026-12-14_excel_etl.md) | Excel 5종 ETL, SQL 적재·검증 실습 | 실습 준비·검증 완료 / 로컬 적재 진행 전 |

새로운 학습 내용은 `docs/YYYY-MM-DD_주제.md` 형식으로 추가합니다. 같은 날의 후속 학습은 해당 날짜 문서를 갱신합니다.

## 다음 실습

Python의 `pandas`로 Excel 5종을 파일별로 정제하고, `SQLAlchemy`로 이미 생성된 PostgreSQL 테이블에 순서대로 적재한 뒤 SQL로 행 수와 결측값을 검증합니다.

## 데이터 및 보안

- DB 접속 비밀번호와 API 키는 `.env`에만 저장하고 커밋하지 않습니다.
- `.gitignore`는 **새로 추가하는 비추적 파일**에만 자동 적용되므로, 기존 Git 추적 파일은 별도 관리가 필요합니다.
- 원본 공개통계 자료를 재배포할 때는 해당 통계의 이용 조건을 확인합니다.
