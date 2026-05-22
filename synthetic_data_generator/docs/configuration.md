# Configuration Reference

---

## Environment Variables (`.env`)

Copy `.env.example` to `.env` before running.

| Variable | Required | Default | Description |
|---|---|---|---|
| `GOOGLE_CLOUD_PROJECT` | **Yes** | — | GCP project ID |
| `BQ_DATASET` | No | `syncartiq_ecommerce` | BigQuery dataset name |
| `GOOGLE_APPLICATION_CREDENTIALS` | No | — | Path to service account JSON; omit to use `gcloud auth application-default login` |
| `SEED_USERS` | No | `[]` | JSON array of real user accounts — see below |

### SEED_USERS

Real email+password accounts to inject into the dataset. They are created as `app_users` with **bcrypt-hashed passwords** (same algorithm as the backend) so they can log in to the web app immediately after generation. They also receive synthetic orders and 3–5 addresses.

**Format:**

```env
SEED_USERS=[
  {"email":"alice@example.com","password":"MyPass123!","first_name":"Alice","last_name":"Demo"},
  {"email":"bob@example.com","password":"Another456!","first_name":"Bob","last_name":"Test"}
]
```

| Field | Required | Default |
|---|---|---|
| `email` | Yes | — |
| `password` | Yes | — |
| `first_name` | No | Part before `@` in email, capitalised |
| `last_name` | No | `User` |

Seed users are written to BigQuery first (before generated users) and are assigned `loyalty_status = gold`.

---

## `config/config.json`

```json
{
  "num_products": 750,
  "num_customers": 50,
  "min_orders_per_customer": 150,
  "max_orders_per_customer": 200,
  "min_reviews": 5,
  "max_reviews": 10,
  "order_years": 2,
  "seed": 42,
  "ctgan": {
    "epochs": 300,
    "batch_size": 500,
    "generator_dim": [256, 256],
    "discriminator_dim": [256, 256],
    "force_retrain": false,
    "models_dir": "trained_models"
  }
}
```

### Volume parameters

| Key | Default | Effect |
|---|---|---|
| `num_products` | 750 | Total synthetic products generated |
| `num_customers` | 50 | Total synthetic customers (AppUsers) generated (excludes seed users) |
| `min_orders_per_customer` | 150 | Minimum orders per customer over `order_years` |
| `max_orders_per_customer` | 200 | Maximum orders per customer over `order_years` |
| `min_reviews` | 5 | Minimum reviews assigned per product |
| `max_reviews` | 10 | Maximum reviews assigned per product |
| `order_years` | 2 | Years of order history to generate |
| `seed` | 42 | Random seed for reproducibility |

### CTGAN parameters

| Key | Default | Effect |
|---|---|---|
| `ctgan.epochs` | 300 | Training epochs per model. Higher = more realistic but slower. Minimum recommended: 200. |
| `ctgan.batch_size` | 500 | Mini-batch size. Reduce to 256 if running out of memory. |
| `ctgan.generator_dim` | [256, 256] | Generator network hidden layer sizes. |
| `ctgan.discriminator_dim` | [256, 256] | Discriminator network hidden layer sizes. |
| `ctgan.force_retrain` | false | Always retrain even if a `.pkl` cache exists. Same effect as `--retrain` CLI flag. |
| `ctgan.models_dir` | `trained_models` | Directory to save / load CTGAN `.pkl` files. |

---

## CLI Flags (`main.py`)

```
python main.py --mode MODE [--config PATH] [--truncate] [--retrain] [--log-level LEVEL]
```

| Flag | Values | Description |
|---|---|---|
| `--mode` | `catalog`, `orders`, `all`, `clean` | Which pipeline to run. `clean` truncates all generated tables. |
| `--config` | file path | Alternate config JSON (default: `config/config.json`) |
| `--truncate` | — | Truncate all pipeline tables before loading. Allows safe re-run without `--mode clean`. |
| `--retrain` | — | Force CTGAN re-training, ignoring cached `.pkl` files. |
| `--log-level` | `DEBUG`, `INFO`, `WARNING`, `ERROR` | Logging verbosity (default: `INFO`) |

### Common invocations

| Goal | Command |
|---|---|
| First-time full run | `python main.py --mode all` |
| Fresh data, keep models | `python main.py --mode all --truncate` |
| Fresh data, retrain models | `python main.py --mode all --truncate --retrain` |
| Delete all generated data | `python main.py --mode clean` |
| Catalog only | `python main.py --mode catalog` |
| Orders only (after catalog) | `python main.py --mode orders` |
| Verbose debug output | `python main.py --mode all --log-level DEBUG` |
