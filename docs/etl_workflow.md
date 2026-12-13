# ETL Workflow Documentation
## Amazon E-commerce Product Data Pipeline

### 1. Overview

The ETL pipeline extracts product information from Amazon USA, transforms raw data into a structured format, validates product records, and loads the processed data into PostgreSQL.

The workflow is orchestrated using Apache Airflow and runs inside a Docker-based environment.

### 2. Input Data

The pipeline reads product URLs from:

`data/amazon pets_links.txt`

Each input line contains three fields separated by `####`:

1. Product URL
2. Search URL
3. Product category

The dataset includes Pets and Sports products.

### 3. Extraction

**Module:** `src/extraction/amazon_scraper.py`

The extraction process uses Selenium WebDriver to access Amazon product pages.

BeautifulSoup parses the HTML and extracts product attributes.

The extracted fields include:

- ASIN
- Product title
- Brand
- Price
- Currency
- Rating
- Review count
- Product category
- Availability
- Description
- Product URL
- Main image
- Additional product images

Extracted records are saved in JSONL format to preserve previously collected data.

### 4. Transformation

**Module:** `src/transformation/transform.py`

Pandas processes the extracted records.

Transformation activities include:

- Normalizing product fields.
- Cleaning extracted values.
- Preparing structured records.
- Converting data into a format suitable for validation and database loading.

### 5. Data Validation

**Module:** `src/validation/validator.py`

The validation module checks:

| Validation Rule | Description |
|---|---|
| ASIN | Must contain a valid 10-character identifier |
| Product title | Must not be missing or empty |
| Product URL | Must match the Amazon product URL pattern |
| Rating | Must be within the 0–5 range |
| Duplicate ASIN | Duplicate products are rejected |

Records that fail validation are separated from valid records.

Rejected records are exported as CSV files with validation error reasons.

### 6. Database Loading

The loading layer consists of three modules.

**Product Loader — `src/loading/product_loader.py`**

Loads product information into the `products` table.

Uses ASIN-based upsert logic to insert new products and update existing products.

**Image Loader — `src/loading/image_loader.py`**

Loads product image URLs into `product_images`.

Duplicate product-image combinations are ignored.

**Price History Loader — `src/loading/price_history_loader.py`**

Stores product prices in `product_price_history`, associated with the corresponding ETL run.

Each successful price-history insertion creates a historical record.

### 7. ETL Execution Logging

**Module:** `src/database/run_logger.py`

The pipeline maintains execution information in `etl_run_logs`.

The logging process includes:

- Creating a new ETL run.
- Recording the execution status.
- Recording extracted and loaded record counts.
- Saving execution timestamps.
- Recording error messages when execution fails.

### 8. Airflow Orchestration

**DAG:** `amazon_water_bottles_etl`

**File:** `dags/amazon_water_bottles_etl.py`

Apache Airflow triggers the Python pipeline through its task execution mechanism.

The current DAG uses manual triggering (`schedule=None`).

Docker Compose manages the Airflow services, PostgreSQL database, and Selenium browser service.

### 9. Recovery Workflow

During a large extraction run, a Selenium session timeout interrupted the extraction process.

However, previously extracted records were already available in a JSONL output file.

Instead of repeating the Amazon extraction, a separate recovery script was used:

`src/recovery_pipeline.py`

The recovery workflow:

1. Reads previously extracted JSONL records.
2. Checks product URL and ASIN consistency.
3. Transforms the records.
4. Validates the records.
5. Saves rejected records.
6. Loads valid products into PostgreSQL.
7. Loads product images.
8. Loads price history.
9. Updates the ETL execution log.

**Recovery execution results — Run 39**

| Metric | Result |
|---|---:|
| Records extracted/read | 446 |
| Validated records | 444 |
| Rejected records | 2 |
| Products loaded | 444 |
| New images inserted | 2,870 |
| Price-history records inserted | 443 |
| Execution status | Success |

### 10. End-to-End Workflow Summary

The normal workflow is:

**Input URLs → Selenium Extraction → JSONL Output → Pandas Transformation → Data Validation → PostgreSQL Loading → Airflow Execution Logging**

The recovery workflow allows previously extracted records to be processed independently when extraction has already been interrupted.

### 11. Important Implementation Considerations

- Product loading uses ASIN-based upsert logic.
- Image loading prevents duplicate product-image combinations.
- Price-history records are appended and require care when rerunning recovery.
- Rejected records are retained for investigation.
- The recovery pipeline is separate from the normal Airflow DAG execution.

### 12. Future Enhancements

- Incremental extraction and checkpointing.
- Improved Selenium session recovery.
- Batch-based database loading.
- Automated retry strategies with duplicate-safe loading.
- Advanced ETL monitoring and performance analysis.