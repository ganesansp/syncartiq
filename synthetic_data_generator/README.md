# Synthetic FMCG Data Generator

Generates realistic synthetic FMCG e-commerce data using **CTGAN** (Conditional Tabular GAN). Product identity (name, brand, image) comes from a curated Amazon product catalog (`config/amazon_product_images.csv` — 434 real FMCG products). The GAN learns statistical distributions from seed data and generates realistic numeric attributes (price, stock) and all order behaviour.

Generated data is written to the `synthetic_fmcg_gan` BigQuery dataset and can be promoted to the production `syncartiq_ecommerce` dataset with a single command.

---

## Architecture

```
synthetic_data_generator/
├── main.py                          # CLI entry point (5 modes: catalog/orders/all/clean/sync)
├── config/
│   ├── config.json                  # Generation parameters (row counts, epochs, seed)
│   ├── models_config.json           # BigQuery dataset names
│   └── amazon_product_images.csv    # 434 real Amazon FMCG products (name + image URL)
├── trainers/
│   ├── base_trainer.py              # Shared trainer interface
│   └── ctgan_trainer.py             # CTGAN model lifecycle (train → save → load → sample)
├── pipelines/
│   ├── catalog_pipeline.py          # Products, categories, reviews, payment/shipping methods
│   ├── order_pipeline.py            # Users, customers, addresses, orders, order items
│   └── production_sync_pipeline.py  # Copies GAN dataset → syncartiq_ecommerce
├── generators/
│   ├── catalog_generator.py         # Loads CSV products + samples GAN for attributes
│   └── order_generator.py           # GAN training + sampling for order data
├── postprocessors/
│   ├── catalog_postprocessor.py     # Builds Category, Product, Review dataclass instances
│   └── order_postprocessor.py       # Builds order-related dataclass instances
├── loaders/
│   └── bigquery_loader.py           # BigQuery schema creation + data loading
├── validators/
│   └── data_validator.py            # Post-generation validation checks
├── seed_data/
│   └── seed_builder.py              # Statistical seed DataFrames for GAN training
├── models/
│   └── schemas.py                   # Dataclass schemas for all generated entities
├── utils/
│   ├── helpers.py                   # Config loading, logging setup, env helpers
│   └── image_resolver.py            # Downloads Amazon images → uploads to GCS
└── trained_models/
    └── gan/                         # Cached CTGAN pickle files (auto-created on first run)
```

### BigQuery Datasets

| Dataset | Purpose |
|---------|---------|
| `synthetic_fmcg_gan` | All GAN-generated data (staging) |
| `syncartiq_ecommerce` | Production dataset read by the web app |

Dataset names are configured in `config/models_config.json`.

---

## How It Works

### Products — CSV-driven, GAN for attributes

Product identity (name, image URL) comes from `config/amazon_product_images.csv`. The generator selects up to `num_products` rows, infers each product's category from its name, then samples realistic price and stock values from per-category log-normal / beta distributions (not directly from the GAN).

| Attribute | Source |
|-----------|--------|
| Product name | Amazon CSV |
| Product image | Downloaded from Amazon CDN → uploaded to GCS |
| Category | Inferred from product name (keyword matching) |
| Price (INR) | Category-specific log-normal distribution |
| Stock level | Category-specific beta distribution |
| SKU, slug, codes | Derived from product name |

### Orders — fully GAN-generated

All order behaviour (payment methods, delivery preferences, seasonal patterns, subtotals, quantities, status distribution) is learned by CTGAN from seed data and sampled to produce a realistic transaction history per customer.

Order status weights: **70% delivered · 15% cancelled · 10% returned · 5% partially returned**.

---

## Prerequisites

- Python 3.10+
- GCP project with BigQuery and Cloud Storage APIs enabled
- `gcloud` CLI authenticated: `gcloud auth application-default login`

---

## Installation

```bash
cd synthetic_data_generator
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## Environment Setup

```bash
cp .env.example .env
```

| Variable | Required | Description |
|----------|----------|-------------|
| `GOOGLE_CLOUD_PROJECT` | Yes | GCP project ID |
| `GCS_IMAGE_BUCKET` | No | GCS bucket for product images (default: `syncartiq-product-images`) |
| `SEED_USERS` | No | JSON array of real user accounts to inject into the generated dataset |

**`SEED_USERS` example:**
```env
SEED_USERS=[{"email":"you@example.com","password":"YourPass123!","first_name":"Your","last_name":"Name"}]
```

Seed users are created with bcrypt-hashed passwords and can log in to the storefront immediately after `--mode sync`.

---

## Commands

```bash
# Generate catalog (products, categories, reviews) + orders in one go
python main.py --mode all

# Catalog only
python main.py --mode catalog

# Orders only (catalog must already be in BigQuery)
python main.py --mode orders

# Force GAN re-training (ignores cached .pkl models)
python main.py --mode all --retrain

# Promote synthetic_fmcg_gan → syncartiq_ecommerce (production)
python main.py --mode sync

# Drop and recreate all tables (full reset)
python main.py --mode clean
```

Additional flags:
```bash
--config path/to/config.json          # custom config file
--log-level DEBUG|INFO|WARNING|ERROR  # log verbosity
```

---

## What Gets Generated

With default settings (`num_products=434`, `num_customers=20`):

| Table | Approx rows |
|-------|-------------|
| `payment_methods` | 6 |
| `shipping_methods` | 3 |
| `categories` | 9 |
| `products` | 434 |
| `product_reviews` | 2,600 – 4,300 |
| `app_users` | 20 + seed users |
| `customer_profiles` | 20 + seed users |
| `customer_addresses` | 60 – 100 |
| `orders` | 3,000 – 4,000 |
| `order_items` | 9,000 – 20,000 |
| `order_status_history` | 6,000 – 16,000 |

Every pipeline run **fully replaces** all tables — no stale or duplicate data across runs.

---

## Product Catalog

`config/amazon_product_images.csv` contains 434 real Amazon India FMCG products across 9 categories. To add more products, append rows to the CSV (columns: `product_name`, `image_url`). Update `num_products` in `config.json` to control how many are used per run — it's capped at the number of CSV rows.

---

## Configuration Reference

**`config/config.json`**

```json
{
  "num_products":            434,
  "num_customers":           20,
  "min_orders_per_customer": 150,
  "max_orders_per_customer": 200,
  "min_reviews":             5,
  "max_reviews":             10,
  "order_years":             2,
  "seed":                    42,
  "ctgan": {
    "epochs":        100,
    "batch_size":    500,
    "force_retrain": false,
    "models_dir":    "trained_models/gan"
  }
}
```

**`config/models_config.json`**

```json
{
  "datasets": {
    "gan":       "synthetic_fmcg_gan",
    "ecommerce": "syncartiq_ecommerce"
  }
}
```

---

## GAN Training Notes

- CTGAN models are pickled under `trained_models/gan/<table>.pkl` after the first run.
- Subsequent runs load the cached model (fast). Use `--retrain` to force fresh training.
- The products GAN is used only for internal training; actual product attribute values are sampled from hand-tuned per-category distributions for better realism.
- Thread counts are pinned to 1 (`OMP_NUM_THREADS=1`, `torch.set_num_threads(1)`) to avoid a macOS Sequoia pthread crash with PyTorch + OpenMP.
