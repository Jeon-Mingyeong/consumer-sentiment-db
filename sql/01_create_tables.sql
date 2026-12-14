
-- ==========================================
-- 소비심리와 실제 소비 분석 프로젝트
-- STEP 1. 데이터베이스 테이블 생성
-- ==========================================

-- 1. 월별 기준 테이블
CREATE TABLE calendar_month (
    month_date DATE PRIMARY KEY,
    year_no SMALLINT NOT NULL,
    month_no SMALLINT NOT NULL
);


-- 2. 소비자동향조사
CREATE TABLE consumer_sentiment (
    month_date DATE PRIMARY KEY
        REFERENCES calendar_month(month_date),

    ccsi NUMERIC(6,2),
    spending_csi NUMERIC(6,2),
    income_csi NUMERIC(6,2),
    living_csi NUMERIC(6,2)
);


-- 3. 소매판매액지수
CREATE TABLE retail_sales_index (
    month_date DATE PRIMARY KEY
        REFERENCES calendar_month(month_date),

    retail_sa_index NUMERIC(9,3),
    reported_retail_yoy_pct NUMERIC(8,3)
);


-- 4. 소비자물가지수
CREATE TABLE consumer_prices (
    month_date DATE PRIMARY KEY
        REFERENCES calendar_month(month_date),

    cpi_2020_base NUMERIC(9,3)
);


-- 5. 예금은행 가계대출금리
CREATE TABLE loan_rates (
    month_date DATE PRIMARY KEY
        REFERENCES calendar_month(month_date),

    household_rate_pct NUMERIC(7,3),
    mortgage_rate_pct NUMERIC(7,3),
    credit_rate_pct NUMERIC(7,3)
);


-- 6. 성별 및 연령별 실업률
CREATE TABLE unemployment_rates (
    month_date DATE NOT NULL
        REFERENCES calendar_month(month_date),

    age_group VARCHAR(30) NOT NULL,
    gender VARCHAR(10) NOT NULL,
    unemployment_pct NUMERIC(7,2),

    PRIMARY KEY (
        month_date,
        age_group,
        gender
    )
);
