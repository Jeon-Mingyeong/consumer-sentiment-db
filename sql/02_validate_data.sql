
-- ======================================
-- 2026-12-14
-- PostgreSQL 데이터 적재 결과 검증
-- ======================================

-- 1. 데이터별 전체 행 수
SELECT 'consumer_sentiment' AS table_name,
       COUNT(*) AS row_count
FROM consumer_sentiment

UNION ALL

SELECT 'retail_sales_index', COUNT(*)
FROM retail_sales_index

UNION ALL

SELECT 'consumer_prices', COUNT(*)
FROM consumer_prices

UNION ALL

SELECT 'loan_rates', COUNT(*)
FROM loan_rates

UNION ALL

SELECT 'unemployment_rates', COUNT(*)
FROM unemployment_rates;


-- 2. 소매판매액지수 결측값
SELECT
    COUNT(*) AS total_rows,
    COUNT(*) - COUNT(reported_retail_yoy_pct)
        AS missing_yoy
FROM retail_sales_index;


-- 3. 실업률 결측값
SELECT
    COUNT(*) AS total_rows,
    COUNT(*) - COUNT(unemployment_pct)
        AS missing_rate
FROM unemployment_rates;


-- 4. 실업률에서 특정 날짜 확인
SELECT *
FROM unemployment_rates
WHERE month_date = '2020-01-01'
ORDER BY age_group, gender;


-- 5. 소비심리와 소매판매 공통 기간 확인
SELECT
    COUNT(*) AS matched_months,
    MIN(s.month_date) AS first_month,
    MAX(s.month_date) AS last_month
FROM consumer_sentiment s
INNER JOIN retail_sales_index r
    ON s.month_date = r.month_date
WHERE s.month_date BETWEEN '2010-01-01'
                       AND '2026-10-01';
