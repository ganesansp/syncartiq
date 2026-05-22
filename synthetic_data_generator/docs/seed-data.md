# Seed Data Design

CTGAN requires a training dataset to learn from. Rather than training on real data, `seed_data/seed_builder.py` constructs small, **domain-calibrated DataFrames** that encode realistic FMCG statistics. CTGAN then generalises from these seeds and produces novel rows that preserve the learned distributions and correlations.

---

## Why Calibrated Seeds?

A purely random seed would produce nonsensical distributions (e.g. equal probability of all payment methods, flat price distribution across all categories). The seeds encode domain knowledge so the GAN learns:

- Correct price ranges per category (Baby Formula is expensive; Spices are cheap)
- Seasonal order peaks (Nov/Dec festive season)
- Correlations between columns (SameDay delivery → higher order value)

---

## Products Seed (~120 rows)

**Discrete columns:** `category_name`, `package_unit`, `is_staple`
**Continuous columns:** `price_inr`, `stock_value`

Each of the 22 FMCG leaf categories contributes ~5 rows. Prices follow a **log-normal distribution** parameterised per category:

| Category group | μ (log) | σ (log) | Approx median price |
|---|---|---|---|
| Baby Food & Formula | 6.0 | 0.6 | ₹403 |
| Skin Care / Hair Care | 5.5 | 0.7 | ₹245 |
| Health Drinks | 5.8 | 0.5 | ₹330 |
| Cooking Oil | 5.3 | 0.5 | ₹200 |
| Grains & Pulses | 4.8 | 0.5 | ₹121 |
| Spices & Masalas | 4.2 | 0.6 | ₹67 |
| Snacks / Noodles | 4.0 | 0.5 | ₹55 |

Stock values follow a **Beta(2.0, 0.3) × 500** distribution — right-skewed towards well-stocked (most products in stock, few out-of-stock).

---

## Reviews Seed (150 rows)

**Discrete columns:** `sentiment`
**Continuous columns:** `days_ago`, `review_word_count`

- **Sentiment split:** 70% `positive`, 30% `neutral`. No `negative` reviews.
- **Recency bias:** `days_ago` sampled from an **exponential distribution** (λ = 1/300) — newer reviews are more common.
- **Word count:** Normally distributed around 40 words.

---

## Customers Seed (80 rows)

**Discrete columns:** `gender`, `city_tier`
**Continuous columns:** `account_age_days`

- **Gender:** 55% male, 45% female.
- **City tier distribution:** Tier1 (40%), Tier2 (40%), Tier3 (20%) — reflects Indian online shopping demographics.
- **Account age:** Uniformly distributed between 2 and 4 years.

---

## Orders Seed (200 rows)

**Discrete columns:** `payment_method`, `delivery_method`, `order_status`, `order_month`, `n_items`
**Continuous columns:** `subtotal_amount`

**Payment method distribution:**

| Method | Weight |
|---|---|
| UPI | 40% |
| CreditCard | 20% |
| DebitCard | 15% |
| NetBanking | 10% |
| CashOnDelivery | 12% |
| Wallet | 3% |

**Seasonal month weights** (simulates Indian festive shopping):

| Month | Relative weight |
|---|---|
| January | 1.0 |
| February | 0.9 |
| March | 0.9 |
| April | 1.0 |
| May | 1.0 |
| June | 1.0 |
| July | 1.1 |
| August | 1.2 |
| September | 1.3 |
| October | 1.5 |
| November | 1.8 |
| December | 1.6 |

**Cross-column correlations encoded in seed:**
- `SameDay` delivery rows → higher `subtotal_amount` (customers spending more use faster shipping)
- `Cancelled` rows → lower `subtotal_amount`
- `n_items` (3–5 per order) encoded with realistic distribution

---

## Order Items Seed (500 rows)

**Discrete columns:** `category_type`, `quantity`
**Continuous columns:** `unit_price_inr`

Three `category_type` archetypes:

| Type | % of rows | Quantity | Price range |
|---|---|---|---|
| `staple` | 50% | 2–5 (high) | ₹50–₹300 |
| `regular` | 35% | 1–3 (medium) | ₹100–₹800 |
| `premium` | 15% | 1–2 (low) | ₹300–₹2,000 |

---

## What CTGAN Learns vs What Postprocessors Do

| Concern | Handled by |
|---|---|
| Price ranges per category | CTGAN (learned from seed) |
| Seasonal order month distribution | CTGAN (learned from seed) |
| Payment method mix | CTGAN (learned from seed) |
| SameDay → higher spend correlation | CTGAN (learned from seed) |
| Unique product IDs, SKUs, slugs | Postprocessor |
| Foreign key assignments (product_id, customer_id) | Postprocessor |
| Product names, descriptions, review text | Postprocessor (vocabulary lookup) |
| Financial totals (tax, shipping, grand_total) | Postprocessor (deterministic calculation) |
| Order status history progression | Postprocessor |
| Password hashing for seed users | Postprocessor (bcrypt) |
