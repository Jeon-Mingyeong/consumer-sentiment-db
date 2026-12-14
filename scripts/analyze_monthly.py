"""2026-12-14: 월별 경제통계 VIEW에서 데이터를 읽고 0~6개월 선행 상관을 탐색한다.

실행: python scripts/analyze_monthly.py
선행 lag k: 월 t의 소매판매 전월대비 변화와 월 t-k의 CCSI 변화량 비교.
이 코드는 인과관계를 검증하지 않는다.
"""
import pandas as pd
from sqlalchemy import text
from load_db import get_engine


def main():
    engine = get_engine()
    try:
        with engine.connect() as conn:
            database = conn.execute(text("SELECT current_database()")).scalar_one()
            if database != "consumer_economy_db":
                raise RuntimeError(f"Unexpected database: {database}")
            df = pd.read_sql(
                text("SELECT * FROM public.vw_monthly_analysis ORDER BY month_date"),
                conn,
                parse_dates=["month_date"],
            )
    finally:
        engine.dispose()

    df = df.sort_values("month_date").reset_index(drop=True)
    for col in df.columns.drop("month_date"):
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # 월별 연속성과 기본키 검증
    assert len(df) == 202, f"Expected 202 months, got {len(df)}"
    assert df["month_date"].is_unique, "Duplicate month detected"
    expected = pd.date_range("2010-01-01", "2026-10-01", freq="MS")
    assert (df["month_date"] == expected).all(), "Missing or out-of-order months"

    # CCSI는 지수 포인트 변화, 소매판매는 증감률(%)로 비교
    df["ccsi_change"] = df["ccsi"].diff()
    df["retail_mom_pct"] = df["retail_sa_index"].pct_change(fill_method=None) * 100

    results = []
    for lag in range(7):
        # lag > 0: 앞선 월의 소비심리 변화가 현재 소매판매에 대응
        shifted_ccsi = df["ccsi_change"].shift(lag)
        valid_pairs = shifted_ccsi.notna() & df["retail_mom_pct"].notna()
        corr = shifted_ccsi.corr(df["retail_mom_pct"])
        results.append({
            "lag_months": lag,
            "valid_months": int(valid_pairs.sum()),
            "correlation": corr,
        })

    correlations = pd.DataFrame(results)
    print("\n[Data checks]")
    print("Rows:", len(df), "| Unique months:", df["month_date"].nunique())
    print("First:", df["month_date"].min().date(), "| Last:", df["month_date"].max().date())
    print("Missing CCSI:", df["ccsi"].isna().sum())
    print("Missing retail index:", df["retail_sa_index"].isna().sum())
    print("\n[Changes, first 10 months]")
    print(df[["month_date", "ccsi_change", "retail_mom_pct"]].head(10))
    print("\n[CCSI leads retail sales: exploratory correlations]")
    print(correlations.round(3).to_string(index=False))

    valid = correlations.dropna(subset=["correlation"])
    if valid.empty:
        print("No usable correlations; check missing values.")
    else:
        best = valid.loc[valid["correlation"].abs().idxmax()]
        print(
            f"Highest absolute correlation: lag={int(best['lag_months'])} months, "
            f"r={best['correlation']:.3f}, n={int(best['valid_months'])}"
        )
        print("Interpretation: correlation is exploratory, not evidence of causation.")


if __name__ == "__main__":
    main()
