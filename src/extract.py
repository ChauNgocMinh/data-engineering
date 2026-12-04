import pandas as pd

from src.config import DATASETS, RAW_DIR, REQUIRED_COLUMNS


def extract_csv(table_name, file_name):
    file_path = RAW_DIR / file_name

    if not file_path.exists():
        raise FileNotFoundError(
            f"File not found: {file_path}"
        )

    df = pd.read_csv(file_path, dtype="string")

    required_columns = set(REQUIRED_COLUMNS[table_name])
    actual_columns = set(df.columns)

    missing_columns = required_columns - actual_columns

    if missing_columns:
        raise ValueError(
            f"{table_name}: Missing columns {missing_columns}"
        )

    df = df[REQUIRED_COLUMNS[table_name]].copy()

    print(f"[EXTRACT] {table_name}: {len(df)} rows")

    return df


def extract_all():
    datasets = {}

    for table_name, file_name in DATASETS.items():
        datasets[table_name] = extract_csv(
            table_name,
            file_name,
        )

    return datasets


if __name__ == "__main__":
    extract_all()