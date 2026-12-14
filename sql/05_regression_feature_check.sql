-- 2026-12-14
-- 05: regression feature learning - read-only SELECT
-- Run in DBeaver after connecting to consumer_economy_db.
-- JOIN view must already exist and contain one row per month.

WITH lagged AS (
    SELECT
        month_date,
        ccsi,
        retail_sa_index,
        LAG(ccsi, 1) OVER (ORDER BY month_date) AS ccsi_prev1,
        LAG(ccsi, 2) OVER (ORDER BY month_date) AS ccsi_prev2,
        LAG(retail_sa_index, 1) OVER (ORDER BY month_date) AS retail_prev1
    FROM public.vw_monthly_analysis
)
SELECT
    month_date,
    ccsi,
    ccsi_prev1 - ccsi_prev2 AS ccsi_change_lag1,
    retail_sa_index,
    retail_prev1,
    ROUND(
        (retail_sa_index / NULLIF(retail_prev1, 0) - 1) * 100,
        3
    ) AS retail_mom_pct
FROM lagged
ORDER BY month_date
LIMIT 15;

-- The first retail growth value should be NULL because no previous
-- month exists in this VIEW. The first two ccsi_change_lag1 values
-- should be NULL, since two past observations are needed.
