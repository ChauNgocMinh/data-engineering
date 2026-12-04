# E-commerce Sales Data Pipeline

## Overview

An end-to-end batch data engineering pipeline that processes real-world e-commerce data from the Brazilian Olist dataset.

The project transforms raw CSV files into validated, structured data stored in a PostgreSQL data warehouse and exposes analytical data marts for business reporting.

## Business Objectives

- Centralize fragmented e-commerce data.
- Improve data quality and consistency.
- Provide reliable sales, customer, product, and delivery analytics.
- Automate recurring data processing.

## Technology Stack

- Python
- Pandas
- PostgreSQL
- SQL
- Psycopg
- Pytest
- Linux and Bash
- Cron
- Git

## Data Source

[Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)

The source dataset contains approximately 100,000 orders placed between 2016 and 2018.

## Architecture

Raw CSV → Python ETL → PostgreSQL Staging → Data Warehouse → Data Mart

## Pipeline Features

- CSV extraction and schema validation.
- Data cleaning and type standardization.
- Primary key and foreign key validation.
- Duplicate detection and rejected record isolation.
- Batch loading with PostgreSQL upserts.
- Dimensional modeling using fact and dimension tables.
- SQL-based analytical data marts.
- Data quality reconciliation.
- Transaction management and rollback.
- Unit testing and application logging.
- Scheduled execution using Cron.

## Data Warehouse

Dimension tables:

- dim_customer
- dim_product
- dim_date

Fact tables:

- fact_sales
- fact_orders

## Data Marts

- Monthly Sales
- Top Products
- Category Sales
- Customer Statistics
- Delivery Performance

## Getting Started

1. Clone the repository.
2. Create and activate a Python virtual environment.
3. Install dependencies using `pip install -r requirements.txt`.
4. Download the six required CSV files from Kaggle.
5. Place the files in `data/raw/`.
6. Create a PostgreSQL database named `ecommerce_dw`.
7. Copy `.env.example` to `.env` and configure database credentials.
8. Run `python main.py`.

## Testing

Run unit tests using:

`python -m pytest tests/ -v`

## Automation

Execute `scripts/run_pipeline.sh` in a Linux environment and configure Cron for scheduled processing.

## Design Decisions

The staging layer uses upserts, while the warehouse uses a full-refresh strategy.

The pipeline uses separate order-level and item-level fact tables to prevent incorrect aggregation caused by joins between order items and payment records.

The dataset is historical and static. Scheduled execution demonstrates batch pipeline automation rather than live data ingestion.

## Future Improvements

- Incremental loading and watermark management.
- Apache Airflow orchestration.
- Docker-based deployment.
- Data quality monitoring and alerting.
- Cloud data warehouse integration.