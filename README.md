# Amazon E-commerce ETL Pipeline

An end-to-end data engineering project that extracts product data from Amazon USA, transforms and validates it, and loads structured data into PostgreSQL using an automated ETL workflow orchestrated by Apache Airflow.

## Project Overview

This project demonstrates the development of an automated ETL pipeline for collecting and processing e-commerce product data.

The pipeline extracts product information from Amazon product pages using Selenium and BeautifulSoup, processes the data with Pandas, validates data quality, and stores the results in PostgreSQL.

Apache Airflow orchestrates the pipeline, while Docker provides a containerized development and execution environment.

## Architecture

```text
Amazon USA
    |
    v
Selenium + BeautifulSoup + Playwright
    |
    v
Data Extraction
    |
    v
Pandas Transformation
    |
    v
Data Validation
    |
    v
PostgreSQL Database
    |
    +---- Products
    |
    +---- Product Images
    |
    +---- Price History
    |
    +---- ETL Run Logs

Apache Airflow --> Orchestrates the ETL Pipeline
Docker          --> Containerized Environment
```

## Technology Stack

| Technology          | Purpose                             |
|---------------------|-------------------------------------|
| Python              | ETL development                     |
| Selenium, Plawright |   Browser automation and extraction |
| BeautifulSoup       | HTML parsing                        |
| Pandas              | Data transformation                 |
| PostgreSQL          | Relational database                 |
| Apache Airflow      | Workflow orchestration              |
| Docker              | Containerization                    |
| Docker Compose      | Multi-container management          |
| SQL                 | Database queries and analytics      |
| Pytest              | Unit testing                        |
| Git                 | Version control                     |

## Key Features

- Automated product data extraction from Amazon USA.
- Browser automation using Selenium.
- HTML parsing using BeautifulSoup.
- Data transformation using Pandas.
- Data validation and duplicate detection.
- Rejected-record handling and CSV export.
- PostgreSQL database integration.
- Product image URL storage.
- Historical product price tracking.
- ETL execution logging.
- Airflow-based workflow orchestration.
- Docker-based execution environment.
- Separate recovery workflow for processing previously extracted JSONL records.

## Database Design

The project uses PostgreSQL to maintain the following tables:

- `products` — Stores product information.
- `product_images` — Stores product image URLs.
- `product_price_history` — Maintains historical price records.
- `etl_run_logs` — Tracks ETL execution details and status.

## Project Results

A recovery execution successfully processed a previously extracted dataset.

| Metric | Result |
|---|---:|
| Records processed | 446 |
| Validated products | 444 |
| Rejected records | 2 |
| Products loaded | 444 |
| New product images loaded | 2,870 |
| Price history records loaded | 443 |
| ETL execution status | Success |

These figures represent the recovery execution, not necessarily the total number of records across all pipeline runs.

## Project Structure

```text
airflow-etl-pipeline/
│
├── config/
├── dags/
│   └── amazon_water_bottles_etl.py
│
├── data/
│   ├── output/
│   └── amazon pets_links.txt
│
├── docs/
│   ├── architecture.md
│   ├── etl_workflow.md
│   ├── database_schema.md
│   ├── data_dictionary.md
│   └── project_setup.md
│
├── logs/
├── sql/
│   └── analytics.sql
│
├── src/
│   ├── database/
│   ├── extraction/
│   ├── loading/
│   ├── transformation/
│   ├── validation/
│   ├── utils/
│   ├── pipeline.py
│   └── recovery_pipeline.py
│
├── tests/
├── .env
├── .gitignore
├── Dockerfile
├── docker-compose.yaml
└── requirements.txt
```

## Setup and Installation

See [Project Setup Guide](docs/project_setup.md) for environment configuration, dependencies, Docker services, and Airflow instructions.

## Documentation

Detailed project documentation is available in the `docs/` directory:

- [System Architecture](docs/architecture.md)
- [ETL Workflow](docs/etl_workflow.md)
- [Database Schema](docs/database_schema.md)
- [Data Dictionary](docs/data_dictionary.md)
- [Project Setup](docs/project_setup.md)

## SQL Analytics

The `sql/analytics.sql` file contains analytical queries, including:

- Category-wise product distribution.
- Average price by category.
- Top-rated products.
- Most-reviewed products.
- Products with missing prices.
- Products with the highest number of images.

## Future Improvements

- Implement incremental extraction.
- Improve handling of extraction failures and retries.
- Add monitoring and alerting.
- Introduce cloud deployment.
- Build a data visualization dashboard.
- Expand analytics and reporting capabilities.

## Author

**Moazzam Ali**

Python Developer | Data Engineering Enthusiast

