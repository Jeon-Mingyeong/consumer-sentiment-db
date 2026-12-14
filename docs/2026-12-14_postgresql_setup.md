# 2026-12-14 | PostgreSQL 데이터베이스 준비 및 GitHub 첫 업로드

## 프로젝트 목표
한국의 소비자심리지수(CCSI)가 실제 소매판매액지수의 변화를 선행하는지 분석하기 위해, 월별 경제통계를 PostgreSQL에 저장하고 SQL·Python으로 분석한다.

## 오늘 실제로 진행한 내용

| 작업 | 결과 | 근거 |
|---|---|---|
| 수집한 공식 경제통계 5종을 프로젝트에 정리 | 완료 | 저장소 `data/` 폴더의 Excel 5개 확인 |
| 테이블 정의 SQL 작성 | 파일 작성 완료 | `sql/01_create_tables.sql` 존재 |
| 데이터베이스 생성 시도 | 기존 DB가 있다는 오류 확인 | `SQL Error [42P04]` |
| 현재 DB 연결 확인 | 확인 전 | `SELECT current_database();` 결과 미확인 |
| `CREATE TABLE` SQL 실행 | 확인 전 | 파일 존재만 확인됨 |
| Excel 전처리 및 PostgreSQL 적재 | 확인 전 | 실행 결과·행 수 미확인 |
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

**다음 확인:** DBeaver에서 `consumer_economy_db`에 연결한 SQL 편집기를 연 뒤 다음 명령어를 실행한다.

```sql
SELECT current_database();
```

예상 출력은 `consumer_economy_db`이지만, 실제 출력은 아직 기록하지 않았다.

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

**주의:** SQL 파일이 저장소에 있다는 사실만으로 실제 PostgreSQL에 테이블이 만들어졌다고 볼 수 없다. DBeaver에서 실행하고 `information_schema.tables` 조회로 검증해야 한다.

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

- [ ] `consumer_economy_db` 연결과 `SELECT current_database();` 결과 확인
- [ ] `sql/01_create_tables.sql` 실행
- [ ] 테이블 6개가 생성되었는지 SQL로 검증
- [ ] `calendar_month`에 월별 기준 날짜 적재
- [ ] Excel 5개 구조에 맞춘 전처리 및 적재 스크립트 작성
