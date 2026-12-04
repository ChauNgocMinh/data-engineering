CREATE SCHEMA IF NOT EXISTS warehouse;


CREATE TABLE IF NOT EXISTS warehouse.dim_customer (
    customer_id VARCHAR(50) PRIMARY KEY,
    customer_unique_id VARCHAR(50) NOT NULL,
    customer_city VARCHAR(100),
    customer_state VARCHAR(10)
);


CREATE TABLE IF NOT EXISTS warehouse.dim_product (
    product_id VARCHAR(50) PRIMARY KEY,
    category_name VARCHAR(100),
    category_name_english VARCHAR(100),
    product_weight_g NUMERIC
);


CREATE TABLE IF NOT EXISTS warehouse.dim_date (
    date_id DATE PRIMARY KEY,
    year INTEGER NOT NULL,
    quarter INTEGER NOT NULL,
    month INTEGER NOT NULL,
    day INTEGER NOT NULL,
    day_of_week INTEGER NOT NULL,
    is_weekend BOOLEAN NOT NULL
);

CREATE TABLE IF NOT EXISTS warehouse.fact_sales (
    order_id VARCHAR(50) NOT NULL,
    order_item_id INTEGER NOT NULL,

    customer_id VARCHAR(50) NOT NULL,
    product_id VARCHAR(50) NOT NULL,
    date_id DATE NOT NULL,

    order_status VARCHAR(30) NOT NULL,

    price NUMERIC NOT NULL CHECK (price >= 0),
    freight_value NUMERIC NOT NULL
        CHECK (freight_value >= 0),

    PRIMARY KEY (order_id, order_item_id),

    FOREIGN KEY (customer_id)
        REFERENCES warehouse.dim_customer(customer_id),

    FOREIGN KEY (product_id)
        REFERENCES warehouse.dim_product(product_id),

    FOREIGN KEY (date_id)
        REFERENCES warehouse.dim_date(date_id)
);


CREATE TABLE IF NOT EXISTS warehouse.fact_orders (
    order_id VARCHAR(50) PRIMARY KEY,

    customer_id VARCHAR(50) NOT NULL,
    date_id DATE NOT NULL,

    order_status VARCHAR(30) NOT NULL,

    total_items BIGINT NOT NULL,
    product_value NUMERIC NOT NULL,
    freight_value NUMERIC NOT NULL,
    payment_value NUMERIC NOT NULL,

    purchase_timestamp TIMESTAMP NOT NULL,
    delivered_at TIMESTAMP,
    estimated_delivery_at TIMESTAMP,

    FOREIGN KEY (customer_id)
        REFERENCES warehouse.dim_customer(customer_id),

    FOREIGN KEY (date_id)
        REFERENCES warehouse.dim_date(date_id)
);


CREATE INDEX IF NOT EXISTS idx_fact_sales_date
    ON warehouse.fact_sales(date_id);

CREATE INDEX IF NOT EXISTS idx_fact_sales_product
    ON warehouse.fact_sales(product_id);

CREATE INDEX IF NOT EXISTS idx_fact_orders_customer
    ON warehouse.fact_orders(customer_id);

CREATE INDEX IF NOT EXISTS idx_fact_orders_date
    ON warehouse.fact_orders(date_id);

    TRUNCATE TABLE
    warehouse.fact_sales,
    warehouse.fact_orders,
    warehouse.dim_customer,
    warehouse.dim_product,
    warehouse.dim_date;


INSERT INTO warehouse.dim_customer (
    customer_id,
    customer_unique_id,
    customer_city,
    customer_state
)
SELECT
    customer_id,
    customer_unique_id,
    customer_city,
    customer_state
FROM staging.customers;


INSERT INTO warehouse.dim_product (
    product_id,
    category_name,
    category_name_english,
    product_weight_g
)
SELECT
    p.product_id,
    p.product_category_name,
    ct.product_category_name_english,
    p.product_weight_g
FROM staging.products AS p
LEFT JOIN staging.category_translation AS ct
    ON p.product_category_name =
       ct.product_category_name;


INSERT INTO warehouse.dim_date (
    date_id,
    year,
    quarter,
    month,
    day,
    day_of_week,
    is_weekend
)
SELECT
    d::DATE,
    EXTRACT(YEAR FROM d)::INTEGER,
    EXTRACT(QUARTER FROM d)::INTEGER,
    EXTRACT(MONTH FROM d)::INTEGER,
    EXTRACT(DAY FROM d)::INTEGER,
    EXTRACT(ISODOW FROM d)::INTEGER,
    EXTRACT(ISODOW FROM d) IN (6, 7)
FROM generate_series(
    (
        SELECT MIN(order_purchase_timestamp)::DATE
        FROM staging.orders
    ),
    (
        SELECT MAX(order_purchase_timestamp)::DATE
        FROM staging.orders
    ),
    INTERVAL '1 day'
) AS dates(d);

INSERT INTO warehouse.fact_sales (
    order_id,
    order_item_id,
    customer_id,
    product_id,
    date_id,
    order_status,
    price,
    freight_value
)
SELECT
    oi.order_id,
    oi.order_item_id,
    o.customer_id,
    oi.product_id,
    o.order_purchase_timestamp::DATE,
    o.order_status,
    oi.price,
    oi.freight_value
FROM staging.order_items AS oi
JOIN staging.orders AS o
    ON oi.order_id = o.order_id;


WITH item_summary AS (
    SELECT
        order_id,
        COUNT(*) AS total_items,
        SUM(price) AS product_value,
        SUM(freight_value) AS freight_value
    FROM staging.order_items
    GROUP BY order_id
),
payment_summary AS (
    SELECT
        order_id,
        SUM(payment_value) AS payment_value
    FROM staging.order_payments
    GROUP BY order_id
)
INSERT INTO warehouse.fact_orders (
    order_id,
    customer_id,
    date_id,
    order_status,
    total_items,
    product_value,
    freight_value,
    payment_value,
    purchase_timestamp,
    delivered_at,
    estimated_delivery_at
)
SELECT
    o.order_id,
    o.customer_id,
    o.order_purchase_timestamp::DATE,
    o.order_status,

    COALESCE(i.total_items, 0),
    COALESCE(i.product_value, 0),
    COALESCE(i.freight_value, 0),
    COALESCE(p.payment_value, 0),

    o.order_purchase_timestamp,
    o.order_delivered_customer_date,
    o.order_estimated_delivery_date

FROM staging.orders AS o
LEFT JOIN item_summary AS i
    ON o.order_id = i.order_id
LEFT JOIN payment_summary AS p
    ON o.order_id = p.order_id;