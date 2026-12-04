from decimal import Decimal

import pandas as pd
from psycopg import sql

from src.config import DECIMAL_COLUMNS, PRIMARY_KEYS
from src.database import get_connection


def convert_value(value, is_decimal=False):
    if pd.isna(value):
        return None

    if is_decimal:
        return Decimal(str(value))

    if isinstance(value, pd.Timestamp):
        return value.to_pydatetime()

    if hasattr(value, "item"):
        return value.item()

    return value


def load_dataframe(cursor, table_name, df):
    if df.empty:
        print(f"[LOAD] {table_name}: No data")
        return

    columns = df.columns.tolist()

    primary_keys = PRIMARY_KEYS[table_name]

    update_columns = [
        column
        for column in columns
        if column not in primary_keys
    ]

    query = sql.SQL(
        """
        INSERT INTO {}.{} ({})
        VALUES ({})
        ON CONFLICT ({})
        DO UPDATE SET {}
        """
    ).format(
        sql.Identifier("staging"),
        sql.Identifier(table_name),
        sql.SQL(", ").join(
            map(sql.Identifier, columns)
        ),
        sql.SQL(", ").join(
            sql.Placeholder()
            for _ in columns
        ),
        sql.SQL(", ").join(
            map(sql.Identifier, primary_keys)
        ),
        sql.SQL(", ").join(
            sql.SQL("{} = EXCLUDED.{}").format(
                sql.Identifier(column),
                sql.Identifier(column),
            )
            for column in update_columns
        ),
    )

    decimal_columns = set(
        DECIMAL_COLUMNS.get(table_name, [])
    )

    batch_size = 5000

    for start in range(0, len(df), batch_size):
        batch = df.iloc[
            start : start + batch_size
        ]

        records = [
            tuple(
                convert_value(
                    value,
                    column in decimal_columns,
                )
                for column, value in zip(columns, row)
            )
            for row in batch.itertuples(
                index=False,
                name=None,
            )
        ]

        cursor.executemany(query, records)

    print(
        f"[LOAD] {table_name}: "
        f"{len(df)} rows processed"
    )


def load_all(datasets):
    with get_connection() as connection:
        with connection.cursor() as cursor:
            for table_name, df in datasets.items():
                load_dataframe(
                    cursor,
                    table_name,
                    df,
                )

    print("[LOAD] All tables committed successfully")