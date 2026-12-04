from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
REJECTED_DIR = BASE_DIR / "data" / "rejected"
SQL_DIR = BASE_DIR / "sql"

DATASETS = {
    "customers": "olist_customers_dataset.csv",
    "products": "olist_products_dataset.csv",
    "orders": "olist_orders_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "order_payments": "olist_order_payments_dataset.csv",
    "category_translation": "product_category_name_translation.csv",
}

PRIMARY_KEYS = {
    "customers": ["customer_id"],
    "products": ["product_id"],
    "orders": ["order_id"],
    "order_items": ["order_id", "order_item_id"],
    "order_payments": ["order_id", "payment_sequential"],
    "category_translation": ["product_category_name"],
}

REQUIRED_COLUMNS = {
    "customers": [
        "customer_id",
        "customer_unique_id",
        "customer_zip_code_prefix",
        "customer_city",
        "customer_state",
    ],
    "products": [
        "product_id",
        "product_category_name",
        "product_name_lenght",
        "product_description_lenght",
        "product_photos_qty",
        "product_weight_g",
        "product_length_cm",
        "product_height_cm",
        "product_width_cm",
    ],
    "orders": [
        "order_id",
        "customer_id",
        "order_status",
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ],
    "order_items": [
        "order_id",
        "order_item_id",
        "product_id",
        "seller_id",
        "shipping_limit_date",
        "price",
        "freight_value",
    ],
    "order_payments": [
        "order_id",
        "payment_sequential",
        "payment_type",
        "payment_installments",
        "payment_value",
    ],
    "category_translation": [
        "product_category_name",
        "product_category_name_english",
    ],
}

DATE_COLUMNS = {
    "orders": [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ],
    "order_items": ["shipping_limit_date"],
}

INTEGER_COLUMNS = {
    "products": [
        "product_name_length",
        "product_description_length",
        "product_photos_qty",
    ],
    "order_items": ["order_item_id"],
    "order_payments": [
        "payment_sequential",
        "payment_installments",
    ],
}

DECIMAL_COLUMNS = {
    "products": [
        "product_weight_g",
        "product_length_cm",
        "product_height_cm",
        "product_width_cm",
    ],
    "order_items": ["price", "freight_value"],
    "order_payments": ["payment_value"],
}

NOT_NULL_COLUMNS = {
    "customers": ["customer_unique_id"],
    "orders": [
        "customer_id",
        "order_status",
        "order_purchase_timestamp",
    ],
    "order_items": [
        "product_id",
        "seller_id",
        "price",
        "freight_value",
    ],
    "order_payments": [
        "payment_type",
        "payment_installments",
        "payment_value",
    ],
    "category_translation": [
        "product_category_name_english",
    ],
}

FOREIGN_KEYS = {
    "orders": [
        ("customer_id", "customers", "customer_id"),
    ],
    "order_items": [
        ("order_id", "orders", "order_id"),
        ("product_id", "products", "product_id"),
    ],
    "order_payments": [
        ("order_id", "orders", "order_id"),
    ],
}