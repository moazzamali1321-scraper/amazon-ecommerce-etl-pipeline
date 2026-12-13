# Data Dictionary

## 1. Overview

This document describes the data fields collected by the Amazon product extraction pipeline. These fields represent product information extracted from Amazon USA product pages and prepared for downstream transformation, validation, and database loading.

The pipeline processes products from categories such as **Pets** and **Sports**.

## 2. Product Data Fields

| Field | Description | Purpose |
|---|---|---|
| `asin` | Amazon Standard Identification Number assigned to a product. | Identifies products and supports duplicate detection. |
| `title` | Product name or title displayed on Amazon. | Describes the product. |
| `brand` | Brand associated with the product. | Supports brand-based analysis. |
| `price` | Product selling price collected from the product page. | Supports price tracking and analysis. |
| `rating` | Customer rating associated with the product. | Supports product quality analysis. |
| `review_count` | Number of customer reviews associated with the product. | Measures customer engagement. |
| `category` | Product category assigned through the input data. | Enables category-level analysis. |
| `availability` | Product availability information displayed on Amazon. | Provides information about product availability. |
| `description` | Product description collected from the product page. | Provides additional product details. |
| `product_url` | URL of the Amazon product page. | Provides a reference to the original product. |
| `main_image` | Primary product image URL. | Identifies the main product image. |
| `image_urls` | Collection of product image URLs. | Supports product image storage and analysis. |
| `scraped_at` | Timestamp associated with the extraction of product data. | Tracks when the product information was collected. |
| `currency` | Currency associated with the product price, where available or assigned by the pipeline. | Identifies the price currency. |

## 3. Category Information

The input dataset currently includes these product categories:

- **Pets**
- **Sports**

The category value is supplied through the input file and is associated with the extracted product record.

## 4. Data Usage Across the ETL Pipeline

The extracted fields are used at different stages:

1. **Extraction:** Product information is collected from Amazon product pages.
2. **Transformation:** Raw records are prepared for structured processing.
3. **Validation:** Required fields and data quality rules are checked.
4. **Loading:** Valid product information is stored in PostgreSQL.
5. **Analytics:** Stored data can be queried to analyze prices, ratings, reviews, categories, and product images.

## 5. Data Quality Considerations

The pipeline applies validation checks to help maintain data quality:

- ASIN must follow the expected Amazon product identifier format.
- Product title must be present.
- Product URL must be a valid Amazon product URL.
- Product rating must fall within the accepted rating range.
- Duplicate ASIN records are removed during validation.
- Records that fail validation are saved separately for review.
- Some fields, such as price, may be missing in the source data.

## 6. Notes

This dictionary describes the product fields used in the extraction and ETL workflow. It does not claim that every field is a physical column in the PostgreSQL `products` table. The exact database columns and data types should be taken from the actual database schema.

