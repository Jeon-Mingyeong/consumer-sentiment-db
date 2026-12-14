"""2026-12-14 | Consumer sentiment: incremental predictive value.

Run (from repository root):
    python -m pip install statsmodels
    python scripts/regression_analysis.py

The last 24 monthly observations are held out for evaluation. Every
predictor uses information dated at or before t-1 for target month t.
These are observational associations, not causal estimates.
"""
import numpy as np
import pandas as pd
import statsmodels.api as sm
from sqlalchemy import text
from load_db import get_engine


TARGET = "retail_mom_pct"
BASE_FEATURES = [
    "retail_mom_lag1",
    "cpi_yoy_lag1",
    "loan_rate_lag1",
    "unemployment_lag1",
]
SENTIMENT_FEATURE = "ccsi_change_lag1"
TEST_MONTHS = 24


def read_monthly_view():
    engine = get_engine()
    try:
        with engine.connect() as conn:
            name = conn.execute(text("SELECT current_database()")).scalar_one()
            if name != "consumer_economy_db":
                raise RuntimeError(f"Unexpected DB: {name}")
            df = pd.read_sql(
                text("SELECT * FROM public.vw_monthly_analysis ORDER BY month_date"),
                conn,
                parse_dates=["month_date"],
            )
    finally:
        engine.dispose()

    df = df.sort_values("month_date").reset_index(drop=True)
    assert len(df) == 202, f"Expected 202 months; got {len(df)}"
    assert df["month_date"].is_unique, "Duplicate months"
    assert df["month_date"].equals(
        pd.Series(pd.date_range("2010-01-01", "2026-10-01", freq="MS"), name="month_date")
    ), "Month sequence differs from expected"

    for col in df.columns.drop("month_date"):
        df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


def make_features(df):
    x = df.copy()

    # The target is the seasonally adjusted retail index's monthly growth (%).
    # Do not confuse this with 'reported_retail_yoy_pct', which is
    # a distinct figure supplied by the original source.
    x[TARGET] = x["retail_sa_index"].pct_change(fill_method=None) * 100
    x["ccsi_change"] = x["ccsi"].diff()

    # CPI YoY avoids comparing index level (long-run trend) to monthly retail growth.
    x["cpi_yoy"] = x["cpi_2020_base"].pct_change(periods=12, fill_method=None) * 100

    # Lag every predictor one month to avoid contemporaneous future information.
    x["retail_mom_lag1"] = x[TARGET].shift(1)
    x["cpi_yoy_lag1"] = x["cpi_yoy"].shift(1)
    x["loan_rate_lag1"] = x["household_rate_pct"].shift(1)
    x["unemployment_lag1"] = x["unemployment_pct"].shift(1)
    x[SENTIMENT_FEATURE] = x["ccsi_change"].shift(1)

    needed = ["month_date", TARGET] + BASE_FEATURES + [SENTIMENT_FEATURE]
    complete = x[needed].dropna().reset_index(drop=True)

    if len(complete) <= TEST_MONTHS + len(BASE_FEATURES) + 3:
        raise ValueError("Insufficient complete monthly observations")
    return complete


def fit_and_evaluate(train, test, features):
    # Constant term is the intercept. The two models use the SAME rows.
    x_train = sm.add_constant(train[features], has_constant="add")
    x_test = sm.add_constant(test[features], has_constant="add")
    y_train = train[TARGET]

    # HAC/Newey-West standard errors account for some serial correlation
    # in the TRAINING regression; they do not fix model misspecification.
    model = sm.OLS(y_train, x_train).fit(
        cov_type="HAC", cov_kwds={"maxlags": 3}
    )
    predictions = model.predict(x_test)
    errors = test[TARGET].to_numpy() - predictions.to_numpy()

    mae = float(np.mean(np.abs(errors)))
    rmse = float(np.sqrt(np.mean(errors**2)))
    return model, {"MAE": mae, "RMSE": rmse}, predictions


def main():
    clean = make_features(read_monthly_view())

    # Chronological split; never randomize time series.
    train = clean.iloc[:-TEST_MONTHS].copy()
    test = clean.iloc[-TEST_MONTHS:].copy()

    basic_model, basic_score, _ = fit_and_evaluate(train, test, BASE_FEATURES)
    plus_model, plus_score, plus_prediction = fit_and_evaluate(
        train, test, BASE_FEATURES + [SENTIMENT_FEATURE]
    )

    print("\n[Dataset]")
    print("Complete months:", len(clean))
    print("Train:", len(train), train["month_date"].min().date(),
          "~", train["month_date"].max().date())
    print("Test:", len(test), test["month_date"].min().date(),
          "~", test["month_date"].max().date())

    summary = pd.DataFrame([
        {"model": "A: macro + retail history", **basic_score},
        {"model": "B: A + lagged CCSI change", **plus_score},
    ])
    print("\n[Last 24 months: one-step-ahead evaluation]")
    print(summary.round(4).to_string(index=False))
    print("Lower MAE/RMSE means smaller prediction error.")
    print("MAE improvement (A-B):", round(basic_score["MAE"] - plus_score["MAE"], 4))
    print("RMSE improvement (A-B):", round(basic_score["RMSE"] - plus_score["RMSE"], 4))

    term = SENTIMENT_FEATURE
    print("\n[Training regression: sentiment coefficient in model B]")
    print("Coefficient:", round(float(plus_model.params[term]), 4))
    print("HAC p-value:", round(float(plus_model.pvalues[term]), 4))
    print("Train R-squared A:", round(float(basic_model.rsquared), 4))
    print("Train R-squared B:", round(float(plus_model.rsquared), 4))

    print("\n[Last 5 test months: actual and predicted retail monthly growth (%)]")
    comparison = test[["month_date", TARGET]].copy()
    comparison["predicted_with_ccsi"] = plus_prediction.to_numpy()
    print(comparison.tail(5).round(3).to_string(index=False))

    print("\nNOTE: A lower test error provides exploratory evidence of")
    print("incremental one-step predictive usefulness, not causality.")


if __name__ == "__main__":
    main()
