from src.config import SQL_DIR
from src.database import get_connection


def execute_sql_file(cursor, file_name):
    file_path = SQL_DIR / file_name

    if not file_path.exists():
        raise FileNotFoundError(
            f"SQL file not found: {file_path}"
        )

    query = file_path.read_text(encoding="utf-8")

    cursor.execute(query)


def build_warehouse(cursor):
    execute_sql_file(
        cursor,
        "data_warehouse.sql",
    )

    print("[WAREHOUSE] Build completed")


def build_data_mart(cursor):
    execute_sql_file(
        cursor,
        "data_mart.sql",
    )

    print("[DATA MART] Build completed")


if __name__ == "__main__":
    with get_connection() as connection:
        with connection.cursor() as cursor:
            build_warehouse(cursor)