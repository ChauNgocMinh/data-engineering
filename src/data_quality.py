import logging

logger = logging.getLogger(__name__)


class DataQualityError(Exception):
    pass


def check_equal(name, expected, actual):
    if expected != actual:
        raise DataQualityError(
            f"{name}: expected={expected}, "
            f"actual={actual}"
        )

    logger.info(
        "[PASS] %s: %s",
        name,
        actual,
    )


def get_scalar(cursor, query):
    cursor.execute(query)

    return cursor.fetchone()[0]


def check_row_counts(cursor):
    checks = [
        (
            "Customer count",
            "staging.customers",
            "warehouse.dim_customer",
        ),
        (
            "Product count",
            "staging.products",
            "warehouse.dim_product",
        ),
        (
            "Order count",
            "staging.orders",
            "warehouse.fact_orders",
        ),
        (
            "Order item count",
            "staging.order_items",
            "warehouse.fact_sales",
        ),
    ]

    for name, source, target in checks:
        expected = get_scalar(
            cursor,
            f"SELECT COUNT(*) FROM {source}",
        )

        actual = get_scalar(
            cursor,
            f"SELECT COUNT(*) FROM {target}",
        )

        check_equal(name, expected, actual)


def check_sales_amount(cursor):
    source_total = get_scalar(
        cursor,
        """
        SELECT COALESCE(SUM(price), 0)
        FROM staging.order_items
        """,
    )

    warehouse_total = get_scalar(
        cursor,
        """
        SELECT COALESCE(SUM(price), 0)
        FROM warehouse.fact_sales
        """,
    )

    order_total = get_scalar(
        cursor,
        """
        SELECT COALESCE(SUM(product_value), 0)
        FROM warehouse.fact_orders
        """,
    )

    check_equal(
        "Fact sales amount",
        source_total,
        warehouse_total,
    )

    check_equal(
        "Fact orders amount",
        source_total,
        order_total,
    )


def check_payment_amount(cursor):
    expected = get_scalar(
        cursor,
        """
        SELECT COALESCE(SUM(payment_value), 0)
        FROM staging.order_payments
        """,
    )

    actual = get_scalar(
        cursor,
        """
        SELECT COALESCE(SUM(payment_value), 0)
        FROM warehouse.fact_orders
        """,
    )

    check_equal(
        "Total payment amount",
        expected,
        actual,
    )


def check_freight_amount(cursor):
    expected = get_scalar(
        cursor,
        """
        SELECT COALESCE(SUM(freight_value), 0)
        FROM staging.order_items
        """,
    )

    actual = get_scalar(
        cursor,
        """
        SELECT COALESCE(SUM(freight_value), 0)
        FROM warehouse.fact_orders
        """,
    )

    check_equal(
        "Total freight amount",
        expected,
        actual,
    )


def check_order_grain(cursor):
    duplicates = get_scalar(
        cursor,
        """
        SELECT COUNT(*)
        FROM (
            SELECT order_id
            FROM warehouse.fact_orders
            GROUP BY order_id
            HAVING COUNT(*) > 1
        ) AS duplicate_orders
        """,
    )

    check_equal(
        "Duplicate order keys",
        0,
        duplicates,
    )


def check_delivery_dates(cursor):
    invalid_dates = get_scalar(
        cursor,
        """
        SELECT COUNT(*)
        FROM warehouse.fact_orders
        WHERE delivered_at IS NOT NULL
            AND delivered_at < purchase_timestamp
        """,
    )

    if invalid_dates:
        logger.warning(
            "%s orders have delivery dates "
            "earlier than purchase dates",
            invalid_dates,
        )

    else:
        logger.info(
            "[PASS] Delivery date validation"
        )


def check_monthly_sales(cursor):
    expected = get_scalar(
        cursor,
        """
        SELECT COALESCE(SUM(product_value), 0)
        FROM warehouse.fact_orders
        WHERE order_status = 'delivered'
        """,
    )

    actual = get_scalar(
        cursor,
        """
        SELECT COALESCE(SUM(product_sales), 0)
        FROM mart.monthly_sales
        """,
    )

    check_equal(
        "Monthly sales reconciliation",
        expected,
        actual,
    )


def check_delivery_report(cursor):
    invalid_rows = get_scalar(
        cursor,
        """
        SELECT COUNT(*)
        FROM mart.delivery_performance
        WHERE evaluated_orders
            <> on_time_orders + late_orders
        """,
    )

    check_equal(
        "Delivery report reconciliation",
        0,
        invalid_rows,
    )


def run_quality_checks(cursor):
    logger.info("Starting data quality checks")

    check_row_counts(cursor)
    check_sales_amount(cursor)
    check_payment_amount(cursor)
    check_freight_amount(cursor)
    check_order_grain(cursor)
    check_delivery_dates(cursor)
    check_monthly_sales(cursor)
    check_delivery_report(cursor)

    logger.info(
        "All blocking data quality checks passed"
    )