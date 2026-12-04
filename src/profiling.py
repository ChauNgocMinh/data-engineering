import pandas as pd

from src.config import DATASETS, PRIMARY_KEYS, RAW_DIR


def profile_dataset(table_name, file_name):
    file_path = RAW_DIR / file_name
    df = pd.read_csv(file_path, dtype="string")

    print("\n" + "=" * 60)
    print(f"Dataset: {table_name}")
    print("=" * 60)

    print(f"Rows: {df.shape[0]}")
    print(f"Columns: {df.shape[1]}")

    print("\nFirst 5 rows:")
    print(df.head())

    print("\nColumn names:")
    print(df.columns.tolist())

    print("\nMissing values:")
    print(df.isna().sum())

    print("\nDuplicate rows:")
    print(df.duplicated().sum())

    print("\nDuplicate primary keys:")
    print(
        df.duplicated(
            subset=PRIMARY_KEYS[table_name]
        ).sum()
    )


def run_profiling():
    for table_name, file_name in DATASETS.items():
        profile_dataset(table_name, file_name)


if __name__ == "__main__":
    run_profiling()