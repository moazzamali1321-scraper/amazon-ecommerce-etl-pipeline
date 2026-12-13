# Amazon E-commerce Product ETL Pipeline
## System Architecture

### 1. Project Overview

This project is an automated ETL (Extract, Transform, Load) pipeline designed to collect product information from Amazon USA, process the extracted data, validate its quality, and store it in a PostgreSQL database.

The pipeline uses Python for data extraction and processing, Selenium for browser automation, Pandas for data transformation, PostgreSQL for data storage, and Apache Airflow for workflow orchestration.

The dataset includes products from two categories:
- Pets
- Sports

### 2. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Selenium | Automated browser-based product extraction |
| BeautifulSoup | HTML parsing |
| Pandas | Data transformation |
| PostgreSQL | Relational database |
| Apache Airflow | Workflow orchestration |
| Docker | Containerization |
| Git | Version control |
| Pytest | Automated testing |

### 3. High-Level Architecture

The system follows an ETL architecture:

**Data Source → Extraction → Transformation → Validation → Loading → PostgreSQL**

#### Data Source
Amazon USA product URLs are maintained in a text input file. Each input record contains a product URL, search URL, and product category.

#### Extraction
Python, Selenium, Playwright automate browser interactions to access Amazon product pages and extract product information.

BeautifulSoup is used to parse the page HTML and extract relevant product attributes.

#### Transformation
Pandas processes the extracted records, normalizes data fields, and prepares structured data for database loading.

#### Validation
The validation module checks:
- ASIN format
- Product title availability
- Amazon product URL validity
- Rating range
- Duplicate ASINs

Invalid records are separated and saved into CSV files with validation error reasons.

#### Loading
The loading layer stores processed information in PostgreSQL through dedicated database modules.

### 4. Database Architecture

The project uses PostgreSQL with the following main tables:

- **products:** Stores product information.
- **product_images:** Stores product image URLs.
- **product_price_history:** Maintains historical product prices.
- **etl_run_logs:** Tracks ETL execution status and metrics.

The product table acts as the central entity. Related image and price-history records are associated with products through database relationships.

### 5. Workflow Orchestration

Apache Airflow manages the execution of the ETL pipeline.

The existing DAG is:

`amazon_water_bottles_etl`

The DAG executes the Python pipeline through an Airflow task.

Docker Compose manages the containerized environment, including Airflow, PostgreSQL, and Selenium services.

### 6. Error Handling and Recovery

The pipeline records execution status and error messages in the `etl_run_logs` table.

Extracted records are also saved in JSONL format.

This provides a recovery option when extraction is interrupted. Previously extracted records can be processed and loaded without repeating the entire scraping operation.

A recovery pipeline was used to process 446 previously extracted records:
- 444 valid unique products loaded.
- 2 rejected records.
- 2,870 new product images inserted.
- 443 price-history records inserted.

### 7. Project Architecture Summary

The system combines browser automation, data processing, relational database storage, and workflow orchestration to build an automated e-commerce data pipeline.

Its modular structure separates extraction, transformation, validation, loading, database operations, and orchestration, making the project easier to maintain and extend.

### 8. Future Improvements

Potential future enhancements include:
- Incremental data extraction.
- Improved browser failure recovery.
- Automated data quality monitoring.
- Historical price trend analysis.
- Advanced Airflow scheduling and monitoring.
- Cloud deployment and scalable data processing.

## System Architecture

```mermaid
flowchart TD
    A[Amazon Product URLs] --> B[Apache Airflow DAG]
    B --> C[Selenium WebDriver]
    C --> D[BeautifulSoup Parser]
    D --> E[Raw Product Data]
    E --> F[Pandas Transformation]
    F --> G[Data Validation]
    G --> H[PostgreSQL Database]

    H --> I[Products]
    H --> J[Product Images]
    H --> K[Price History]
    B --> L[ETL Run Logs]

    M[Docker Compose] -.-> B
    M -.-> C
    M -.-> H
```
