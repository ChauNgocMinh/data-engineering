import numpy as np
import pandas as pd

from src.config import (
    DATE_COLUMNS,
    DECIMAL_COLUMNS,
    FOREIGN_KEYS,
    INTEGER_COLUMNS,
    NOT_NULL_COLUMNS,
    PRIMARY_KEYS,
    PROCESSED_DIR,
    REJECTED_DIR,
)


def normalize_columns(df):
    df = df.copy()

    df.columns = df.columns.str.strip().str.lower()

    df = df.rename(
        columns={
            "product_name_lenght": "product_name_length",
            "product_description_lenght": (
                "product_description_length"
            ),
        }
    )

    return df


def normalize_strings(df):
    df = df.copy()

    for column in df.select_dtypes(
        include=["object", "string"]
    ).columns:
        df[column] = (
            df[column]
            .astype("string")
            .str.strip()
            .replace("", pd.NA)
        )

    return df


def transform_dataset(table_name, source_df):
    df = normalize_columns(source_df)
    df = normalize_strings(df)

    df = df.reset_index(drop=True)
    original = df.copy()

    errors = pd.Series(
        "",
        index=df.index,
        dtype="string",
    )

    def add_error(mask, reason):
        mask = mask.fillna(False)

        errors.loc[mask] = (
            errors.loc[mask] + reason + "; "
        )

    duplicate_rows = df.duplicated(keep="first")

    add_error(
        duplicate_rows,
        "Duplicate row",
    )

    for column in DATE_COLUMNS.get(table_name, []):
        converted = pd.to_datetime(
            df[column],
            errors="coerce",
        )

        invalid = (
            df[column].notna()
            & converted.isna()
        )

        add_error(
            invalid,
            f"Invalid date: {column}",
        )

        df[column] = converted

    integer_columns = INTEGER_COLUMNS.get(table_name, [])

    numeric_columns = (
        integer_columns
        + DECIMAL_COLUMNS.get(table_name, [])
    )

    for column in numeric_columns:
        converted = pd.to_numeric(
            df[column],
            errors="coerce",
        )

        invalid = (
            df[column].notna()
            & converted.isna()
        )

        non_finite = converted.isin(
            [np.inf, -np.inf]
        )

        negative = converted < 0

        add_error(
            invalid | non_finite | negative,
            f"Invalid number: {column}",
        )

        converted = converted.mask(non_finite)

        if column in integer_columns:
            fractional = (
                converted.notna()
                & (converted % 1 != 0)
            )

            overflow = (
                (converted > 2147483647)
                | (converted < -2147483648)
            )

            add_error(
                fractional | overflow,
                f"Invalid integer: {column}",
            )

            converted = converted.mask(
                fractional | overflow
            )

            converted = converted.astype("Int64")

        df[column] = converted

    required = (
        PRIMARY_KEYS[table_name]
        + NOT_NULL_COLUMNS.get(table_name, [])
    )

    for column in required:
        add_error(
            df[column].isna(),
            f"Missing required value: {column}",
        )

    candidates = df.loc[~duplicate_rows]

    conflicting_keys = candidates.duplicated(
        subset=PRIMARY_KEYS[table_name],
        keep=False,
    )

    conflict_mask = pd.Series(
        False,
        index=df.index,
    )

    conflict_mask.loc[candidates.index] = (
        conflicting_keys
    )

    add_error(
        conflict_mask,
        "Conflicting primary key",
    )

    invalid_rows = errors.ne("")

    valid_df = df.loc[~invalid_rows].copy()

    rejected_df = original.loc[invalid_rows].copy()

    rejected_df["reject_reason"] = (
        errors.loc[invalid_rows]
    )

    return valid_df, rejected_df


def transform_all(datasets):
    PROCESSED_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    REJECTED_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    transformed = {}

    for table_name, source_df in datasets.items():
        valid_df, rejected_df = transform_dataset(
            table_name,
            source_df,
        )

        for column, parent_table, parent_column in (
            FOREIGN_KEYS.get(table_name, [])
        ):
            parent_values = transformed[
                parent_table
            ][parent_column]

            invalid_fk = ~valid_df[column].isin(
                parent_values
            )

            invalid_records = valid_df.loc[
                invalid_fk
            ].copy()

            invalid_records["reject_reason"] = (
                f"Invalid foreign key: {column}"
            )

            rejected_df = pd.concat(
                [rejected_df, invalid_records],
                ignore_index=True,
            )

            valid_df = valid_df.loc[
                ~invalid_fk
            ].copy()

        valid_df.to_csv(
            PROCESSED_DIR / f"{table_name}.csv",
            index=False,
        )

        rejected_df.to_csv(
            REJECTED_DIR / f"{table_name}.csv",
            index=False,
        )

        transformed[table_name] = valid_df

        assert len(source_df) == (
            len(valid_df) + len(rejected_df)
        )

        print(
            f"[TRANSFORM] {table_name}: "
            f"{len(valid_df)} valid, "
            f"{len(rejected_df)} rejected"
        )

    return transformed


if __name__ == "__main__":
    from src.extract import extract_all

    transform_all(extract_all())