# Database Schema Documentation
## Amazon E-commerce Product ETL Pipeline

### 1. Overview

The project uses PostgreSQL as its primary relational database.

The database stores Amazon product information, product images, historical pricing information, and ETL execution logs.

Database name: `ecommerce_etl`

### 2. Database Tables

The database consists of four main tables.

#### 2.1 products

**Purpose:** Stores the main product information extracted from Amazon.

Fields used by the product loader:

| Column | Description |
|---|---|
| product_id | Product identifier |
| asin | Amazon Standard Identification Number |
| title | Product title |
| description | Product description |
| category | Product category |
| price | Current product price |
| rating | Customer rating |
| brand | Product brand |
| thumbnail | Main product image |
| product_url | Amazon product page URL |
| review_count | Number of customer reviews |
| availability | Product availability |
| currency | Price currency |
| scraped_at | Data extraction timestamp |
| updated_at | Last update timestamp |

**Conflict handling:** The loader uses ASIN-based upsert logic to insert new products or update existing products.

#### 2.2 product_images

**Purpose:** Stores image URLs associated with products.

| Column | Description |
|---|---|
| image_id | Image record identifier |
| product_id | Associated product identifier |
| image_url | Product image URL |
| image_position | Image order |

The loader associates images with products using ASIN lookup and product_id.

Duplicate combinations of product_id and image_url are ignored.

#### 2.3 product_price_history

**Purpose:** Maintains historical product pricing records.

| Column | Description |
|---|---|
| price_history_id | Price history record identifier |
| product_id | Associated product identifier |
| price | Recorded product price |
| discount_percentage | Product discount percentage |
| currency | Price currency |
| run_id | Associated ETL execution identifier |

Each price-history record is associated with a product and an ETL run.

Records are appended during loading rather than updating previous historical entries.

#### 2.4 etl_run_logs

**Purpose:** Tracks ETL pipeline execution.

| Column | Description |
|---|---|
| run_id | ETL execution identifier |
| dag_run_id | Airflow DAG execution identifier |
| status | Execution status |
| started_at | Execution start timestamp |
| finished_at | Execution completion timestamp |
| records_extracted | Number of extracted records |
| records_loaded | Number of loaded records |
| error_message | Error details |
| source | Data source |

The run logger creates a new execution record and updates its final status.

### 3. Table Relationships

The logical relationships are:

- One product can have multiple product images.
- One product can have multiple price-history records.
- One ETL run can be associated with multiple price-history records.

### 4. Relationship Diagram

```text
                 products
                -----------
                product_id
                asin
                    |
          __________|__________
          |                    |
          |                    |
          v                    v
    product_images     product_price_history
    --------------     ---------------------
    image_id           price_history_id
    product_id         product_id
                       run_id
                           |
                           v
                     etl_run_logs
                     ------------
                     run_id
```

### 5. Data Loading Strategy

**Products:** ASIN-based upsert.

**Images:** Duplicate product-image combinations are ignored.

**Price History:** New historical records are inserted for each applicable ETL run.

**ETL Logs:** Execution status and record counts are maintained.

### 6. Current Database Statistics

Following recovery execution 39:

| Table | Total Records |
|---|---:|
| products | 444 |
| product_images | 3,026 |
| product_price_history for run 39 | 443 |

### 7. Design Considerations

- ASIN identifies products across extraction and loading operations.
- Product images and price history are linked through product identifiers.
- Price history preserves records from different ETL runs.
- ETL logs provide execution traceability.
- Existing products are updated rather than duplicated during subsequent loading.

### 8. Future Enhancements

- Document exact PostgreSQL column data types and constraints.
- Add database indexing documentation.
- Document database backup and recovery procedures.
- Develop analytical views for product and pricing trends.