"""
Synthetic dealer used-vehicle inventory data generator.

Mimics the kind of data a vAuto-style inventory management platform would
expose to a dealer: unit-level inventory with list price, a market/comp
price benchmark, appraisal value, aging, and sale outcomes.
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta

SEGMENTS = {
    "SUV": {
        "models": [
            ("Toyota", "RAV4"), ("Honda", "CR-V"), ("Ford", "Escape"),
            ("Chevrolet", "Equinox"), ("Jeep", "Grand Cherokee"),
            ("Hyundai", "Tucson"), ("Kia", "Sportage"), ("Nissan", "Rogue"),
        ],
        "base_price": (24000, 38000),
    },
    "Sedan": {
        "models": [
            ("Toyota", "Camry"), ("Honda", "Accord"), ("Nissan", "Altima"),
            ("Hyundai", "Sonata"), ("Kia", "K5"), ("Chevrolet", "Malibu"),
        ],
        "base_price": (18000, 29000),
    },
    "Truck": {
        "models": [
            ("Ford", "F-150"), ("Chevrolet", "Silverado 1500"),
            ("Ram", "1500"), ("Toyota", "Tacoma"), ("GMC", "Sierra 1500"),
        ],
        "base_price": (28000, 48000),
    },
    "Minivan": {
        "models": [
            ("Honda", "Odyssey"), ("Chrysler", "Pacifica"),
            ("Toyota", "Sienna"), ("Kia", "Carnival"),
        ],
        "base_price": (26000, 37000),
    },
}

TRIMS = ["Base", "LX", "EX", "SE", "SEL", "Limited", "Sport", "Premium"]


def _rand_vin(rng):
    chars = "ABCDEFGHJKLMNPRSTUVWXYZ0123456789"
    return "".join(rng.choice(list(chars), size=17))


def generate_inventory(n=650, seed=42, as_of=None):
    """Generate a synthetic snapshot of dealer used-vehicle inventory.

    Each row is one VIN. Some units are still in stock, some have sold.
    Pricing is generated with an intentional, learnable relationship to
    market comp price and aging so the dashboard has real signal to find.
    """
    rng = np.random.default_rng(seed)
    as_of = as_of or datetime(2026, 7, 1)

    rows = []
    segment_names = list(SEGMENTS.keys())

    for i in range(n):
        segment = rng.choice(segment_names, p=[0.40, 0.28, 0.22, 0.10])
        make, model = SEGMENTS[segment]["models"][
            rng.integers(0, len(SEGMENTS[segment]["models"]))
        ]
        lo, hi = SEGMENTS[segment]["base_price"]
        year = int(rng.integers(2019, 2025))
        age_factor = (2026 - year) * 0.055
        market_price = float(rng.uniform(lo, hi)) * (1 - age_factor)
        market_price = max(market_price, 9000)

        # dealer's list price deviates from market comp price.
        # Build in a deliberate pricing-discipline problem: SUVs skew
        # overpriced, trucks skew underpriced -- something the dashboard
        # should surface.
        if segment == "SUV":
            price_gap_pct = rng.normal(0.045, 0.06)
        elif segment == "Truck":
            price_gap_pct = rng.normal(-0.02, 0.05)
        else:
            price_gap_pct = rng.normal(0.0, 0.045)

        list_price = market_price * (1 + price_gap_pct)

        acquisition_cost = market_price * rng.uniform(0.78, 0.90)
        appraisal_value = acquisition_cost * rng.uniform(0.98, 1.08)

        # days in inventory correlates with how overpriced a unit is
        base_days = rng.gamma(shape=2.2, scale=14)
        overprice_penalty = max(price_gap_pct, 0) * 260
        days_in_inventory = int(max(1, base_days + overprice_penalty))

        acquired_date = as_of - timedelta(days=days_in_inventory)

        # sale probability drops the longer something sits overpriced
        sell_prob = np.clip(0.75 - price_gap_pct * 2.2 - days_in_inventory / 400, 0.05, 0.95)
        is_sold = rng.random() < sell_prob and days_in_inventory > 8

        status = "Sold" if is_sold else "In Stock"
        sale_price = None
        sale_date = None
        days_to_sell = None
        if is_sold:
            days_to_sell = int(min(days_in_inventory, rng.uniform(5, days_in_inventory)))
            sale_price = list_price * rng.uniform(0.94, 0.995)
            sale_date = acquired_date + timedelta(days=days_to_sell)
            days_in_inventory = days_to_sell

        rows.append({
            "vin": _rand_vin(rng),
            "segment": segment,
            "make": make,
            "model": model,
            "trim": rng.choice(TRIMS),
            "year": year,
            "mileage": int(rng.uniform(8000, 15000) * (2026 - year) + rng.uniform(-3000, 3000)),
            "acquired_date": acquired_date.date(),
            "acquisition_cost": round(acquisition_cost, 2),
            "appraisal_value": round(appraisal_value, 2),
            "market_comp_price": round(market_price, 2),
            "list_price": round(list_price, 2),
            "days_in_inventory": days_in_inventory,
            "status": status,
            "sale_price": round(sale_price, 2) if sale_price else None,
            "sale_date": sale_date.date() if sale_date else None,
            "dealer_lot": rng.choice(["Main Lot", "Overflow Lot", "Satellite - Marietta"], p=[0.55, 0.30, 0.15]),
        })

    df = pd.DataFrame(rows)
    df["price_to_market_pct"] = (df["list_price"] / df["market_comp_price"] - 1) * 100
    df["gross_profit"] = np.where(
        df["status"] == "Sold",
        df["sale_price"] - df["acquisition_cost"],
        np.nan,
    )

    def aging_bucket(d):
        if d <= 15:
            return "0-15 days"
        elif d <= 30:
            return "16-30 days"
        elif d <= 45:
            return "31-45 days"
        elif d <= 60:
            return "46-60 days"
        return "60+ days"

    df["aging_bucket"] = df["days_in_inventory"].apply(aging_bucket)

    def price_position(pct):
        if pct > 3:
            return "Overpriced"
        elif pct < -3:
            return "Underpriced"
        return "At Market"

    df["price_position"] = df["price_to_market_pct"].apply(price_position)

    return df


if __name__ == "__main__":
    df = generate_inventory()
    print(df.shape)
    print(df.head())
    print(df["status"].value_counts())
    print(df["price_position"].value_counts())
