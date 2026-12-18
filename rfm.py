"""Pure pandas logic: validation, RFM scoring, segment rules, aggregates. No LLM here."""
import json
import numpy as np
import pandas as pd

REQUIRED = ["customer_id", "city_tier", "last_purchase_date", "orders_12m", "spend_12m", "top_category"]
SEGMENTS = ["Champions", "Loyal", "At Risk", "Lost"]
SMALL_SEGMENT = 5  # fewer customers than this => low-confidence persona


class DataError(ValueError):
    """Raised with a user-friendly message for a wrong or empty file."""


def validate(df):
    if df is None or df.empty:
        raise DataError("The file is empty. Please upload customer_purchases.csv with data rows.")
    df = df.copy()
    df.columns = df.columns.str.strip().str.lower()
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise DataError(f"Wrong file: missing column(s) {', '.join(missing)}. Required: {', '.join(REQUIRED)}.")
    df["last_purchase_date"] = pd.to_datetime(df["last_purchase_date"], errors="coerce")
    for c in ("orders_12m", "spend_12m"):
        df[c] = pd.to_numeric(df[c], errors="coerce")
    bad = df[["last_purchase_date", "orders_12m", "spend_12m"]].isna().any(axis=1)
    dropped = int(bad.sum())
    df = df[~bad].reset_index(drop=True)
    if df.empty:
        raise DataError("No valid rows: dates or numbers could not be read.")
    if (df["orders_12m"] < 0).any() or (df["spend_12m"] < 0).any():
        raise DataError("orders_12m and spend_12m must not be negative.")
    return df, dropped


def _score(series, higher_is_better=True):
    """1-5 score from rank position (ties share the average rank)."""
    n = len(series)
    pct = series.rank(method="average") / n
    s = np.ceil(pct * 5).clip(1, 5).astype(int)
    return s if higher_is_better else 6 - s


def assign_segment(r, f, m, orders):
    """Fixed rules, checked in this order."""
    if orders == 0:
        return "Lost"                       # never bought in 12 months
    if r >= 4 and f >= 4 and m >= 4:
        return "Champions"
    if r <= 2 and f <= 2:
        return "Lost"
    if r <= 2:
        return "At Risk"                    # used to buy often, gone quiet
    return "Loyal"                          # recent (R>=3) and not a Champion


def compute_rfm(df):
    df = df.copy()
    ref = df["last_purchase_date"].max() + pd.Timedelta(days=1)
    df["recency_days"] = (ref - df["last_purchase_date"]).dt.days
    df["R"] = _score(df["recency_days"], higher_is_better=False)
    df["F"] = _score(df["orders_12m"])
    df["M"] = _score(df["spend_12m"])
    zero = df["orders_12m"] == 0
    df.loc[zero, ["F", "M"]] = 1
    df["segment"] = [assign_segment(r, f, m, o) for r, f, m, o in zip(df["R"], df["F"], df["M"], df["orders_12m"])]
    return df


def segment_aggregates(df):
    """One dict per segment: ONLY aggregate numbers, never customer rows."""
    total, total_spend = len(df), float(df["spend_12m"].sum())
    out = {}
    for seg in SEGMENTS:
        g = df[df["segment"] == seg]
        if g.empty:
            continue
        top = g["top_category"].value_counts()
        tiers = (g["city_tier"].value_counts(normalize=True) * 100).round(0).astype(int)
        out[seg] = {
            "segment": seg,
            "customers": int(len(g)),
            "share_of_customers_pct": round(len(g) / total * 100, 1),
            "avg_days_since_last_purchase": round(float(g["recency_days"].mean()), 0),
            "avg_orders_12m": round(float(g["orders_12m"].mean()), 1),
            "avg_spend_12m_inr": round(float(g["spend_12m"].mean()), 0),
            "total_spend_12m_inr": round(float(g["spend_12m"].sum()), 0),
            "share_of_total_spend_pct": round(float(g["spend_12m"].sum()) / total_spend * 100, 1) if total_spend else 0.0,
            "most_common_category": str(top.index[0]),
            "category_mix_pct": {k: int(round(v / len(g) * 100)) for k, v in top.head(3).items()},
            "city_tier_mix_pct": {k: int(v) for k, v in tiers.items()},
            "customers_with_zero_orders": int((g["orders_12m"] == 0).sum()),
            "low_sample_warning": bool(len(g) < SMALL_SEGMENT),
        }
    return out


def assert_aggregate_only(prompt_text, df):
    """Guard: refuse to send if any customer_id appears in the prompt."""
    for cid in df["customer_id"].astype(str):
        if cid in prompt_text:
            raise RuntimeError("Blocked: a customer_id was found in the prompt. Only aggregates may be sent.")
