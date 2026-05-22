# Architecture

## Overview

The platform generates synthetic FMCG e-commerce data using CTGAN (Conditional GAN) and loads it directly into the `syncartiq_ecommerce` BigQuery dataset, populating 11 of the 14 tables. Cart tables (`carts`, `cart_items`, `checkout_sessions`) are populated by live user activity only.

Two pipelines run sequentially — orders depend on catalog products already being in BigQuery:

```
CatalogPipeline  →  OrderPipeline
```

---

## Directory Structure

```
synthetic_fmcg_gan_platform/
│
├── main.py                          # CLI entry point
├── config/config.json               # Volume + CTGAN hyperparameters
├── .env                             # Local env vars (git-ignored)
├── .env.example                     # Template
│
├── models/
│   ├── __init__.py
│   └── schemas.py                   # Dataclasses + BigQuery schemas (14 tables)
│
├── seed_data/
│   └── seed_builder.py              # Domain-calibrated DataFrames for CTGAN training
│
├── trainers/
│   └── ctgan_trainer.py             # Train / save / load / sample CTGAN models
│
├── generators/
│   ├── catalog_generator.py         # Samples products + reviews from CTGAN
│   └── order_generator.py           # Samples customers, orders, items from CTGAN
│
├── postprocessors/
│   ├── catalog_postprocessor.py     # Raw rows → Category / Product / ProductReview
│   └── order_postprocessor.py       # Raw rows → AppUser / CustomerProfile /
│                                    #   CustomerAddress / Order / OrderItem /
│                                    #   OrderStatusHistory
│
├── validators/
│   └── data_validator.py            # Referential integrity + financial checks
│
├── loaders/
│   └── bigquery_loader.py           # Dataset/table management, batch insert
│
├── pipelines/
│   ├── catalog_pipeline.py          # Orchestrates catalog end-to-end
│   └── order_pipeline.py            # Orchestrates orders end-to-end
│
├── trained_models/                  # Cached CTGAN .pkl files (auto-created)
│
└── docs/                            # Technical documentation
```

---

## Data Flow

```
.env + config.json
       │
       ▼
seed_builder.py  ──────── calibrated seed DataFrames
       │
       ▼
CTGANTrainer  ─────────── trains CTGAN (or loads cached .pkl)
       │
       ▼
generators/  ──────────── samples raw synthetic DataFrame
       │
       ▼
postprocessors/  ──────── adds PKs, FKs, slugs, codes, names,
       │                  dates, snapshots, financial totals
       ▼
data_validator.py  ─────── referential integrity + financial checks
       │
       ▼
BigQueryLoader  ────────── batch streaming insert
       │
       ▼
syncartiq_ecommerce (BigQuery)
```

---

## Catalog Pipeline Steps

1. Seed `payment_methods` reference table (6 methods)
2. Seed `shipping_methods` reference table (3 methods)
3. Build static category tree → load `categories`
4. CTGAN-generate raw products → postprocess → validate → load `products`
5. CTGAN-generate raw reviews → postprocess → validate → load `product_reviews`
6. Compute `average_rating` and `review_count` per product and update in-memory before loading

---

## Order Pipeline Steps

1. Fetch products from BigQuery (fails fast if catalog not loaded)
2. Build seed users from `SEED_USERS` env var — bcrypt-hash passwords, create AppUser + CustomerProfile + 3–5 addresses
3. CTGAN-generate raw customers → postprocess → create AppUser + CustomerProfile + 3–5 addresses per customer
4. Merge seed users + generated users
5. CTGAN-generate raw orders → postprocess → create Order rows (with `order_number`, `payment_method_code`, `shipping_method_code`, `grand_total`, etc.)
6. CTGAN-generate raw order items → postprocess → create OrderItem rows (with product snapshots)
7. Generate `order_status_history` rows for each order (status progression from `processing` → final state)
8. Validate all referential and financial integrity
9. Load to BigQuery: `app_users` → `customer_profiles` → `customer_addresses` → `orders` → `order_items` → `order_status_history`

---

## Module Responsibilities

### `models/schemas.py`
Defines all 14 Python dataclasses and matching BigQuery `SchemaField` lists. One dataclass per table, one schema constant per table. All column names, types, and modes match the DDL in `syncartiq-ecommerce/database/schema/`.

### `seed_data/seed_builder.py`
Constructs small, statistically calibrated DataFrames that CTGAN trains on. Does not generate final data — only defines the shape and correlations for the GAN to learn. See [seed-data.md](seed-data.md) for details.

### `trainers/ctgan_trainer.py`
Manages CTGAN model lifecycle: train from seed, cache to `.pkl`, load from cache, sample `n` rows. Five models are trained: `products`, `reviews`, `customers`, `orders`, `order_items`.

### `generators/`
Thin wrappers: build seed → call trainer → return raw DataFrame. No enrichment logic here.

### `postprocessors/`
The most complex layer. Converts raw GAN columns (e.g. `price_inr`, `sentiment`, `order_month`) into complete domain objects with UUIDs, foreign keys, slugs, computed fields, and business rules applied.

### `validators/data_validator.py`
Contract boundary before every BigQuery load. Catches postprocessor bugs and GAN artifacts. See [schema.md](schema.md) for the full list of checks.

### `loaders/bigquery_loader.py`
- `ensure_dataset()` / `ensure_table()` — idempotent DDL
- `load_rows()` — batched `insert_rows_json` (1,000 rows/batch)
- `truncate_table()` — used by `--truncate` flag
- `fetch_products()` — reads `products` table for use by OrderPipeline

### `pipelines/`
Orchestrate each domain end-to-end: instantiate trainer, generator, postprocessor, validator, loader; call them in the correct sequence; handle errors.

### `main.py`
CLI entry point. Parses `--mode`, `--truncate`, `--retrain`, `--log-level`. Delegates to pipelines. `--mode clean` truncates all 11 generated tables in reverse FK order.

---

## Key Design Decisions

**Why CTGAN over pure rule-based generation?**
CTGAN preserves cross-column correlations (e.g. delivery method → order value, category → price range) that would require complex conditional logic to hardcode.

**Why separate seed DataFrames per table?**
Each table has distinct statistical properties and discrete column sets. A single GAN over all columns would dilute learned correlations.

**Why are postprocessors separate from generators?**
Raw GAN output contains only the feature columns from the seed. All enrichment — IDs, FKs, slugs, names, financial calculations — is deterministic business logic that must not be entangled with the generative model.

**Why validate after postprocessing but before loading?**
The validator acts as a contract boundary. It catches postprocessor bugs or GAN artifacts before they corrupt the target database.

**Why pickle caching for trained models?**
Training 5 CTGAN models at 300 epochs is expensive (~minutes per table). Caching lets developers iterate on postprocessors and validators without retraining unless distributions need to change.

**Why write directly to `syncartiq_ecommerce`?**
Eliminates the intermediate `synthetic_fmcg_gan` dataset and the `syncartiq-data-importer` ETL step. The postprocessors now apply all the transformations that the importer used to do (slug generation, code normalisation, snapshot fields, etc.).
