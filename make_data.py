"""Generates the SYNTHETIC sample dataset (no real customers). Run: python make_data.py"""
import numpy as np, pandas as pd
rng = np.random.default_rng(58)
end = pd.Timestamp("2026-12-15")
cats = ["Groceries", "Electronics", "Fashion", "Home & Kitchen", "Beauty", "Books"]
rows = []
# (share, recency-days range, orders range, avg order value range)
profiles = [(0.20, (1, 30), (14, 30), (900, 2200)),    # engaged high spenders
            (0.30, (5, 90), (6, 14), (500, 1400)),     # steady
            (0.25, (120, 260), (5, 12), (500, 1500)),  # gone quiet
            (0.25, (200, 360), (1, 3), (200, 900))]    # inactive
n = 240; i = 1
for share, (r0, r1), (o0, o1), (a0, a1) in profiles:
    for _ in range(int(n * share)):
        orders = int(rng.integers(o0, o1 + 1))
        rows.append(dict(customer_id=f"CUST-{i:04d}",
                         city_tier=f"Tier {rng.choice([1, 2, 3], p=[.4, .35, .25])}",
                         last_purchase_date=(end - pd.Timedelta(days=int(rng.integers(r0, r1 + 1)))).date(),
                         orders_12m=orders,
                         spend_12m=int(orders * rng.integers(a0, a1 + 1)),
                         top_category=rng.choice(cats)))
        i += 1
df = pd.DataFrame(rows)
# edge cases: customers with zero orders
for k in range(3):
    df.loc[len(df)] = [f"CUST-{i:04d}", "Tier 3", (end - pd.Timedelta(days=330 + k)).date(), 0, 0, "Books"]; i += 1
df.sample(frac=1, random_state=1).to_csv("data/customer_purchases.csv", index=False)
print(len(df), "rows written")
