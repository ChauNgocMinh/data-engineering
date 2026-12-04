CREATE SCHEMA IF NOT EXISTS mart;


CREATE OR REPLACE VIEW mart.monthly_sales AS
SELECT
    DATE_TRUNC('month', date_id)::DATE AS sales_month,

    COUNT(*) AS total_orders,
    COUNT(DISTINCT customer_id) AS total_customer_records,

    SUM(total_items) AS total_items,
    SUM(product_value) AS product_sales,
    SUM(freight_value) AS total_freight,
    SUM(payment_value) AS total_recorded_payments,

    ROUND(AVG(product_value), 2)
        AS average_order_value

FROM warehouse.fact_orders

WHERE order_status = 'delivered'

GROUP BY DATE_TRUNC('month', date_id)::DATE;

CREATE OR REPLACE VIEW mart.top_products AS
SELECT
    p.product_id,
    p.category_name,
    p.category_name_english,

    COUNT(*) AS total_items_sold,
    COUNT(DISTINCT f.order_id) AS total_orders,
    SUM(f.price) AS product_sales,

    DENSE_RANK() OVER (
        ORDER BY SUM(f.price) DESC
    ) AS sales_rank

FROM warehouse.fact_sales AS f

JOIN warehouse.dim_product AS p
    ON f.product_id = p.product_id

WHERE f.order_status = 'delivered'

GROUP BY
    p.product_id,
    p.category_name,
    p.category_name_english;

    CREATE OR REPLACE VIEW mart.category_sales AS
SELECT
    COALESCE(
        p.category_name_english,
        p.category_name,
        'Unknown'
    ) AS category,

    COUNT(*) AS total_items_sold,

    COUNT(DISTINCT f.order_id)
        AS total_orders,

    SUM(f.price) AS product_sales,

    ROUND(
        SUM(f.price) * 100.0
        / NULLIF(SUM(SUM(f.price)) OVER (), 0),
        2
    ) AS sales_percentage

FROM warehouse.fact_sales AS f

JOIN warehouse.dim_product AS p
    ON f.product_id = p.product_id

WHERE f.order_status = 'delivered'

GROUP BY
    COALESCE(
        p.category_name_english,
        p.category_name,
        'Unknown'
    );

    CREATE OR REPLACE VIEW mart.customer_statistics AS
SELECT
    c.customer_unique_id,

    COUNT(*) AS total_orders,
    SUM(f.total_items) AS total_items,
    SUM(f.product_value) AS total_product_value,

    SUM(f.payment_value)
        AS total_recorded_payments,

    MIN(f.date_id) AS first_order_date,
    MAX(f.date_id) AS last_order_date,

    CASE
        WHEN COUNT(*) > 1 THEN 'Returning'
        ELSE 'New'
    END AS customer_type

FROM warehouse.fact_orders AS f

JOIN warehouse.dim_customer AS c
    ON f.customer_id = c.customer_id

WHERE f.order_status = 'delivered'

GROUP BY c.customer_unique_id;

CREATE OR REPLACE VIEW mart.delivery_performance AS
SELECT
    DATE_TRUNC('month', date_id)::DATE
        AS order_month,

    COUNT(*) AS evaluated_orders,

    COUNT(*) FILTER (
        WHERE delivered_at::DATE
            <= estimated_delivery_at::DATE
    ) AS on_time_orders,

    COUNT(*) FILTER (
        WHERE delivered_at::DATE
            > estimated_delivery_at::DATE
    ) AS late_orders,

    ROUND(
        COUNT(*) FILTER (
            WHERE delivered_at::DATE
                > estimated_delivery_at::DATE
        ) * 100.0
        / NULLIF(COUNT(*), 0),
        2
    ) AS late_delivery_rate,

    ROUND(
        AVG(
            delivered_at::DATE
            - purchase_timestamp::DATE
        ),
        2
    ) AS average_delivery_days

FROM warehouse.fact_orders

WHERE order_status = 'delivered'
    AND delivered_at IS NOT NULL
    AND estimated_delivery_at IS NOT NULL

GROUP BY DATE_TRUNC('month', date_id)::DATE;