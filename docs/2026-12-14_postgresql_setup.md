# 2026-12-14 | PostgreSQL 데이터베이스 준비 및 GitHub 첫 업로드

## 프로젝트 목표
한국의 소비자심리지수(CCSI)가 실제 소매판매액지수의 변화를 선행하는지 분석하기 위해, 월별 경제통계를 PostgreSQL에 저장하고 SQL·Python으로 분석한다.

## 오늘 실제로 진행한 내용

| 작업 | 결과 | 근거 |
|---|---|---|
| 수집한 공식 경제통계 5종을 프로젝트에 정리 | 완료 | 저장소 `data/` 폴더의 Excel 5개 확인 |
| 테이블 정의 SQL 작성 | 파일 작성 완료 | `sql/01_create_tables.sql` 존재 |
| 데이터베이스 생성 시도 | 기존 DB가 있다는 오류 확인 | `SQL Error [42P04]` |
| 현재 DB 연결 확인 | 완료 (사용자 확인) | `consumer_economy_db` 연결 완료 보고 |
| `CREATE TABLE` SQL 실행 | 완료 (사용자 확인) | 6개 테이블 생성 및 조회 완료 보고 |
| `calendar_month` 날짜 적재 | 완료 (사용자 확인) | 383행 적재 및 SELECT 확인 보고 |
| Excel 전처리 및 PostgreSQL 적재 | 진행 예정 | 이번 단계에서 파일별로 실행 |
| 로컬 Git 저장소 연결과 GitHub 업로드 | 완료 | `main -> main`, `origin/main` 추적 |

## 1. PostgreSQL에서 만난 오류

DBeaver에서 실행한 SQL:

```sql
CREATE DATABASE consumer_economy_db;
```

오류 메시지:

```text
SQL Error [42P04]
database "consumer_economy_db" already exists
```

**이해한 내용:** 같은 이름의 데이터베이스가 이미 존재한다. 새로 만드는 것(`CREATE DATABASE`)과 기존 데이터베이스에 접속하는 것은 별개의 작업이다. 기존 DB를 삭제하거나 재생성할 필요가 없다.

**이후 확인됨 (사용자 보고):** DBeaver에서 `consumer_economy_db`에 연결하고 다음 SQL과 관련 확인 작업을 완료했다.

```sql
SELECT current_database();
```

사용자가 연결과 SELECT 확인을 완료했다고 보고했다. 실제 쿼리 결과 스크린샷은 문서에 첨부되지 않았다.

## 2. Git 명령어를 실행하면서 배운 점

```powershell
git init -b main
git status
git status --ignored
git add .
git commit -m "docs: initialize economic database project"
```

실제 출력에 `Reinitialized existing Git repository`, `On branch main`, `working tree clean`, `nothing to commit`이 나타났다.

- `git init`: 현재 폴더를 Git 저장소로 설정한다. 이미 Git 저장소라면 다시 초기화한다.
- `git status`: 변경된 파일과 현재 브랜치를 확인한다.
- `git add .`: 변경 파일을 커밋 준비 영역에 넣는다.
- `git commit`: 준비된 변경 사항을 로컬 이력에 저장한다.
- `nothing to commit`: 새로운 변경사항이 없으므로 새 커밋을 만들지 않았다.

이후 GitHub 저장소를 원격 저장소로 등록했다.

```powershell
git remote add origin https://github.com/Jeon-Mingyeong/consumer-sentiment-db.git
git push -u origin main
```

실제로 다음 메시지가 출력되어 첫 업로드 성공을 확인했다.

```text
[new branch] main -> main
branch 'main' set up to track 'origin/main'.
```

- `origin`: 원격 저장소의 별칭
- `main`: 작업 브랜치 이름
- `git push -u origin main`: 로컬 `main` 내용을 GitHub로 올리고 원격 브랜치 추적 관계를 설정한다.

## 3. 지금까지 설계한 테이블

`sql/01_create_tables.sql`에 다음 6개 테이블 생성 구문이 작성되어 있다.

| 테이블 | 의미 | 기본키 |
|---|---|---|
| `calendar_month` | 연·월 공통 기준 | `month_date` |
| `consumer_sentiment` | 소비자심리 및 전망 지표 | `month_date` |
| `retail_sales_index` | 소매판매액지수 | `month_date` |
| `consumer_prices` | 소비자물가지수 | `month_date` |
| `loan_rates` | 예금은행 가계대출금리 | `month_date` |
| `unemployment_rates` | 성별·연령별 실업률 | `month_date, age_group, gender` |

**실습 진행:** 사용자는 SQL 파일을 DBeaver에서 실행하여 6개 테이블을 생성하고 SELECT로 확인했다고 보고했다. 또한 `calendar_month`에 383행을 적재했다.

## 4. 다음 실습에서 확인할 SQL

```sql
-- 1. 지금 연결된 DB 이름
SELECT current_database();

-- 2. public 스키마에 있는 테이블 목록
SELECT table_name
FROM information_schema.tables
WHERE table_schema = 'public'
  AND table_type = 'BASE TABLE'
ORDER BY table_name;

-- 3. (calendar_month 생성 및 날짜 적재 후) 월별 기준 행 개수
SELECT COUNT(*) FROM calendar_month;
```

## 5. 데이터 관리 메모

현재 공개 저장소의 `data/`에 원본 Excel 파일 5개가 Git으로 추적되고 있다. `.gitignore`의 `data/raw/` 규칙은 이미 추적 중인 `data/*.xlsx`를 자동으로 제외하지 않는다. 향후 원본 업로드 정책을 정하고, 개인정보·자격증명·배포 제한 자료가 없는지 확인한다.

## 다음 단계 체크리스트

- [x] `consumer_economy_db` 연결과 SELECT 확인 (사용자 보고)
- [x] `sql/01_create_tables.sql` 실행 (사용자 보고)
- [x] 테이블 6개 생성 및 조회 (사용자 보고)
- [x] `calendar_month`에 383개 월별 날짜 적재 (사용자 보고)
- [ ] Excel 5개 구조에 맞춘 전처리 및 적재 스크립트 실행

이후 학습: [2026-12-14 Excel ETL 실습](2026-12-14_excel_etl.md)
