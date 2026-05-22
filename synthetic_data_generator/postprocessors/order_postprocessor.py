"""
OrderPostprocessor

Takes raw CTGAN DataFrames and produces fully-formed dataclass instances
for: AppUser, CustomerProfile, CustomerAddress, Order, OrderItem, OrderStatusHistory.

All output matches the syncartiq_ecommerce BigQuery schema directly —
no intermediate ETL step required.
"""

import logging
import random
import re
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Set, Tuple

import numpy as np
import pandas as pd

from models.schemas import (
    AppUser, CustomerProfile, CustomerAddress,
    Order, OrderItem, OrderStatusHistory, Product,
)

logger = logging.getLogger(__name__)


def _hash_password(plain: str) -> str:
    """Hash a plain-text password with bcrypt (compatible with backend security.py)."""
    try:
        import bcrypt as _bcrypt
        return _bcrypt.hashpw(plain.encode("utf-8"), _bcrypt.gensalt()).decode("utf-8")
    except ImportError:
        try:
            from passlib.context import CryptContext
            return CryptContext(schemes=["bcrypt"], deprecated="auto").hash(plain)
        except ImportError:
            logger.warning("bcrypt not installed — seed user passwords will NOT be hashed.")
            return plain

# ─────────────────────────────────────────────────
# Domain constants
# ─────────────────────────────────────────────────

# payment_method_code values (must match payment_methods reference table)
VALID_PAYMENT_CODES = {
    "UPI", "CREDIT_CARD", "DEBIT_CARD", "NET_BANKING", "COD", "WALLET",
}
PAYMENT_CODE_MAP = {
    "UPI":             "UPI",
    "CreditCard":      "CREDIT_CARD",
    "DebitCard":       "DEBIT_CARD",
    "NetBanking":      "NET_BANKING",
    "CashOnDelivery":  "COD",
    "Wallet":          "WALLET",
}

# shipping_method_code values (must match shipping_methods reference table)
VALID_SHIPPING_CODES = {"STANDARD", "EXPRESS", "SAME_DAY"}
SHIPPING_CODE_MAP = {
    "Standard":  "STANDARD",
    "Express":   "EXPRESS",
    "SameDay":   "SAME_DAY",
}

VALID_ORDER_STATUS   = {"delivered", "cancelled", "returned", "partially_returned", "processing", "shipped"}
VALID_PAYMENT_STATUS = {"paid", "pending", "failed", "refunded"}

DELIVERY_SURCHARGE = {"STANDARD": 0, "EXPRESS": 50, "SAME_DAY": 100}
BASE_SHIPPING_FEE  = 50
GST_RATE           = 0.18

# ─────────────────────────────────────────────────
# Name / location pools
# ─────────────────────────────────────────────────

FIRST_M = [
    "Arun","Vikram","Rahul","Manoj","Ranjit","Suresh","Rohit","Sanjay","Arjun",
    "Amit","Rajesh","Vikas","Nikhil","Abhishek","Kiran","Vinay","Gaurav","Harsh",
    "Sachin","Dinesh","Anand","Pankaj","Deepak","Manish","Rakesh","Naresh",
    "Mahesh","Ramesh","Sunil","Anil","Kapil","Vivek","Yogesh","Dhruv","Akash",
]
FIRST_F = [
    "Priya","Sunita","Deepa","Kavya","Ananya","Meena","Nita","Rekha","Pooja",
    "Shweta","Sneha","Divya","Geeta","Ritu","Mamta","Sonal","Komal","Neha",
    "Smita","Chetna","Anjali","Pallavi","Nandita","Swati","Vandana","Preeti",
    "Jyoti","Usha","Sushma","Poonam","Lata","Sarla","Veena","Asha","Nisha",
]
LAST_NAMES = [
    "Sharma","Patel","Singh","Verma","Kumar","Gupta","Mehta","Joshi","Nair",
    "Reddy","Iyer","Malhotra","Banerjee","Ghosh","Chopra","Rao","Pillai","Menon",
    "Sinha","Pandey","Tiwari","Mishra","Saxena","Kapoor","Chauhan","Yadav",
    "Agarwal","Garg","Shah","Chaudhary","Dubey","Tripathi","Shukla","Srivastava",
]
EMAIL_DOMAINS = ["gmail.com","yahoo.com","hotmail.com","outlook.com","rediffmail.com"]

TIER1_CITIES: List[Tuple[str, str, str]] = [
    ("Mumbai","Maharashtra","400001"),("Delhi","Delhi","110001"),
    ("Bangalore","Karnataka","560001"),("Chennai","Tamil Nadu","600001"),
    ("Kolkata","West Bengal","700001"),("Hyderabad","Telangana","500001"),
    ("Pune","Maharashtra","411001"),("Ahmedabad","Gujarat","380001"),
]
TIER2_CITIES: List[Tuple[str, str, str]] = [
    ("Jaipur","Rajasthan","302001"),("Surat","Gujarat","395001"),
    ("Lucknow","Uttar Pradesh","226001"),("Kanpur","Uttar Pradesh","208001"),
    ("Nagpur","Maharashtra","440001"),("Indore","Madhya Pradesh","452001"),
    ("Bhopal","Madhya Pradesh","462001"),("Visakhapatnam","Andhra Pradesh","530001"),
    ("Patna","Bihar","800001"),("Vadodara","Gujarat","390001"),
    ("Ghaziabad","Uttar Pradesh","201001"),("Coimbatore","Tamil Nadu","641001"),
]
TIER3_CITIES: List[Tuple[str, str, str]] = [
    ("Chandigarh","Chandigarh","160001"),("Kochi","Kerala","682001"),
    ("Mysuru","Karnataka","570001"),("Nashik","Maharashtra","422001"),
    ("Rajkot","Gujarat","360001"),("Agra","Uttar Pradesh","282001"),
    ("Varanasi","Uttar Pradesh","221001"),("Madurai","Tamil Nadu","625001"),
]
CITY_TIER_MAP = {"Tier1": TIER1_CITIES, "Tier2": TIER2_CITIES, "Tier3": TIER3_CITIES}
STREET_TYPES = ["Street","Road","Nagar","Colony","Sector","Block","Avenue","Lane","Residency"]

LOYALTY_STATUSES = ["bronze", "silver", "gold", "platinum"]

STAPLE_CATS = {
    "Grains & Pulses", "Cooking Oil", "Spices & Masalas", "Dairy & Eggs",
    "Sugar & Sweeteners", "Tea & Coffee", "Oral Care", "Bath & Body",
    "Laundry & Fabric Care", "Dish Wash", "Floor & Surface Cleaners",
}
PREMIUM_CATS = {
    "Skin Care", "Hair Care", "Baby Food & Formula",
    "Diapers & Wipes", "Baby Bath & Skin Care", "Health Drinks",
}


class OrderPostprocessor:
    """
    Converts raw CTGAN DataFrames into fully-formed Order-domain dataclass instances
    that map directly to the syncartiq_ecommerce BigQuery tables.
    """

    def __init__(
        self,
        products:    List[Product],
        order_years: int = 2,
        seed:        int = 42,
    ) -> None:
        self._products    = products
        self._order_years = order_years
        self._rng         = random.Random(seed)

        self._staple_pids:  List[str] = []
        self._premium_pids: List[str] = []
        self._regular_pids: List[str] = []
        self._all_pids:     List[str] = [p.product_id for p in products]
        self._price_map:    Dict[str, float] = {}
        self._product_map:  Dict[str, Product] = {p.product_id: p for p in products}

        for p in products:
            self._price_map[p.product_id] = p.price_inr
            pname = p.product_name.lower()
            staple_kws  = ["rice","dal","oil","masala","sugar","tea","soap","detergent","ghee","flour","atta"]
            premium_kws = ["serum","sunscreen","diaper","formula","pediasure","horlicks","boost","cerelac"]
            if any(kw in pname for kw in staple_kws):
                self._staple_pids.append(p.product_id)
            elif any(kw in pname for kw in premium_kws):
                self._premium_pids.append(p.product_id)
            else:
                self._regular_pids.append(p.product_id)

        if not self._staple_pids:  self._staple_pids  = self._all_pids
        if not self._premium_pids: self._premium_pids = self._all_pids
        if not self._regular_pids: self._regular_pids = self._all_pids

        self._order_counter = 1

    # ──────────────────────────────────────────
    # Seed users (real email+password accounts)
    # ──────────────────────────────────────────

    def build_seed_users_customers_addresses(
        self,
        seed_users: List[dict],
    ) -> Tuple[List[AppUser], List[CustomerProfile], List[CustomerAddress]]:
        """
        Create real AppUser + CustomerProfile + address rows for each entry in
        seed_users (read from SEED_USERS env var).

        Each dict must have 'email' and 'password'. Optional keys:
        'first_name', 'last_name'.

        Passwords are bcrypt-hashed so the backend can authenticate directly.
        """
        if not seed_users:
            return [], [], []

        app_users: List[AppUser]          = []
        profiles:  List[CustomerProfile]  = []
        addresses: List[CustomerAddress]  = []
        now = datetime.utcnow()

        for entry in seed_users:
            email      = entry["email"].strip().lower()
            first      = entry.get("first_name", email.split("@")[0].capitalize())
            last       = entry.get("last_name", "User")
            phone      = f"+91{self._rng.randint(7000000000, 9999999999)}"
            created_at = now - timedelta(days=self._rng.randint(180, 730))

            app_user_id = f"USR-{uuid.uuid4().hex[:10].upper()}"
            app_users.append(AppUser(
                app_user_id       = app_user_id,
                email             = email,
                email_normalized  = email.lower(),
                first_name        = first,
                last_name         = last,
                phone_number      = phone,
                password_hash     = _hash_password(entry["password"]),
                auth_provider     = "email",
                google_sub        = None,
                is_email_verified = True,
                is_active         = True,
                is_guest          = False,
                last_login_at     = now - timedelta(days=1),
                created_at        = created_at,
                updated_at        = now,
            ))

            customer_id   = f"CUST-{uuid.uuid4().hex[:10].upper()}"
            customer_code = f"CC-{uuid.uuid4().hex[:8].upper()}"

            seed_city_pool = [
                ("Mumbai","Maharashtra","400001"),("Delhi","Delhi","110001"),
                ("Bangalore","Karnataka","560001"),("Pune","Maharashtra","411001"),
                ("Chennai","Tamil Nadu","600001"),("Hyderabad","Telangana","500001"),
            ]
            n_addr = self._rng.randint(3, 5)
            addr_types = ["shipping", "billing"] + [
                self._rng.choice(["shipping", "billing"]) for _ in range(n_addr - 2)
            ]

            user_addrs: List[CustomerAddress] = []
            for idx_a, addr_type in enumerate(addr_types):
                city, state, base_postal = self._rng.choice(seed_city_pool)
                postal = str(int(base_postal) + self._rng.randint(0, 99)).zfill(6)
                street = f"No. {self._rng.randint(1,999)}, {self._rng.randint(1,50)} {self._rng.choice(STREET_TYPES)}"
                user_addrs.append(CustomerAddress(
                    address_id     = f"ADDR-{uuid.uuid4().hex[:10].upper()}",
                    customer_id    = customer_id,
                    address_type   = addr_type,
                    full_name      = f"{first} {last}",
                    phone_number   = phone,
                    company_name   = None,
                    address_line_1 = street,
                    address_line_2 = None,
                    landmark       = None,
                    city           = city,
                    state          = state,
                    postal_code    = postal,
                    country        = "India",
                    is_default     = (idx_a == 0),
                    is_active      = True,
                    created_at     = created_at,
                    updated_at     = now,
                ))

            addresses.extend(user_addrs)

            default_ship_id = next(
                (a.address_id for a in user_addrs if a.address_type == "shipping"),
                user_addrs[0].address_id,
            )
            default_bill_id = next(
                (a.address_id for a in user_addrs if a.address_type == "billing"),
                user_addrs[0].address_id,
            )

            profiles.append(CustomerProfile(
                customer_id                 = customer_id,
                app_user_id                 = app_user_id,
                customer_code               = customer_code,
                email                       = email,
                first_name                  = first,
                last_name                   = last,
                phone_number                = phone,
                date_of_birth               = None,
                default_shipping_address_id = default_ship_id,
                default_billing_address_id  = default_bill_id,
                marketing_opt_in            = True,
                loyalty_status              = "gold",
                created_at                  = created_at,
                updated_at                  = now,
            ))

            logger.info("Seed user created: %s (app_user_id=%s)", email, app_user_id)

        return app_users, profiles, addresses

    # ──────────────────────────────────────────
    # AppUsers + CustomerProfiles + Addresses
    # ──────────────────────────────────────────

    def build_users_customers_addresses(
        self,
        raw_df: pd.DataFrame,
    ) -> Tuple[List[AppUser], List[CustomerProfile], List[CustomerAddress]]:
        """
        One row from raw_df → one AppUser + one CustomerProfile + 1-3 addresses.
        Returns (app_users, customer_profiles, customer_addresses).
        """
        app_users:    List[AppUser]          = []
        profiles:     List[CustomerProfile]  = []
        addresses:    List[CustomerAddress]  = []
        used_emails:  Set[str]               = set()
        city_tiers    = raw_df.get("city_tier", pd.Series()).tolist()
        now           = datetime.utcnow()

        for i, (_, row) in enumerate(raw_df.iterrows()):
            gender = str(row.get("gender", "M")).strip()
            if gender not in ("M", "F"):
                gender = self._rng.choice(["M", "F"])

            first = self._rng.choice(FIRST_M if gender == "M" else FIRST_F)
            last  = self._rng.choice(LAST_NAMES)

            email = self._unique_email(first, last, used_emails)
            used_emails.add(email)
            phone = f"+91{self._rng.randint(7000000000, 9999999999)}"

            age_days   = int(np.clip(
                round(float(row.get("account_age_days", 1000))), 730, 1460
            ))
            created_at = now - timedelta(days=age_days)
            last_login = created_at + timedelta(days=self._rng.randint(1, age_days))

            # ── AppUser ──────────────────────────────
            app_user_id = f"USR-{uuid.uuid4().hex[:10].upper()}"
            app_users.append(AppUser(
                app_user_id       = app_user_id,
                email             = email,
                email_normalized  = email.lower(),
                first_name        = first,
                last_name         = last,
                phone_number      = phone,
                password_hash     = None,           # synthetic — no real auth
                auth_provider     = "email",
                google_sub        = None,
                is_email_verified = True,
                is_active         = True,
                is_guest          = False,
                last_login_at     = last_login,
                created_at        = created_at,
                updated_at        = now,
            ))

            # ── CustomerProfile ──────────────────────
            customer_id   = f"CUST-{uuid.uuid4().hex[:10].upper()}"
            customer_code = f"CC-{uuid.uuid4().hex[:8].upper()}"

            # Build addresses first so we can assign defaults
            tier = str(city_tiers[i]).strip() if i < len(city_tiers) else "Tier1"
            if tier not in CITY_TIER_MAP:
                tier = "Tier1"

            n_addr = self._rng.randint(3, 5)
            # Always at least one shipping and one billing; extras are shipping
            addr_types = ["shipping", "billing"] + [
                self._rng.choice(["shipping", "billing"]) for _ in range(n_addr - 2)
            ]

            city_pool = CITY_TIER_MAP[tier]
            user_addrs: List[CustomerAddress] = []
            for addr_type in addr_types:
                city, state, base_postal = self._rng.choice(city_pool)
                postal  = str(int(base_postal) + self._rng.randint(0, 99)).zfill(6)
                street  = f"No. {self._rng.randint(1, 999)}, {self._rng.randint(1, 50)} {self._rng.choice(STREET_TYPES)}"
                is_first = len(user_addrs) == 0

                addr = CustomerAddress(
                    address_id     = f"ADDR-{uuid.uuid4().hex[:10].upper()}",
                    customer_id    = customer_id,
                    address_type   = addr_type,
                    full_name      = f"{first} {last}",
                    phone_number   = phone,
                    company_name   = None,
                    address_line_1 = street,
                    address_line_2 = None,
                    landmark       = None,
                    city           = city,
                    state          = state,
                    postal_code    = postal,
                    country        = "India",
                    is_default     = is_first,
                    is_active      = True,
                    created_at     = created_at,
                    updated_at     = now,
                )
                user_addrs.append(addr)

            addresses.extend(user_addrs)

            default_ship_id = next(
                (a.address_id for a in user_addrs if a.address_type == "shipping"), user_addrs[0].address_id
            )
            default_bill_id = next(
                (a.address_id for a in user_addrs if a.address_type == "billing"), user_addrs[0].address_id
            )

            profiles.append(CustomerProfile(
                customer_id                 = customer_id,
                app_user_id                 = app_user_id,
                customer_code               = customer_code,
                email                       = email,
                first_name                  = first,
                last_name                   = last,
                phone_number                = phone,
                date_of_birth               = None,
                default_shipping_address_id = default_ship_id,
                default_billing_address_id  = default_bill_id,
                marketing_opt_in            = self._rng.random() < 0.6,
                loyalty_status              = self._rng.choice(LOYALTY_STATUSES),
                created_at                  = created_at,
                updated_at                  = now,
            ))

        return app_users, profiles, addresses

    # ──────────────────────────────────────────
    # Orders + Order Items + Status History
    # ──────────────────────────────────────────

    def build_orders_and_items(
        self,
        app_users:       List[AppUser],
        profiles:        List[CustomerProfile],
        addresses:       List[CustomerAddress],
        raw_orders_df:   pd.DataFrame,
        raw_items_df:    pd.DataFrame,
        min_orders:      int,
        max_orders:      int,
    ) -> Tuple[List[Order], List[OrderItem], List[OrderStatusHistory]]:

        # Build indices
        user_to_customer: Dict[str, str] = {p.app_user_id: p.customer_id for p in profiles}
        user_to_email:    Dict[str, str] = {u.app_user_id: u.email        for u in app_users}
        user_to_phone:    Dict[str, str] = {u.app_user_id: u.phone_number for u in app_users}

        cust_addrs: Dict[str, List[CustomerAddress]] = {}
        for addr in addresses:
            cust_addrs.setdefault(addr.customer_id, []).append(addr)

        order_pool = raw_orders_df.to_dict("records")
        item_pool  = raw_items_df.to_dict("records")
        self._rng.shuffle(order_pool)
        self._rng.shuffle(item_pool)

        order_idx = 0
        item_idx  = 0

        all_orders:   List[Order]               = []
        all_items:    List[OrderItem]           = []
        all_history:  List[OrderStatusHistory]  = []

        end_date   = datetime.utcnow()
        start_date = end_date - timedelta(days=365 * self._order_years)

        for app_user in app_users:
            customer_id = user_to_customer.get(app_user.app_user_id)
            if not customer_id:
                continue

            addrs          = cust_addrs.get(customer_id, [])
            shipping_addrs = [a for a in addrs if a.address_type == "shipping"] or addrs
            billing_addrs  = [a for a in addrs if a.address_type == "billing"]  or addrs

            n_orders    = self._rng.randint(min_orders, max_orders)
            order_dates = self._sample_dates(start_date, end_date, n_orders, order_pool, order_idx)

            for order_date in order_dates:
                ord_row = order_pool[order_idx % len(order_pool)]
                order_idx += 1

                order_id     = f"ORD-{uuid.uuid4().hex[:12].upper()}"
                order_number = f"SYN{self._order_counter:08d}"
                self._order_counter += 1

                raw_n = str(ord_row.get("n_items", "4")).strip()
                try:
                    n_items = int(float(raw_n))
                except (ValueError, TypeError):
                    n_items = 4
                n_items = int(np.clip(n_items, 3, 5))

                items = self._build_items(order_id, item_pool, item_idx, n_items, order_date)
                item_idx += n_items
                if not items:
                    continue

                # Snap and map codes
                raw_pay   = str(ord_row.get("payment_method", "UPI")).strip()
                pay_code  = PAYMENT_CODE_MAP.get(raw_pay, "UPI")

                raw_ship  = str(ord_row.get("delivery_method", "Standard")).strip()
                ship_code = SHIPPING_CODE_MAP.get(raw_ship, "STANDARD")

                order_status = self._rng.choices(
                    ["delivered", "cancelled", "returned", "partially_returned"],
                    weights=[70, 15, 10, 5],
                    k=1,
                )[0]

                pay_status = "paid" if order_status == "delivered" else "refunded"

                subtotal = round(sum(it.line_total_inr for it in items), 2)
                tax      = round(subtotal * GST_RATE, 2)
                shipping = self._calc_shipping(subtotal, ship_code)
                grand    = round(subtotal + tax + shipping, 2)

                ship_addr = self._rng.choice(shipping_addrs)
                bill_addr = self._rng.choice(billing_addrs)

                all_orders.append(Order(
                    order_id              = order_id,
                    order_number          = order_number,
                    customer_id           = customer_id,
                    app_user_id           = app_user.app_user_id,
                    checkout_session_id   = None,
                    order_date            = order_date,
                    order_status          = order_status,
                    shipping_address_id   = ship_addr.address_id,
                    billing_address_id    = bill_addr.address_id,
                    shipping_method_code  = ship_code,
                    payment_method_code   = pay_code,
                    payment_status        = pay_status,
                    currency_code         = "INR",
                    subtotal_amount       = subtotal,
                    tax_amount            = tax,
                    shipping_amount       = round(shipping, 2),
                    discount_amount       = 0.0,
                    grand_total           = grand,
                    customer_email        = user_to_email.get(app_user.app_user_id),
                    customer_phone_number = user_to_phone.get(app_user.app_user_id),
                    notes                 = None,
                    created_at            = order_date,
                    updated_at            = order_date,
                ))
                all_items.extend(items)

                # ── Status history ─────────────────────
                all_history.extend(
                    self._build_status_history(order_id, order_status, order_date)
                )

        return all_orders, all_items, all_history

    # ──────────────────────────────────────────
    # Internal helpers
    # ──────────────────────────────────────────

    def _build_items(
        self,
        order_id:   str,
        item_pool:  List[dict],
        idx:        int,
        n:          int,
        order_date: datetime,
    ) -> List[OrderItem]:
        items:    List[OrderItem] = []
        used_pids: Set[str] = set()

        for k in range(n):
            row = item_pool[(idx + k) % len(item_pool)]

            cat_type = str(row.get("category_type", "regular")).strip().lower()
            if cat_type == "staple":
                pool = self._staple_pids
            elif cat_type == "premium":
                pool = self._premium_pids
            else:
                pool = self._regular_pids

            available = [p for p in pool if p not in used_pids]
            if not available:
                available = [p for p in self._all_pids if p not in used_pids]
            if not available:
                continue

            pid = self._rng.choice(available)
            used_pids.add(pid)

            raw_qty = str(row.get("quantity", "1")).strip()
            try:
                qty = int(float(raw_qty))
            except (ValueError, TypeError):
                qty = 1
            qty = int(np.clip(qty, 1, 6))

            product    = self._product_map.get(pid)
            unit_price = round(self._price_map.get(pid, 100.0), 2)
            line_total = round(qty * unit_price, 2)

            items.append(OrderItem(
                order_item_id          = f"ITEM-{uuid.uuid4().hex[:12].upper()}",
                order_id               = order_id,
                product_id             = pid,
                sku                    = product.sku if product else None,
                product_name_snapshot  = product.product_name if product else "Unknown",
                brand_name_snapshot    = product.brand_name   if product else None,
                product_image_snapshot = product.product_image if product else None,
                package_unit_snapshot  = product.package_unit if product else None,
                package_value_snapshot = product.package_value if product else None,
                unit_price_inr         = unit_price,
                quantity               = qty,
                line_total_inr         = line_total,
                created_at             = order_date,
                updated_at             = order_date,
            ))

        return items

    def _build_status_history(
        self,
        order_id:     str,
        final_status: str,
        order_date:   datetime,
    ) -> List[OrderStatusHistory]:
        """Generate a plausible status progression for the order."""
        now     = datetime.utcnow()
        history = []

        progressions = {
            "delivered":         ["processing", "shipped", "delivered"],
            "cancelled":         ["processing", "cancelled"],
            "returned":          ["processing", "shipped", "delivered", "returned"],
            "partially_returned":["processing", "shipped", "delivered", "partially_returned"],
        }
        steps = progressions.get(final_status, ["processing", "delivered"])
        step_hours = max(1, int((now - order_date).total_seconds() / 3600 / len(steps)))

        prev_status = None
        for i, status in enumerate(steps):
            changed_at = order_date + timedelta(hours=step_hours * i)
            history.append(OrderStatusHistory(
                order_status_history_id = f"OSH-{uuid.uuid4().hex[:12].upper()}",
                order_id                = order_id,
                old_status              = prev_status,
                new_status              = status,
                changed_at              = changed_at,
                changed_by              = "system",
                remarks                 = None,
            ))
            prev_status = status

        return history

    def _sample_dates(
        self,
        start:      datetime,
        end:        datetime,
        n:          int,
        order_pool: List[dict],
        pool_idx:   int,
    ) -> List[datetime]:
        total_days = (end - start).days
        dates: List[datetime] = []
        for i in range(n):
            row = order_pool[(pool_idx + i) % len(order_pool)]
            raw_month = str(row.get("order_month", str(self._rng.randint(1, 12)))).strip()
            try:
                month = int(float(raw_month))
            except (ValueError, TypeError):
                month = self._rng.randint(1, 12)
            month = int(np.clip(month, 1, 12))
            years_back = self._rng.randint(0, self._order_years - 1)
            year       = end.date().year - years_back
            day        = self._rng.randint(1, 28)
            try:
                candidate = datetime(year, month, day,
                                     self._rng.randint(0, 23),
                                     self._rng.randint(0, 59))
            except ValueError:
                candidate = start + timedelta(days=self._rng.randint(0, total_days))
            candidate = max(start, min(end, candidate))
            dates.append(candidate)
        return sorted(dates)

    @staticmethod
    def _calc_shipping(subtotal: float, ship_code: str) -> float:
        surcharge = DELIVERY_SURCHARGE.get(ship_code, 0)
        base      = 0 if subtotal >= 500 else BASE_SHIPPING_FEE
        return float(base + surcharge)

    def _unique_email(self, first: str, last: str, used: Set[str]) -> str:
        base   = f"{first.lower()}.{last.lower()}"
        suffix = self._rng.randint(10, 999)
        email  = f"{base}{suffix}@{self._rng.choice(EMAIL_DOMAINS)}"
        while email in used:
            suffix += 1
            email   = f"{base}{suffix}@{self._rng.choice(EMAIL_DOMAINS)}"
        return email
