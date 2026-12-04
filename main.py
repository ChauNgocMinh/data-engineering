from time import perf_counter

from src.database import get_connection
from src.data_quality import run_quality_checks
from src.extract import extract_all
from src.load import load_dataframe
from src.logger import setup_logging
from src.transform import transform_all
from src.warehouse import (
    build_data_mart,
    build_warehouse,
    execute_sql_file,
)


def main():
    logger = setup_logging()

    start_time = perf_counter()

    logger.info("=" * 60)
    logger.info("E-COMMERCE DATA PIPELINE STARTED")
    logger.info("=" * 60)

    try:
        # EXTRACT
        logger.info("STEP 1: EXTRACT")

        datasets = extract_all()

        total_source = sum(
            len(df)
            for df in datasets.values()
        )

        logger.info(
            "Extracted records: %s",
            total_source,
        )

        # TRANSFORM
        logger.info("STEP 2: TRANSFORM")

        transformed = transform_all(datasets)

        total_valid = sum(
            len(df)
            for df in transformed.values()
        )

        total_rejected = total_source - total_valid

        logger.info(
            "Valid records: %s",
            total_valid,
        )

        logger.info(
            "Rejected records: %s",
            total_rejected,
        )

        for table_name, df in transformed.items():
            rejected_count = (
                len(datasets[table_name]) - len(df)
            )

            logger.info(
                "%s: valid=%s, rejected=%s",
                table_name,
                len(df),
                rejected_count,
            )

        if total_rejected:
            logger.warning(
                "%s records were rejected",
                total_rejected,
            )

        if total_valid == 0:
            raise ValueError(
                "No valid records to process"
            )

        # DATABASE TRANSACTION
        with get_connection() as connection:
            with connection.cursor() as cursor:
                logger.info(
                    "Database transaction started"
                )

                # INITIALIZE STAGING
                execute_sql_file(
                    cursor,
                    "create_tables.sql",
                )

                # LOAD
                logger.info(
                    "STEP 3: LOAD STAGING"
                )

                for table_name, df in (
                    transformed.items()
                ):
                    load_dataframe(
                        cursor,
                        table_name,
                        df,
                    )

                    logger.info(
                        "Loaded %s: %s records",
                        table_name,
                        len(df),
                    )

                # DATA WAREHOUSE
                logger.info(
                    "STEP 4: BUILD WAREHOUSE"
                )

                build_warehouse(cursor)

                # DATA MART
                logger.info(
                    "STEP 5: BUILD DATA MART"
                )

                build_data_mart(cursor)

                # DATA QUALITY
                logger.info(
                    "STEP 6: DATA QUALITY"
                )

                run_quality_checks(cursor)

        logger.info(
            "Database transaction committed"
        )

    except Exception:
        logger.exception("Pipeline failed")
        raise

    elapsed = perf_counter() - start_time

    logger.info("=" * 60)
    logger.info("PIPELINE COMPLETED SUCCESSFULLY")
    logger.info(
        "Execution time: %.2f seconds",
        elapsed,
    )
    logger.info("=" * 60)


if __name__ == "__main__":
    main()