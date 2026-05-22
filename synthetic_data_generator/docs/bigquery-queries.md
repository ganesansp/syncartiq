# Sample BigQuery Queries

All queries run against the `syncartiq_ecommerce` dataset. Replace `{project}` with your GCP project ID.

---

## Catalog

### Product count by category

```sql
SELECT
    c.category_name,
    COUNT(p.product_id)          AS product_count,
    ROUND(AVG(p.price_inr), 2)   AS avg_price_inr,
    ROUND(MIN(p.price_inr), 2)   AS min_price_inr,
    ROUND(MAX(p.price_inr), 2)   AS max_price_inr
FROM `{project}.syncartiq_ecommerce.products` p
JOIN `{project}.syncartiq_ecommerce.categories` c USING (category_id)
GROUP BY c.category_name
ORDER BY product_count DESC;
```

### Stock status distribution

```sql
SELECT
    stock_status,
    COUNT(*) AS products,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct
FROM `{project}.syncartiq_ecommerce.products`
GROUP BY stock_status;
```

### Top-rated products

```sql
SELECT
    product_name, brand_name,
    ROUND(average_rating, 2) AS avg_rating,
    review_count
FROM `{project}.syncartiq_ecommerce.products`
WHERE review_count >= 5
ORDER BY average_rating DESC, review_count DESC
LIMIT 20;
```

### Review sentiment distribution

```sql
SELECT
    sentiment,
    COUNT(*)                                             AS reviews,
    ROUND(AVG(rating), 2)                               AS avg_rating,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2)  AS pct
FROM `{project}.syncartiq_ecommerce.product_reviews`
GROUP BY sentiment;
```

---

## Orders

### Seasonal order distribution (checks GAN seasonality)

```sql
SELECT
    EXTRACT(MONTH FROM order_date)  AS month,
    COUNT(*)                        AS num_orders,
    ROUND(SUM(grand_total), 2)      AS total_revenue_inr
FROM `{project}.syncartiq_ecommerce.orders`
GROUP BY month
ORDER BY month;
```

### Payment method distribution

```sql
SELECT
    payment_method_code,
    COUNT(*)                                             AS num_orders,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2)  AS pct,
    ROUND(AVG(grand_total), 2)                           AS avg_order_value
FROM `{project}.syncartiq_ecommerce.orders`
GROUP BY payment_method_code
ORDER BY num_orders DESC;
```

### Shipping method vs average order value (correlation check)

```sql
SELECT
    shipping_method_code,
    COUNT(*)                       AS num_orders,
    ROUND(AVG(subtotal_amount), 2) AS avg_subtotal,
    ROUND(AVG(grand_total), 2)     AS avg_grand_total
FROM `{project}.syncartiq_ecommerce.orders`
GROUP BY shipping_method_code
ORDER BY avg_grand_total DESC;
```

### Order status breakdown

```sql
SELECT
    order_status,
    COUNT(*) AS orders,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct
FROM `{project}.syncartiq_ecommerce.orders`
GROUP BY order_status;
```

---

## Revenue

### Top products by revenue

```sql
SELECT
    p.product_name,
    p.brand_name,
    SUM(oi.quantity)        AS total_units,
    ROUND(SUM(oi.line_total_inr), 2) AS total_revenue_inr
FROM `{project}.syncartiq_ecommerce.order_items` oi
JOIN `{project}.syncartiq_ecommerce.products`    p USING (product_id)
JOIN `{project}.syncartiq_ecommerce.orders`      o USING (order_id)
WHERE o.order_status = 'delivered'
GROUP BY p.product_name, p.brand_name
ORDER BY total_revenue_inr DESC
LIMIT 15;
```

### Revenue by category

```sql
SELECT
    c.category_name,
    COUNT(DISTINCT o.order_id)        AS orders,
    SUM(oi.quantity)                  AS units_sold,
    ROUND(SUM(oi.line_total_inr), 2)  AS revenue_inr
FROM `{project}.syncartiq_ecommerce.order_items` oi
JOIN `{project}.syncartiq_ecommerce.products`    p USING (product_id)
JOIN `{project}.syncartiq_ecommerce.categories`  c USING (category_id)
JOIN `{project}.syncartiq_ecommerce.orders`      o USING (order_id)
WHERE o.order_status = 'delivered'
GROUP BY c.category_name
ORDER BY revenue_inr DESC;
```

---

## Customers

### Customer lifetime value

```sql
SELECT
    CONCAT(u.first_name, ' ', u.last_name) AS customer,
    u.email,
    COUNT(DISTINCT o.order_id)             AS total_orders,
    ROUND(SUM(o.grand_total), 2)           AS lifetime_value_inr,
    cp.loyalty_status
FROM `{project}.syncartiq_ecommerce.app_users`       u
JOIN `{project}.syncartiq_ecommerce.customer_profiles` cp USING (app_user_id)
JOIN `{project}.syncartiq_ecommerce.orders`            o  USING (app_user_id)
WHERE o.order_status = 'delivered'
GROUP BY customer, u.email, cp.loyalty_status
ORDER BY lifetime_value_inr DESC;
```

### Customers with addresses by city

```sql
SELECT
    ca.city,
    ca.state,
    COUNT(DISTINCT ca.customer_id) AS customers,
    COUNT(ca.address_id)           AS total_addresses
FROM `{project}.syncartiq_ecommerce.customer_addresses` ca
GROUP BY ca.city, ca.state
ORDER BY customers DESC
LIMIT 20;
```

---

## Order Status History

### Status progression for a specific order

```sql
SELECT
    o.order_number,
    h.old_status,
    h.new_status,
    h.changed_at,
    h.changed_by
FROM `{project}.syncartiq_ecommerce.order_status_history` h
JOIN `{project}.syncartiq_ecommerce.orders`               o USING (order_id)
WHERE o.order_number = 'SYN00000001'
ORDER BY h.changed_at;
```

### Average time from placed to delivered

```sql
SELECT
    ROUND(AVG(
        TIMESTAMP_DIFF(
            delivered.changed_at,
            placed.changed_at,
            HOUR
        )
    ) / 24.0, 1) AS avg_days_to_deliver
FROM `{project}.syncartiq_ecommerce.order_status_history` placed
JOIN `{project}.syncartiq_ecommerce.order_status_history` delivered
    ON placed.order_id = delivered.order_id
WHERE placed.old_status IS NULL          -- first event (order placed)
  AND delivered.new_status = 'delivered';
```
