import pandas as pd
import pytest

from src.data_quality import (
    DataQualityError,
    check_equal,
)
from src.transform import transform_dataset


def create_order_item(**overrides):
    record = {
        "order_id": "ORD001",
        "order_item_id": "1",
        "product_id": "PROD001",
        "seller_id": "SELLER001",
        "shipping_limit_date": "2018-01-05",
        "price": "100.50",
        "freight_value": "15.00",
    }

    record.update(overrides)

    return record


def create_dataframe(records):
    return pd.DataFrame(
        records,
        dtype="string",
    )


def test_valid_order_item():
    df = create_dataframe([
        create_order_item(),
    ])

    valid, rejected = transform_dataset(
        "order_items",
        df,
    )

    assert len(valid) == 1
    assert len(rejected) == 0
    assert valid.iloc[0]["price"] == 100.50


def test_negative_price():
    df = create_dataframe([
        create_order_item(price="-100"),
    ])

    valid, rejected = transform_dataset(
        "order_items",
        df,
    )

    assert len(valid) == 0
    assert len(rejected) == 1

    assert "Invalid number" in (
        rejected.iloc[0]["reject_reason"]
    )


def test_invalid_numeric_value():
    df = create_dataframe([
        create_order_item(price="abc"),
    ])

    valid, rejected = transform_dataset(
        "order_items",
        df,
    )

    assert len(valid) == 0
    assert len(rejected) == 1


def test_missing_primary_key():
    df = create_dataframe([
        create_order_item(order_id=None),
    ])

    valid, rejected = transform_dataset(
        "order_items",
        df,
    )

    assert len(valid) == 0
    assert len(rejected) == 1


def test_duplicate_row():
    record = create_order_item()

    df = create_dataframe([
        record,
        record.copy(),
    ])

    valid, rejected = transform_dataset(
        "order_items",
        df,
    )

    assert len(valid) == 1
    assert len(rejected) == 1


def test_conflicting_primary_key():
    df = create_dataframe([
        create_order_item(price="100"),
        create_order_item(price="200"),
    ])

    valid, rejected = transform_dataset(
        "order_items",
        df,
    )

    assert len(valid) == 0
    assert len(rejected) == 2


def test_invalid_date():
    df = create_dataframe([
        create_order_item(
            shipping_limit_date="invalid-date",
        ),
    ])

    valid, rejected = transform_dataset(
        "order_items",
        df,
    )

    assert len(valid) == 0
    assert len(rejected) == 1


def test_nullable_date():
    df = create_dataframe([
        create_order_item(
            shipping_limit_date=None,
        ),
    ])

    valid, rejected = transform_dataset(
        "order_items",
        df,
    )

    assert len(valid) == 1
    assert len(rejected) == 0


def test_invalid_integer():
    df = create_dataframe([
        create_order_item(order_item_id="1.5"),
    ])

    valid, rejected = transform_dataset(
        "order_items",
        df,
    )

    assert len(valid) == 0
    assert len(rejected) == 1


def test_row_count_reconciliation():
    df = create_dataframe([
        create_order_item(order_id="ORD001"),
        create_order_item(
            order_id="ORD002",
            price="-100",
        ),
    ])

    valid, rejected = transform_dataset(
        "order_items",
        df,
    )

    assert len(df) == len(valid) + len(rejected)


def test_quality_check_passes():
    check_equal("Test count", 100, 100)


def test_quality_check_fails():
    with pytest.raises(DataQualityError):
        check_equal("Test count", 100, 99)