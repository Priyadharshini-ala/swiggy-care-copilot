
import os
import pandas as pd
import numpy as np

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(PROJECT_DIR, "data", "raw")
PROCESSED_DIR = os.path.join(PROJECT_DIR, "data", "processed")


def read_orders(path):
    return pd.read_csv(path)


def read_tickets(path):
    return pd.read_csv(path)


def audit_orders(df):
    report = {
        "rows": len(df),
        "columns": len(df.columns),
        "duplicate_order_ids": int(df["order_id"].duplicated().sum()),
        "missing_values": int(df.isnull().sum().sum())
    }
    return report


def clean_orders(df):
    df = df.copy()

    df = df.drop_duplicates(subset=["order_id"])

    df["customer_age"] = df["customer_age"].fillna(
        df["customer_age"].median()
    )

    df["restaurant_rating"] = df["restaurant_rating"].fillna(
        df["restaurant_rating"].median()
    )

    q1 = df["order_value_inr"].quantile(0.25)
    q3 = df["order_value_inr"].quantile(0.75)
    iqr = q3 - q1

    lower_limit = q1 - 1.5 * iqr
    upper_limit = q3 + 1.5 * iqr

    df["is_outlier"] = (
        (df["order_value_inr"] < lower_limit) |
        (df["order_value_inr"] > upper_limit)
    )

    return df


def build_features(df):
    df = df.copy()

    df["order_date"] = pd.to_datetime(df["order_date"])
    df["order_month"] = df["order_date"].dt.month
    df["order_dayofweek"] = df["order_date"].dt.dayofweek
    df["is_weekend"] = df["order_dayofweek"].isin([5, 6])

    df["delay_min"] = (
        df["actual_delivery_min"] - df["promised_eta_min"]
    )

    df["delay_ratio"] = (
        df["delay_min"] /
        df["promised_eta_min"].replace(0, np.nan)
    )

    df["value_per_item"] = (
        df["order_value_inr"] /
        df["items_count"].replace(0, np.nan)
    )

    bins = [-np.inf, 2, 5, 10, np.inf]
    labels = ["Very Short", "Short", "Medium", "Long"]

    df["distance_band"] = pd.cut(
        df["delivery_distance_km"],
        bins=bins,
        labels=labels
    )

    membership_mapping = {
        "Basic": 0,
        "Silver": 1,
        "Gold": 2
    }

    df["membership_level_code"] = (
        df["membership_level"].map(membership_mapping)
    )

    categorical_columns = [
        "city_tier",
        "cuisine_category",
        "payment_mode",
        "weather"
    ]

    df = pd.get_dummies(
        df,
        columns=categorical_columns,
        dtype=int
    )

    return df


def run_data_pipeline():
    orders_path = os.path.join(RAW_DIR, "orders.csv")
    tickets_path = os.path.join(RAW_DIR, "tickets.csv")

    orders = read_orders(orders_path)
    tickets = read_tickets(tickets_path)

    print("Raw orders audit:", audit_orders(orders))

    clean_orders_df = clean_orders(orders)

    tickets = tickets.copy()
    tickets = tickets.drop_duplicates(subset=["ticket_id"])
    tickets["ticket_text"] = tickets["ticket_text"].fillna("Unknown")
    tickets["category"] = tickets["category"].fillna("Unknown")

    features = build_features(clean_orders_df)

    os.makedirs(PROCESSED_DIR, exist_ok=True)

    clean_orders_df.to_csv(
        os.path.join(PROCESSED_DIR, "orders_cleaned.csv"),
        index=False
    )

    tickets.to_csv(
        os.path.join(PROCESSED_DIR, "tickets_cleaned.csv"),
        index=False
    )

    features.to_csv(
        os.path.join(PROCESSED_DIR, "orders_features.csv"),
        index=False
    )

    return clean_orders_df, tickets, features
