-- 2026-12-14
-- 월별 경제통계 통합 VIEW
-- 기존 테이블을 삭제/수정하지 않고 날짜 기준으로 연결한다.
-- DBeaver에서 consumer_economy_db에 연결된 상태로 실행

CREATE OR REPLACE VIEW public.vw_monthly_analysis AS

SELECT
    m.month_date,

    -- 소비자심리
    s.ccsi,
    s.spending_csi,
    s.income_csi,
    s.living_csi,

    -- 소매판매
    r.retail_sa_index,
    r.reported_retail_yoy_pct,

    -- 물가
    p.cpi_2020_base,

    -- 금리
    l.household_rate_pct,
    l.mortgage_rate_pct,
    l.credit_rate_pct,

    -- 실업률: 전체 인구, 성별 전체
    u.unemployment_pct

FROM public.calendar_month AS m

INNER JOIN public.consumer_sentiment AS s
    ON m.month_date = s.month_date

INNER JOIN public.retail_sales_index AS r
    ON m.month_date = r.month_date

LEFT JOIN public.consumer_prices AS p
    ON m.month_date = p.month_date

LEFT JOIN public.loan_rates AS l
    ON m.month_date = l.month_date

LEFT JOIN public.unemployment_rates AS u
    ON m.month_date = u.month_date
   AND u.age_group = '계'
   AND u.gender = '계'

WHERE m.month_date BETWEEN DATE '2010-01-01' AND DATE '2026-10-01';
