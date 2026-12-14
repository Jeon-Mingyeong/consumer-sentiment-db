
from pathlib import Path
from io import BytesIO
from zipfile import ZipFile
import re
import pandas as pd

# 프로젝트의 data 폴더 위치
DATA_DIR = Path(__file__).resolve().parents[1] / "data"

FILES = {
    "consumer_sentiment":
        "소비자동향조사(전국, 월, 2008.9~)_14094856.xlsx",
    "retail_sales_index":
        "소매판매액지수.xlsx",
    "consumer_prices":
        "소비자물가지수_2020100__20261214095707.xlsx",
    "loan_rates":
        "예금은행 가계대출금리.xlsx",
    "unemployment_rates":
        "성_연령별_실업률_20261214101839.xlsx",
}


# 1. 날짜를 월의 1일로 통일
def parse_month(col):
    parts = col.astype("string").str.extract(
        r"^\s*(\d{4})[./-](\d{1,2})(?!\d)"
    )

    return pd.to_datetime(
        parts[0] + "-" + parts[1].str.zfill(2) + "-01",
        format="%Y-%m-%d",
        errors="coerce"
    )


# 2. 숫자 자료형으로 변환
def numeric(col):
    cleaned = (
        col.astype("string")
        .str.strip()
        .str.replace(",", "", regex=False)
        .replace({"-": pd.NA, "": pd.NA})
    )

    return pd.to_numeric(cleaned, errors="coerce")


# 3. 한국은행 Excel 스타일 오류 대응
def read_sentiment_excel(path):
    corrected = BytesIO()

    with ZipFile(path, "r") as source, \
         ZipFile(corrected, "w") as target:

        for info in source.infolist():
            data = source.read(info.filename)

            if info.filename == "xl/styles.xml":
                data = re.sub(
                    rb'(<xf)\s+count="\d+"',
                    rb'\1',
                    data
                )

            target.writestr(info, data)

    corrected.seek(0)

    return pd.read_excel(
        corrected,
        sheet_name="데이터",
        header=None,
        dtype=str
    )


# 4. 소비자동향조사
def preprocess_sentiment():
    raw = read_sentiment_excel(
        DATA_DIR / FILES["consumer_sentiment"]
    )

    df = raw.iloc[7:, [0, 67, 45, 23, 1]].copy()

    df.columns = [
        "month_date",
        "ccsi",
        "spending_csi",
        "income_csi",
        "living_csi"
    ]

    df["month_date"] = parse_month(df["month_date"])

    df = df.dropna(
        subset=["month_date"]
    ).reset_index(drop=True)

    for col in df.columns.drop("month_date"):
        df[col] = numeric(df[col])

    return df


# 5. 소매판매액지수
def preprocess_retail():
    raw = pd.read_excel(
        DATA_DIR / FILES["retail_sales_index"],
        sheet_name="Sheet1",
        header=None,
        skiprows=7,
        dtype=str
    )

    df = raw.iloc[:, :3].copy()

    df.columns = [
        "month_date",
        "retail_sa_index",
        "reported_retail_yoy_pct"
    ]

    df["month_date"] = parse_month(df["month_date"])

    df = df.dropna(
        subset=["month_date"]
    ).reset_index(drop=True)

    for col in df.columns.drop("month_date"):
        df[col] = numeric(df[col])

    return df


# 6. 소비자물가지수
def preprocess_cpi():
    raw = pd.read_excel(
        DATA_DIR / FILES["consumer_prices"],
        sheet_name="데이터",
        dtype=str
    )

    df = raw.iloc[:, :2].copy()
    df.columns = ["month_date", "cpi_2020_base"]

    df["month_date"] = parse_month(df["month_date"])

    df = df.dropna(
        subset=["month_date"]
    ).reset_index(drop=True)

    df["cpi_2020_base"] = numeric(
        df["cpi_2020_base"]
    )

    return df


# 7. 예금은행 가계대출금리
def preprocess_loan():
    raw = pd.read_excel(
        DATA_DIR / FILES["loan_rates"],
        sheet_name="Sheet1",
        header=None,
        skiprows=7,
        dtype=str
    )

    df = raw.iloc[:, :4].copy()

    df.columns = [
        "month_date",
        "household_rate_pct",
        "mortgage_rate_pct",
        "credit_rate_pct"
    ]

    df["month_date"] = parse_month(df["month_date"])

    df = df.dropna(
        subset=["month_date"]
    ).reset_index(drop=True)

    for col in df.columns.drop("month_date"):
        df[col] = numeric(df[col])

    return df


# 8. 성·연령별 실업률
def preprocess_unemployment():
    raw = pd.read_excel(
        DATA_DIR / FILES["unemployment_rates"],
        sheet_name="데이터",
        header=None,
        dtype=str
    )

    # 3행부터 실제 날짜
    months = parse_month(
        raw.iloc[2:, 0]
    ).reset_index(drop=True)

    fragments = []

    # 1열은 날짜, 나머지는 연령×성별
    for j in range(1, raw.shape[1]):
        part = pd.DataFrame({
            "month_date": months,
            "age_group": str(raw.iat[0, j]).strip(),
            "gender": str(raw.iat[1, j]).strip(),
            "unemployment_pct": numeric(
                raw.iloc[2:, j].reset_index(drop=True)
            )
        })

        fragments.append(part)

    df = pd.concat(
        fragments, ignore_index=True
    )

    return df.dropna(
        subset=["month_date"]
    ).reset_index(drop=True)


# 9. 각 테이블의 기본키
KEYS = {
    "consumer_sentiment": ["month_date"],
    "retail_sales_index": ["month_date"],
    "consumer_prices": ["month_date"],
    "loan_rates": ["month_date"],
    "unemployment_rates": [
        "month_date", "age_group", "gender"
    ]
}


# 10. 전체 전처리 및 검증
def build_tables():
    tables = {
        "consumer_sentiment": preprocess_sentiment(),
        "retail_sales_index": preprocess_retail(),
        "consumer_prices": preprocess_cpi(),
        "loan_rates": preprocess_loan(),
        "unemployment_rates": preprocess_unemployment()
    }

    for name, df in tables.items():
        assert df["month_date"].notna().all(), (
            f"{name}: 날짜 결측 발생"
        )

        assert not df.duplicated(
            subset=KEYS[name]
        ).any(), f"{name}: 기본키 중복 발생"

        assert (df["month_date"].dt.day == 1).all()

        print(f"\n[{name}]")
        print("행, 열:", df.shape)
        print(
            "기간:",
            df["month_date"].min(),
            "~",
            df["month_date"].max()
        )
        print("결측값:")
        print(df.isna().sum())
        print(df.head(3))

    return tables


if __name__ == "__main__":
    build_tables()

