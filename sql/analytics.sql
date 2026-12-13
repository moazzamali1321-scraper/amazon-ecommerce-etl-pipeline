
-- 1. Category-wise product distribution
SELECT
    category,
    COUNT(*) AS total_products
FROM products
GROUP BY category
ORDER BY total_products DESC;


-- 2. Average product price by category
SELECT
    category,
    ROUND(AVG(price), 2) AS average_price,
    MIN(price) AS minimum_price,
    MAX(price) AS maximum_price
FROM products
WHERE price IS NOT NULL
GROUP BY category
ORDER BY average_price DESC;


-- 3. Top 10 products by customer rating
SELECT
    asin,
    title,
    category,
    rating,
    review_count
FROM products
WHERE rating IS NOT NULL
ORDER BY rating DESC, review_count DESC
LIMIT 10;


-- 4. Top 10 most-reviewed products
SELECT
    asin,
    title,
    category,
    rating,
    review_count
FROM products
ORDER BY review_count DESC NULLS LAST
LIMIT 10;


-- 5. Products with missing prices
SELECT
    asin,
    title,
    category
FROM products
WHERE price IS NULL;


-- 6. Products with the most images
SELECT
    p.asin,
    p.title,
    p.category,
    COUNT(pi.image_id) AS total_images
FROM products p
LEFT JOIN product_images pi
    ON p.product_id = pi.product_id
GROUP BY
    p.product_id,
    p.asin,
    p.title,
    p.category
ORDER BY total_images DESC
LIMIT 20;
