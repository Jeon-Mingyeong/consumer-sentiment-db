# 2026-12-14 | 월별 경제통계 통합 VIEW와 소비심리 시차 탐색

## 완료한 전 단계 (사용자 보고)

- [x] 가상환경과 필수 라이브러리 설치
- [x] `scripts/preprocess.py` 작성 및 Excel 5종 전처리 결과 검증
- [x] `.env` 설정과 `scripts/load_db.py` 작성
- [x] `consumer_sentiment`: 221행 적재
- [x] `retail_sales_index`: 382행 적재
- [x] `consumer_prices`: 227행 적재
- [x] `loan_rates`: 370행 적재
- [x] `unemployment_rates`: 7,458행 적재
- [x] SQL 행 수·결측·JOIN 검증
- [x] 전처리 및 적재 코드 GitHub 커밋

*상기 DB 적재와 검증은 사용자가 완료했다고 보고한 결과다. GitHub에서 코드 파일 존재는 별도로 확인했으나, 사용자의 로컬 DB에 직접 접속하여 검사한 것은 아니다.*

## 이번 학습 목표

1. 5개 테이블을 날짜별로 연결하는 `VIEW` 생성.
2. 월별 데이터가 중복·누락 없이 총 202개월인지 확인.
3. 월별 소비심리지수 변화량과 소매판매지수 전월 대비 증감률 생성.
4. CCSI가 0~6개월 선행할 때의 상관계수 탐색.
5. 결과를 확인한 뒤 상관과 인과의 차이를 해석.

## 생성한 프로젝트 파일

- [sql/03_create_monthly_view.sql](../sql/03_create_monthly_view.sql): 5개 경제지표 JOIN
- [sql/04_validate_monthly_view.sql](../sql/04_validate_monthly_view.sql): 날짜·중복·NULL·누락 월 검증
- [scripts/analyze_monthly.py](../scripts/analyze_monthly.py): pandas를 사용한 시차 상관 탐색

## SQL 개념

- `INNER JOIN`: 소비심리·소매판매처럼 양쪽에 있는 월만 남긴다.
- `LEFT JOIN`: 핵심 월을 유지하며 물가·금리·전체 실업률을 붙인다.
- `VIEW`: 데이터를 복사하지 않고 SELECT 정의를 저장한다.
- `COUNT(DISTINCT month_date)`: 고유 월의 수를 구한다.
- `GROUP BY ... HAVING COUNT(*) > 1`: 중복 월을 찾는다.
- `COUNT(*) - COUNT(column)`: 특정 열에서 NULL인 건수를 센다.

**실업률 주의:** 원본은 매달 성별·연령대별 여러 행을 포함한다. `age_group='계' AND gender='계'`로 월별 전체값 한 행만 연결한다. 그렇지 않으면 날짜당 행이 늘어난다.

## 직접 실행할 순서

1. `sql/03_create_monthly_view.sql`을 DBeaver의 `consumer_economy_db`에서 실행한다.
2. `sql/04_validate_monthly_view.sql`을 실행한다.
3. 검증 결과가 정상인지 확인한 뒤 `python scripts/analyze_monthly.py`를 실행한다.
4. 실제 상관계수와 유효 관측 월 수를 기록하고 해석한다.

## 예상 검증 결과 (실행 전 예상값)

| 검증 항목 | 예상 |
|---|---|
| `COUNT(*)` | 202 |
| `COUNT(DISTINCT month_date)` | 202 |
| 첫 월 | 2010-01-01 |
| 마지막 월 | 2026-10-01 |
| 날짜 중복 | 0행 |
| 빠진 월 | 0행 |
| 핵심 지표의 결측 | `missing_ccsi=0`, `missing_retail=0` 예상 |

표의 값은 현재 원본 데이터와 기간 조건을 바탕으로 한 **기대 결과**다. 실제 출력은 아직 확인되지 않았으며, 다르게 나오면 원인을 조사한다.

## Python 개념

- `pd.read_sql(...)`: PostgreSQL VIEW 조회 결과를 DataFrame으로 읽기
- `.diff()`: 전월 대비 지수 포인트 차이
- `.pct_change(fill_method=None) * 100`: 전월 대비 증가율(%)
- `.shift(k)`: k개월 이전 값을 현재 월 행으로 이동
- `.corr()`: 쌍별 결측을 제외한 피어슨 상관계수
- `valid_months`: 해당 시차 상관에 실제로 사용된 관측월 수

양의 `lag_months`는 **과거 소비심리 → 현재 소매판매**의 순서를 뜻한다. 선행 상관은 인과관계를 입증하지 않으며, 시차 후보를 탐색하기 위한 단계다.

## 실제 실행 결과를 작성할 곳

- [ ] VIEW 생성 성공 여부: ____
- [ ] 총 행 수 / 고유 월 수: ____ / ____
- [ ] 중복 월·누락 월 수: ____ / ____
- [ ] 핵심 지표 NULL: CCSI ____, 소매판매 ____
- [ ] 0~6개월 시차별 상관계수: ____
- [ ] 시차별 표본 수: ____
- [ ] 발생한 SQL/Python 오류와 해결 과정: ____

## 다음 연구 단계

단순 상관계수로 시차 후보를 찾은 다음, 소매판매 자체의 과거값·물가·금리·실업률을 고려한 회귀모형과 기간별 안정성 검사를 진행한다.

## 2026-12-14 완료 결과 업데이트 (사용자 실행 확인)

사용자는 DBeaver에서 `sql/03_create_monthly_view.sql` 및 `sql/04_validate_monthly_view.sql` 실행, **통합 VIEW 202행**, 날짜별 **중복 0건 및 누락 월 0건**, `python scripts/analyze_monthly.py` 실행, **시차별 상관계수 출력 확인**을 모두 완료했다고 보고했다.

- [x] VIEW 생성 및 검증 SQL 실행
- [x] 월별 VIEW 총 202행 확인
- [x] 중복 월 0건, 빠진 월 0건 확인
- [x] CCSI 선행 시차별 상관계수 계산 및 확인

**결과 기록 시 주의:** 시차별 상관계수의 실제 숫자와 각 시차의 유효 관측 수는 채팅에 제공되지 않았으므로 수치를 만들어 쓰지 않았다. 확정된 값만 남긴다.

**다음 분석:** [2026-12-14 회귀 및 예측 비교](2026-12-14_regression.md): 소비심리 추가 전후 두 회귀모형의 24개월 테스트 예측 오차 비교. 해당 모델의 결과는 아직 실행 전이다.
