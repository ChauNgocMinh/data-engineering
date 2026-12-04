import os

import psycopg
from dotenv import load_dotenv

from src.config import BASE_DIR

load_dotenv(".env")

# print("ENV PATH:", BASE_DIR / ".env")
# print("HOST:", os.getenv("DB_HOST"))
# print("PORT:", os.getenv("DB_PORT"))
# print("DATABASE:", os.getenv("DB_NAME"))
# print("USER:", os.getenv("DB_USER"))
# print("PASSWORD:", repr(os.getenv("DB_PASSWORD")))

def get_connection():
    return psycopg.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
    )


if __name__ == "__main__":
    with get_connection() as connection:
        with connection.cursor() as cursor:
            cursor.execute("SELECT current_database()")

            result = cursor.fetchone()

            print(
                f"Connected to database: {result[0]}"
            )