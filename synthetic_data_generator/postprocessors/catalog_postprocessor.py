"""
CatalogPostprocessor

Takes a DataFrame that combines:
  - Real product names + Amazon image URLs loaded from config/amazon_product_images.csv
  - GAN/TVAE-generated numeric attributes (price_inr, stock_value)

and produces fully-formed Category, Product, and ProductReview dataclass
instances ready to be streamed into the syncartiq_ecommerce BigQuery dataset.

Responsibilities:
  - Build the category tree (static topology)
  - Infer category from real product names (infer_category)
  - Clip GAN numeric outputs to realistic per-category bounds
  - Assign UUIDs, slugs, codes, SKUs
  - Download Amazon images → upload to GCS → store GCS URL
  - Build review text from sentiment
  - Map every product to a valid leaf category_id
"""

import logging
import random
import re
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

from models.schemas import Category, Product, ProductReview
from utils import image_resolver

logger = logging.getLogger(__name__)

# ─────────────────────────────────────────────────
# Category inference from real product names
# ─────────────────────────────────────────────────
# Rules are checked in order — first match wins.
# Each rule is (category, [keywords_that_must_appear_in_lowercased_name]).
# A rule matches if ANY of its keywords is found.

_INFER_RULES: List[Tuple[str, List[str]]] = [
    # ── Household (check before Personal Care — "matic" can appear in both) ──
    ("Household",     ["detergent", "washing powder", "laundry",
                       "dishwash", "floor cleaner", "toilet cleaner",
                       "fabric softener",
                       "surf excel", "ariel", "tide plus", "tide natural",
                       "rin advanced", "ghadi", "henko", "more light detergent",
                       "presto! active wash", "presto! total wash",
                       "mr white detergent"]),
    # ── Personal Care — product-type keywords first, brand fallbacks after ──
    ("Personal Care", ["toothpaste", "tooth paste", "oral care", "dental",
                       "shampoo", "conditioner", "hair fall", "hairfall",
                       "anti-dandruff", "keratin smooth", "hair repair",
                       "whitening toothpaste", "sensitivity protection",
                       "charcoal clean", "strong teeth", "max fresh",
                       "visible white", "complete oral", "herb'l", "herb'l neem",
                       "dant rakshak", "meswak", "red gel",
                       "himalaya complete care",
                       # known toothpaste/shampoo brands without product-type word
                       "colgate", "parodontax", "perfora", "close up toothpaste",
                       "plum coconut", "plum hibiscus", "plum avocado",
                       "de fabulous reviver", "tresemme", "clinic plus",
                       "dove hair", "dove intense", "dove shampoo",
                       "bare anatomy", "pilgrim", "himalaya gentle",
                       "naturali moisture", "dabur vatika", "pantene",
                       "l'oreal", "loreal"]),
    # ── Beverages — specific phrases first, generic last ────────────────────
    ("Beverages",     ["tea powder", "tea leaf", "tea gold", "tea premium",
                       "tea agni", "tea kanan", "ctc tea", "leaf tea",
                       "green tea", "black tea", "dust tea", "chai",
                       "instant coffee", "coffee powder", "coffee jar",
                       "coffee sachet", "coffee pouch", "roastery",
                       "nescafe", "nescafé", "bru instant",
                       "sleepy owl", "continental coffee", "tata coffee",
                       "bevzilla", "sunrise coffee",
                       "tata tea", "wagh bakri", "brooke bond", "red label",
                       "taj mahal tea", "nikunj", "cafe niloufer", "vikram tea",
                       "vedaka tea"]),
    # ── Snacks — biscuits, cookies, dry fruits ───────────────────────────────
    ("Snacks",        ["biscuit", "cookie", "cookies",
                       "marie gold", "bourbon", "hide and seek", "oreo",
                       "cream biscuit", "cashew cookie", "monaco",
                       "little hearts", "sunfeast", "unibic", "slurrp farm",
                       "good day cashew", "mom's magic", "parle g",
                       "parle krackjack", "britannia marie",
                       "dates", "raisins", "figs", "dry fruit", "dehydrated",
                       "medjool"]),
    # ── Spices ───────────────────────────────────────────────────────────────
    ("Spices",        ["masala", "spice",
                       "garam masala", "chilli powder", "turmeric powder",
                       "coriander powder", "biryani masala", "chicken masala",
                       "sabzi masala", "kitchen king", "achar masala",
                       "amchur", "chat masala", "meat masala",
                       "tata sampann", "pushp", "catch masala",
                       "eastern masala", "everest masala", "kilrr",
                       "maggi masala"]),
    # ── Fresh produce — always starts with "Fresh " or is a known fruit/veg ─
    ("Fresh",         ["fresh mango", "fresh banana", "fresh apple",
                       "fresh orange", "fresh pomegranate", "fresh pear",
                       "fresh sapota", "fresh dragon", "fresh mosambi",
                       "fresh coconut", "fresh water melon",
                       "fresh bhendi", "fresh onion", "fresh chilli",
                       "fresh tomato", "fresh potato", "fresh lemon",
                       "fresh coriander", "fresh beans", "fresh cabbage",
                       "fresh ginger", "fresh garlic", "fresh mushroom",
                       "fresh cucumber", "fresh beet", "fresh capsicum",
                       "peeled tomatoes", "vegetable mix", "fried onion",
                       "beet root spinach",
                       "fresh mini orange", "fresh tender coconut",
                       "dehydrated birista"]),
    # ── Grains ───────────────────────────────────────────────────────────────
    ("Grains",        ["basmati rice", "chakki atta", "toor dal", "chana dal",
                       "moong dal", "poha", "semolina", "wheat flour",
                       "oats", "cereal"]),
    # ── Dairy ────────────────────────────────────────────────────────────────
    ("Dairy",         ["milk", "butter", "ghee", "paneer", "dahi",
                       "curd", "cheese", "lassi", "yogurt",
                       "condensed milk", "milk powder", "fresh cream"]),
    # ── Oils ─────────────────────────────────────────────────────────────────
    ("Oils",          ["sunflower oil", "mustard oil", "groundnut oil",
                       "coconut oil", "olive oil", "rice bran oil",
                       "edible oil", "refined oil", "saffola", "fortune oil"]),
    # ── Broad single-word fallbacks (last resort) ────────────────────────────
    ("Beverages",     ["tea", "coffee"]),
    ("Personal Care", ["shampoo", "hair"]),
    ("Snacks",        ["biscuit", "cookie"]),
]

_KNOWN_CATEGORIES = {cat for cat, _ in _INFER_RULES}


def infer_category(product_name: str) -> str:
    """
    Map a real product name to one of the 9 FMCG categories.
    Returns 'Snacks' as a safe default if nothing matches.
    """
    nl = product_name.lower()
    for category, keywords in _INFER_RULES:
        if any(kw in nl for kw in keywords):
            return category
    return "Snacks"  # safe default


# ─────────────────────────────────────────────────
# Static category tree
# ─────────────────────────────────────────────────

CATEGORY_TREE: List[Tuple[str, Optional[str], bool, int]] = [
    # (name, parent_name, is_leaf, sort_order)
    # Flat structure — 9 leaf categories matching real-world FMCG supermarket aisles
    ("Dairy",         None, True, 1),
    ("Grains",        None, True, 2),
    ("Spices",        None, True, 3),
    ("Beverages",     None, True, 4),
    ("Oils",          None, True, 5),
    ("Snacks",        None, True, 6),
    ("Personal Care", None, True, 7),
    ("Household",     None, True, 8),
    ("Fresh",         None, True, 9),
]

# Per-category vocabulary for name assembly.
# Product types are kept short and Amazon-searchable (e.g. "Butter" not "Salted Butter").
CAT_VOCAB: Dict[str, Dict] = {
    "Dairy": {
        "brands": ["Amul","Mother Dairy","Nestlé","Britannia","Gowardhan","Heritage","Verka"],
        "types":  ["Butter","Ghee","Paneer","Dahi","Cheese","Milk Powder","Fresh Cream","Condensed Milk"],
        "sizes":  ["100g","200g","500g","1kg","500ml","1L"],
        "unit":   "Weight",
    },
    "Grains": {
        "brands": ["India Gate","Daawat","Fortune","Aashirvaad","Patanjali","Kohinoor","24 Mantra Organic"],
        "types":  ["Basmati Rice","Chakki Atta","Toor Dal","Chana Dal","Moong Dal","Poha","Oats","Semolina"],
        "sizes":  ["500g","1kg","2kg","5kg","10kg"],
        "unit":   "Weight",
    },
    "Spices": {
        "brands": ["MDH","Everest","Catch","Badshah","Eastern","Patanjali","Suhana"],
        "types":  ["Turmeric Powder","Red Chilli Powder","Garam Masala","Coriander Powder","Cumin Seeds","Biryani Masala","Black Pepper","Cardamom"],
        "sizes":  ["50g","100g","200g","500g"],
        "unit":   "Weight",
    },
    "Beverages": {
        "brands": ["Tata Tea","Wagh Bakri","Bru","Nescafé","Tropicana","Real","Maaza","Paper Boat","Lipton","Red Label"],
        "types":  ["Masala Tea","Instant Coffee","Mango Juice","Orange Juice","Green Tea","Filter Coffee","Coconut Water","Lemon Drink"],
        "sizes":  ["100g","250g","500g","200ml","1L","2L"],
        "unit":   "Weight",
    },
    "Oils": {
        "brands": ["Fortune","Saffola","Dhara","Sundrop","Patanjali","Gold Winner","Gemini"],
        "types":  ["Sunflower Oil","Mustard Oil","Groundnut Oil","Coconut Oil","Rice Bran Oil","Olive Oil"],
        "sizes":  ["500ml","1L","2L","5L"],
        "unit":   "Volume",
    },
    "Snacks": {
        "brands": ["Haldiram's","Lay's","Bingo","Britannia","Parle","Bikaji","Too Yumm","Balaji"],
        "types":  ["Aloo Bhujia","Potato Chips","Namkeen","Digestive Biscuits","Cream Biscuits","Makhana","Roasted Peanuts"],
        "sizes":  ["30g","100g","150g","200g","400g"],
        "unit":   "Weight",
    },
    "Personal Care": {
        "brands": ["Dove","Dettol","Colgate","Pantene","Nivea","Head & Shoulders","Lifebuoy","Himalaya","Mamaearth"],
        "types":  ["Soap","Shampoo","Toothpaste","Face Wash","Moisturizer","Hair Oil","Body Lotion","Deodorant","Sunscreen"],
        "sizes":  ["75g","100ml","200ml","300ml","400ml"],
        "unit":   "Volume",
    },
    "Household": {
        "brands": ["Surf Excel","Ariel","Vim","Harpic","Lizol","Good Knight","Dettol","Colin"],
        "types":  ["Detergent Powder","Liquid Detergent","Dishwash Bar","Toilet Cleaner","Floor Cleaner","Mosquito Repellent","Glass Cleaner","Fabric Softener"],
        "sizes":  ["500g","1kg","2kg","500ml","1L"],
        "unit":   "Weight",
    },
    "Fresh": {
        "brands": ["Fresho","BB Royal","Country Delight","Organic India","ITC Farmland"],
        "types":  ["Tomatoes","Onions","Potatoes","Spinach","Banana","Apple","Ginger","Garlic"],
        "sizes":  ["250g","500g","1kg"],
        "unit":   "Weight",
    },
}

DESC_TEMPLATES = [
    "Premium {ptype} by {brand}. Trusted quality, great value for everyday use.",
    "High-quality {ptype} from {brand}. Freshly packed, ready to use.",
    "Authentic {ptype} — {brand}'s finest. Ideal for the whole family.",
    "Carefully sourced {ptype} by {brand}. Consistent taste and reliable performance.",
    "Genuine {ptype} from {brand}. India's trusted FMCG brand for decades.",
]

REVIEW_POOLS = {
    "positive": [
        "Really happy with this product. Great quality and excellent value for money!",
        "Outstanding! Works exactly as described. Highly recommend.",
        "Five stars — exceeded expectations. Will definitely buy again.",
        "Superb quality, well-packed and very fresh on arrival.",
        "Brilliant product. Consistent quality as always from this brand.",
        "Love it! Has become a weekly staple. Thank you!",
        "Fantastic quality. Worth every rupee. Zero complaints.",
        "Genuine product, great price. Delivery was on time too.",
        "Top-notch quality. Impressed with the packaging and freshness.",
        "Perfect as described. Will keep ordering this regularly.",
    ],
    "neutral": [
        "Decent product. Does the job as expected.",
        "Average quality but acceptable for the price.",
        "Product is as described. Delivery was fine. Nothing special.",
        "It's a regular item — nothing extraordinary but works well.",
        "Standard quality. Pricing seems fair for what you get.",
        "Okay product overall. Could be slightly better but acceptable.",
        "Got what I ordered. No issues with delivery or packaging.",
        "Serves the purpose. Quality is on par with the price.",
    ],
}

RATING_RANGES = {
    "positive": (4.0, 5.0),
    "neutral":  (3.0, 3.9),
}

# Master data: average days between repurchases by category.
# Treated as business-fed reference data — not computed from orders.
# Range (lo, hi) — a random int within the range is assigned per product.
AVG_USAGE_DAYS_BY_CATEGORY: Dict[str, Tuple[int, int]] = {
    "Dairy":         (7,  14),
    "Grains":        (25, 35),
    "Spices":        (60, 90),
    "Beverages":     (15, 25),
    "Oils":          (40, 50),
    "Snacks":        (10, 18),
    "Personal Care": (40, 70),
    "Household":     (30, 50),
    "Fresh":         (3,  7),
}

# Realistic price bounds per category (min_inr, max_inr) for clipping GAN output.
_CATEGORY_PRICE_BOUNDS: Dict[str, Tuple[float, float]] = {
    "Dairy":         (20.0,  700.0),
    "Grains":        (40.0,  800.0),
    "Spices":        (30.0,  500.0),
    "Beverages":     (20.0,  600.0),
    "Oils":          (80.0,  900.0),
    "Snacks":        (10.0,  250.0),
    "Personal Care": (20.0, 1500.0),
    "Household":     (30.0,  800.0),
    "Fresh":         (10.0,  300.0),
}


def _extract_brand(product_name: str) -> str:
    """Extract the brand from the first word(s) of the product name."""
    name = product_name.strip()
    # "Amazon Brand - Presto! ..." → "Amazon Brand - Presto!"
    m = re.match(r"(Amazon Brand\s*-\s*\S+)", name, re.IGNORECASE)
    if m:
        return m.group(1)
    # "Fresh Mango..." → no brand (fresh produce)
    if name.lower().startswith("fresh "):
        return ""
    # First word is usually the brand
    return name.split()[0] if name else ""


def _extract_size_label(product_name: str) -> str:
    """
    Extract the last size token from a product name.
    E.g. "Colgate Total 300gm (2 x 150gm)" → "300gm"
         "Tata Tea Gold 1kg" → "1kg"
    Falls back to "1 unit".
    """
    m = re.search(r"(\d+(?:\.\d+)?\s*(?:kg|g|gm|gms|ml|l|ltr|pcs?|count|sachet)s?)\b",
                  product_name, re.IGNORECASE)
    return m.group(1).strip() if m else "1 unit"


TITLE_TEMPLATES = {
    "positive": [
        "Excellent product!","Highly recommended","Great value for money",
        "Loved it!","Very satisfied","Top quality","Will buy again","Superb!",
    ],
    "neutral": [
        "Decent product","Average quality","Okay for the price",
        "Nothing special","Gets the job done","Acceptable","Fair quality","Could be better",
    ],
}


def _slugify(text: str) -> str:
    """Convert a name to a URL-friendly slug."""
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9\s-]", "", text)
    text = re.sub(r"[\s]+", "-", text)
    return text


def _parse_size_to_float(size_str: str) -> float:
    """Extract numeric part from size strings like '500g', '1L', '24 count'."""
    m = re.match(r"([\d.]+)", size_str.strip())
    return float(m.group(1)) if m else 1.0


# ─────────────────────────────────────────────────
# CatalogPostprocessor
# ─────────────────────────────────────────────────

class CatalogPostprocessor:
    """Converts raw CTGAN DataFrames into syncartiq_ecommerce-schema instances."""

    def __init__(self, seed: int = 42) -> None:
        self._rng = random.Random(seed)
        self._categories: List[Category] = []
        self._name_to_id:  Dict[str, str] = {}
        self._leaf_cat_ids: List[str] = []

    # ──────────────────────────────────────────
    # Categories
    # ──────────────────────────────────────────

    def build_categories(self) -> List[Category]:
        self._categories  = []
        self._name_to_id  = {}
        self._leaf_cat_ids = []
        now = datetime.utcnow()

        # Assign level to root categories first, then leaves
        level_map: Dict[str, int] = {}

        for cat_name, parent_name, is_leaf, sort_order in CATEGORY_TREE:
            cat_id    = f"CAT-{uuid.uuid4().hex[:8].upper()}"
            parent_id = self._name_to_id.get(parent_name) if parent_name else None
            level     = 1 if parent_name is None else 2

            level_map[cat_name] = level
            slug      = _slugify(cat_name)
            path      = cat_name if not parent_name else f"{parent_name} > {cat_name}"
            code      = "CAT-" + slug.upper().replace("-", "_")[:20]

            img_slug  = slug
            image_url = f"https://images.fmcg-placeholder.com/categories/{img_slug}.jpg"

            self._categories.append(Category(
                category_id        = cat_id,
                category_code      = code,
                category_name      = cat_name,
                category_slug      = slug,
                parent_category_id = parent_id,
                is_leaf            = is_leaf,
                level              = level,
                path               = path,
                description        = f"Browse our {cat_name} collection.",
                image_url          = image_url,
                is_active          = True,
                sort_order         = sort_order,
                created_at         = now,
                updated_at         = now,
            ))
            self._name_to_id[cat_name] = cat_id
            if is_leaf:
                self._leaf_cat_ids.append(cat_id)

        return self._categories

    # ──────────────────────────────────────────
    # Products
    # ──────────────────────────────────────────

    def build_products(self, raw_df: pd.DataFrame) -> List[Product]:
        """
        Build Product instances from a DataFrame that contains:
          - product_name        (real name from amazon_product_images.csv)
          - amazon_image_url    (Amazon CDN URL to download)
          - category_name       (inferred by catalog_generator)
          - price_inr           (GAN-generated, clipped to category bounds)
          - stock_value         (GAN-generated, clipped 0–500)
        """
        if not self._name_to_id:
            raise RuntimeError("Call build_categories() before build_products().")

        now   = datetime.utcnow()
        total = len(raw_df)
        logger.info("Assembling %d products (downloading images → GCS) …", total)

        products: List[Product] = []
        for i, (_, row) in enumerate(raw_df.iterrows(), 1):
            product_name  = str(row.get("product_name", f"Product {i}")).strip()
            amazon_url    = str(row.get("amazon_image_url", "")).strip()
            cat_name      = str(row.get("category_name", "Snacks")).strip()

            cat_id = self._name_to_id.get(cat_name) or self._rng.choice(self._leaf_cat_ids)

            # ── Numeric attributes from GAN (clipped to realistic ranges) ──
            price_bounds = _CATEGORY_PRICE_BOUNDS.get(cat_name, (20.0, 1500.0))
            price     = float(np.clip(float(row.get("price_inr", 150)), *price_bounds))
            price     = round(price, 2)
            mrp       = round(price * self._rng.uniform(1.05, 1.25), 2)
            stock_val = int(np.clip(int(round(float(row.get("stock_value", 50)))), 0, 500))

            if stock_val == 0:
                stock_status = "out_of_stock"
            elif stock_val <= 20:
                stock_status = "low_stock"
            else:
                stock_status = "in_stock"

            # ── Derive fields from real product name ────────────────────────
            brand      = _extract_brand(product_name)
            brand_code = re.sub(r"[^A-Z0-9]", "", brand.upper())[:10] or "NOBRAND"
            slug       = _slugify(product_name) + "-" + uuid.uuid4().hex[:6]
            pkg_unit   = "Volume" if cat_name == "Oils" else "Weight"
            pkg_value  = _parse_size_to_float(product_name)

            usage_lo, usage_hi = AVG_USAGE_DAYS_BY_CATEGORY.get(cat_name, (20, 45))
            avg_usage_days = self._rng.randint(usage_lo, usage_hi)

            desc  = f"Genuine {product_name} — trusted quality, great value for everyday use."
            short = product_name[:120]

            # ── Download Amazon image → upload to GCS ───────────────────────
            logger.info("  [%d/%d] %s", i, total, product_name[:70])
            image_url = image_resolver.get_image_url(product_name, amazon_url) if amazon_url else ""

            products.append(Product(
                product_id          = f"PRD-{uuid.uuid4().hex[:10].upper()}",
                product_code        = f"PC-{uuid.uuid4().hex[:8].upper()}",
                sku                 = f"SKU-{brand_code}-{uuid.uuid4().hex[:6].upper()}",
                product_name        = product_name,
                product_slug        = slug,
                product_description = desc,
                short_description   = short,
                product_image       = image_url,
                brand_name          = brand,
                brand_code          = brand_code,
                category_id         = cat_id,
                price_inr           = price,
                mrp_inr             = mrp,
                currency_code       = "INR",
                stock_status        = stock_status,
                stock_value         = stock_val,
                package_unit        = pkg_unit,
                package_value       = pkg_value,
                unit_display_label  = _extract_size_label(product_name),
                avg_usage_days      = avg_usage_days,
                average_rating      = 0.0,
                review_count        = 0,
                is_active           = True,
                is_searchable       = True,
                is_featured         = self._rng.random() < 0.1,
                meta_title          = product_name,
                meta_description    = short,
                created_at          = now,
                updated_at          = now,
            ))

            if i % 20 == 0 or i == total:
                logger.info("  --- %d / %d products assembled ---", i, total)

        return products

    # ──────────────────────────────────────────
    # Reviews
    # ──────────────────────────────────────────

    def build_reviews(
        self,
        raw_df:    pd.DataFrame,
        products:  List[Product],
        app_users: List,          # List[AppUser] — passed from order pipeline
        min_rev:   int = 5,
        max_rev:   int = 10,
    ) -> List[ProductReview]:
        reviews: List[ProductReview] = []
        raw_records = raw_df.to_dict("records")
        self._rng.shuffle(raw_records)

        reviewer_names = self._reviewer_pool()
        user_ids = [u.app_user_id for u in app_users] if app_users else []

        now = datetime.utcnow()
        idx = 0
        for product in products:
            n = self._rng.randint(min_rev, max_rev)
            for _ in range(n):
                if idx >= len(raw_records):
                    idx = 0

                row       = raw_records[idx]; idx += 1
                sentiment = str(row.get("sentiment", "positive")).strip().lower()
                if sentiment not in ("positive", "neutral"):
                    sentiment = "neutral"

                days_ago   = int(np.clip(round(float(row.get("days_ago", 180))), 1, 1095))
                created_at = now - timedelta(days=days_ago)

                review_text  = self._build_review_text(product, sentiment)
                review_title = self._rng.choice(TITLE_TEMPLATES[sentiment])
                lo, hi       = RATING_RANGES[sentiment]
                rating        = round(self._rng.uniform(lo, hi), 1)
                is_verified   = self._rng.random() < 0.4
                app_user_id   = self._rng.choice(user_ids) if user_ids else None

                reviews.append(ProductReview(
                    review_id         = f"REV-{uuid.uuid4().hex[:10].upper()}",
                    product_id        = product.product_id,
                    app_user_id       = app_user_id,
                    reviewed_by       = self._rng.choice(reviewer_names),
                    review_title      = review_title,
                    review_text       = review_text,
                    rating            = rating,
                    sentiment         = sentiment,
                    is_verified_buyer = is_verified,
                    is_approved       = True,
                    review_source     = "web",
                    created_at        = created_at,
                    updated_at        = created_at,
                ))

        return reviews

    def update_product_ratings(
        self,
        products: List[Product],
        reviews:  List[ProductReview],
    ) -> None:
        """Compute average_rating and review_count per product and update in-place."""
        from collections import defaultdict
        rating_map: Dict[str, List[float]] = defaultdict(list)
        for r in reviews:
            rating_map[r.product_id].append(r.rating)

        for p in products:
            ratings = rating_map.get(p.product_id, [])
            p.review_count  = len(ratings)
            p.average_rating = round(sum(ratings) / len(ratings), 2) if ratings else 0.0

    # ──────────────────────────────────────────
    # Helpers
    # ──────────────────────────────────────────

    def _snap_category(self, raw_name: str) -> str:
        raw_lower = raw_name.lower()
        for known in CAT_VOCAB:
            if known.lower() == raw_lower:
                return known
        raw_tokens = set(raw_lower.split())
        best, best_score = None, -1.0
        for known in CAT_VOCAB:
            known_tokens = set(known.lower().split())
            intersection = raw_tokens & known_tokens
            union        = raw_tokens | known_tokens
            score        = len(intersection) / max(len(union), 1)
            if score > best_score:
                best, best_score = known, score
        if best and best_score > 0.0:
            return best
        for known in CAT_VOCAB:
            if raw_lower in known.lower() or known.lower() in raw_lower:
                return known
        return self._rng.choice(list(CAT_VOCAB.keys()))

    def _build_review_text(self, product: Product, sentiment: str) -> str:
        name_parts = product.product_name.split()
        brand      = name_parts[0] if name_parts else "this brand"
        ptype      = " ".join(name_parts[1:-1]) if len(name_parts) > 2 else product.product_name
        base = self._rng.choice(REVIEW_POOLS[sentiment])
        return base.replace("this product", f"this {ptype}").replace("this brand", brand)

    def _reviewer_pool(self) -> List[str]:
        first = [
            "Arun","Vikram","Rahul","Priya","Sunita","Deepa","Kavya","Ananya",
            "Manoj","Rohit","Sneha","Divya","Sanjay","Arjun","Amit","Neha",
            "Pooja","Shweta","Gaurav","Harsh","Ritu","Swati","Pankaj","Deepak",
            "Vinay","Meena","Nita","Rekha","Suresh","Sachin","Kiran","Anjali",
            "Pallavi","Manish","Rakesh","Nandita","Preeti","Jyoti","Vivek","Dhruv",
        ]
        last = [
            "Sharma","Patel","Singh","Verma","Kumar","Gupta","Mehta","Joshi",
            "Nair","Reddy","Iyer","Malhotra","Banerjee","Rao","Pillai","Menon",
            "Sinha","Pandey","Tiwari","Mishra","Saxena","Kapoor","Chauhan","Yadav",
            "Agarwal","Shah","Chaudhary","Dubey","Tripathi","Shukla","Srivastava",
        ]
        return [f"{self._rng.choice(first)} {self._rng.choice(last)}" for _ in range(400)]
