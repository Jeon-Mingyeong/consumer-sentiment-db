
import os
import argparse

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

from preprocess import (
    KEYS,
    preprocess_sentiment,
    preprocess_retail,
    preprocess_cpi,
    preprocess_loan,
    preprocess_unemployment
)


# 파일별 전처리 함수 연결
PROCESSORS = {
    "consumer_sentiment": preprocess_sentiment,
    "retail_sales_index": preprocess_retail,
    "consumer_prices": preprocess_cpi,
    "loan_rates": preprocess_loan,
    "unemployment_rates": preprocess_unemployment
}


def get_engine():
    load_dotenv()

    url = URL.create(
        "postgresql+psycopg2",
        username=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=os.getenv("DB_NAME")
    )

    return create_engine(url)


def load_table(table_name):
    # 1. 해당 Excel만 전처리
    df = PROCESSORS[table_name]()

    # 2. 기본키 중복 검사
    if df.duplicated(KEYS[table_name]).any():
        raise ValueError("기본키가 중복되었습니다.")

    if df["month_date"].isna().any():
        raise ValueError("날짜에 결측값이 있습니다.")

    # 3. PostgreSQL DATE 타입에 맞춰 변환
    df["month_date"] = df["month_date"].dt.date

    engine = get_engine()

    # 4. 트랜잭션 시작
    with engine.begin() as conn:

        db_name = conn.execute(
            text("SELECT current_database()")
        ).scalar_one()

        if db_name != "consumer_economy_db":
            raise RuntimeError(
                f"잘못된 DB에 연결됨: {db_name}"
            )

        # 5. 기존 데이터 존재 여부 확인
        existing_count = conn.execute(
            text(
                f"SELECT COUNT(*) "
                f"FROM public.{table_name}"
            )
        ).scalar_one()

        if existing_count > 0:
            raise RuntimeError(
                f"{table_name}에 이미 "
                f"{existing_count}행이 있습니다. "
                "중복 적재를 중단합니다."
            )

        # 6. 부모 날짜 테이블에 날짜가 있는지 확인
        calendar_dates = set(
            conn.execute(
                text(
                    "SELECT month_date "
                    "FROM public.calendar_month"
                )
            ).scalars()
        )

        missing_dates = (
            set(df["month_date"]) - calendar_dates
        )

        if missing_dates:
            raise RuntimeError(
                f"calendar_month에 없는 날짜: "
                f"{sorted(missing_dates)[:5]}"
            )

        # 7. 실제 DB INSERT
        df.to_sql(
            name=table_name,
            con=conn,
            schema="public",
            if_exists="append",
            index=False,
            chunksize=200,
            method="multi"
        )

        # 8. 적재 행 수 검증
        saved_count = conn.execute(
            text(
                f"SELECT COUNT(*) "
                f"FROM public.{table_name}"
            )
        ).scalar_one()

        if saved_count != len(df):
            raise RuntimeError(
                "적재 행 수가 일치하지 않습니다."
            )

        print(f"[성공] {table_name}")
        print(f"Excel 행 수: {len(df)}")
        print(f"DB 저장 행 수: {saved_count}")

    engine.dispose()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--table",
        required=True,
        choices=list(PROCESSORS.keys())
    )

    args = parser.parse_args()
    load_table(args.table)
