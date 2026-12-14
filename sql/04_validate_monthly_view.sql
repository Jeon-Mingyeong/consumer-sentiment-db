-- 2026-12-14
-- 통합 VIEW의 행 수, 날짜 범위, 월별 중복, NULL 검증
-- 모든 쿼리는 조회 전용. 실제 결과는 로컬 DBeaver에서 확인한다.

-- 1. 날짜와 행 수: 2010-01 ~ 2026-10, 정상이라면 202행
SELECT COUNT(*) AS total_rows,
       COUNT(DISTINCT month_date) AS unique_months,
       MIN(month_date) AS first_month,
       MAX(month_date) AS last_month
FROM public.vw_monthly_analysis;

-- 2. 중복 월 검사: 0행이어야 함
SELECT month_date, COUNT(*) AS row_count
FROM public.vw_monthly_analysis
GROUP BY month_date
HAVING COUNT(*) > 1
ORDER BY month_date;

-- 3. 통제변수 및 핵심 지표의 NULL 개수
SELECT
    COUNT(*) - COUNT(ccsi) AS missing_ccsi,
    COUNT(*) - COUNT(retail_sa_index) AS missing_retail,
    COUNT(*) - COUNT(cpi_2020_base) AS missing_cpi,
    COUNT(*) - COUNT(household_rate_pct) AS missing_loan_rate,
    COUNT(*) - COUNT(unemployment_pct) AS missing_unemployment
FROM public.vw_monthly_analysis;

-- 4. 실제 월별 행 조회
SELECT *
FROM public.vw_monthly_analysis
ORDER BY month_date
LIMIT 12;

-- 5. 전체 월이 정확히 1개월 간격인지 확인 (빠진 월은 0행)
SELECT expected_month::date AS missing_month
FROM generate_series(
    DATE '2010-01-01',
    DATE '2026-10-01',
    INTERVAL '1 month'
) AS expected_month
LEFT JOIN public.vw_monthly_analysis v
    ON v.month_date = expected_month::date
WHERE v.month_date IS NULL
ORDER BY missing_month;
