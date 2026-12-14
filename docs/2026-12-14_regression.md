# 2026-12-14 | CCSI 추가 설명력과 예측 성능 비교 (회귀 분석)

## 선행 작업 완료 (사용자 확인)

- 통합 VIEW `public.vw_monthly_analysis` 202개 월 생성
- 날짜 중복 0건, 빠진 월 0건 확인
- 0~6개월 CCSI 선행 상관분석 실행·출력 확인
- 실제 상관계수 **수치**는 채팅에 전달되지 않아 임의로 기록하지 않음

참고: [2026-12-14 월별 VIEW / 시차 분석](2026-12-14_monthly_join.md)

## 이번에 새로 준비한 파일

- [sql/05_regression_feature_check.sql](../sql/05_regression_feature_check.sql): `LAG()`로 월별 과거값을 조회하는 학습용 SQL
- [scripts/regression_analysis.py](../scripts/regression_analysis.py): 기초 모형과 CCSI 추가 모형을 동일한 시계열 학습/평가 구간에서 비교

**상태:** 코드 작성·GitHub 반영 완료. 사용자의 로컬 DB에서 SQL 조회 및 Python 회귀 실행 결과는 아직 확인 전.

## 핵심 연구 질문

“소비심리 변화가 **과거 소매판매, 물가, 금리, 실업률에 추가해** 다음 달 소매판매의 전월 대비 변화를 설명하거나 예측하는 데 도움이 되는가?”

기존 상관계수는 두 변수의 선형적 동행 관계만 보여준다. 회귀 분석에서는 다른 변수들을 함께 투입해 **조건부 연관성**을 탐색하고, 마지막 24개월 구간에서 예측 오차도 비교한다. 인과 추론은 아님.

## SQL 학습: LAG()

```sql
LAG(ccsi, 1) OVER (ORDER BY month_date)
```

현재 행의 직전 월 CCSI를 조회한다. `LAG(ccsi, 2)`는 2개월 전이다.

이번 실습의 과거 소비심리 변화량은 `ccsi_prev1 - ccsi_prev2`로, 월 t의 소매판매를 설명할 때 월 t-1과 t-2 사이의 소비심리 변화만 활용한다.

`NULLIF(retail_prev1, 0)`은 0으로 나누는 계산을 회피한다.

## Python 변수 생성

- 종속변수 `retail_mom_pct`: 소매판매 계절조정 지수의 전월 대비 증감률(%).
- `retail_mom_lag1`: 과거 한 달 전 소매판매 증감률.
- `cpi_yoy_lag1`: 과거 한 달 전 소비자물가 전년동월 대비 증가율.
- `loan_rate_lag1`: 과거 한 달 전 가계대출금리.
- `unemployment_lag1`: 과거 한 달 전 전체 실업률.
- `ccsi_change_lag1`: 과거 한 달 전 CCSI 변화량.

소매판매 지수의 계산된 월별 증감률과 원본 Excel의 `reported_retail_yoy_pct`는 정의가 달라 같은 열로 취급하지 않는다.

## 비교 모형

- **A (기본):** 과거 소비 변화, CPI 증가율, 대출금리, 실업률
- **B (확장):** A + 한 달 전 CCSI 변화

데이터는 결측 제거 후 시간순으로 구분한다.

- **학습 구간:** 앞쪽 월들
- **테스트 구간:** 마지막 24개월
- **동일 월 비교:** 두 모형에 같은 학습 행/테스트 행을 사용
- **OLS + HAC 표준오차 (maxlags=3):** 시계열 자기상관에 어느 정도 견고한 계수 표준오차를 계산 (모델 지정 오류·인과 문제는 해결하지 못함)

## 실행

1. 프로젝트 루트에서 `python -m pip install statsmodels`
2. DBeaver에서 `sql/05_regression_feature_check.sql` 실행
3. VSCode 터미널에서 `python scripts/regression_analysis.py` 실행
4. `Train`/`Test` 날짜와 개수, `MAE`/`RMSE`, CCSI 계수·HAC p-value 확인
5. 실제 출력에서 확인한 값만 이 파일에 기입

```powershell
git status
git pull origin main
python -m pip install statsmodels
python scripts/regression_analysis.py
```

`git pull`은 로컬 파일을 수정 중인 상태라면 먼저 변경 내역을 확인하고 진행한다.

## 검증 기준

| 검사 | 확인할 사항 |
|---|---|
| 통합 데이터 | 202행, 2010-01 ~ 2026-10, 고유 월 |
| 회귀용 자료 | 시차 및 CPI 12개월 변화율 계산으로 202행보다 적음 |
| 평가용 자료 | 마지막 **24개월** |
| 평가 방식 | Train 과거 → Test 미래, 무작위 분리 없음 |
| MAE, RMSE | 두 모델 모두 계산 가능하며 **작을수록 좋음** |
| B 추가 설명력 | 학습 R², CCSI 변화량 계수와 p-value 확인 |
| B 추가 예측력 | 평가 MAE/RMSE가 A보다 낮은지 확인 |

**해석 주의:** 학습 R² 상승이 평가 RMSE 개선을 보장하지 않는다. 단일 24개월 분할은 탐색적 검증이며 추후 시계열 교차검증과 시차 선택의 과적합 검토가 필요하다. CCSI 변화가 통계적으로 유의하더라도 인과관계의 증거는 아니다.

## 실행 후 작성할 결과

- [ ] `LAG` SQL 실행 성공
- [ ] 회귀용 완전관측 월 수: ____
- [ ] Train: ____개월, 기간 ____
- [ ] Test: 24개월, 기간 ____
- [ ] Model A — MAE: ____, RMSE: ____
- [ ] Model B — MAE: ____, RMSE: ____
- [ ] CCSI 계수: ____, HAC p-value: ____
- [ ] 해석 및 후속 의문: ____
