import pandas as pd
import numpy as np


def build_features(df):
    """
    Create engineered features for Swiggy Care Copilot.

    Features:
    - Order date features
    - Delivery delay features
    - Order value per item
    - Delivery distance bands
    - Membership level encoding
    - Categorical one-hot encoding
    """

    df = df.copy()

    # Date features
    df["order_date"] = pd.to_datetime(df["order_date"])
    df["order_month"] = df["order_date"].dt.month
    df["order_dayofweek"] = df["order_date"].dt.dayofweek
    df["is_weekend"] = df["order_dayofweek"].isin([5, 6])

    # Delivery delay features
    df["delay_min"] = (
        df["actual_delivery_min"] - df["promised_eta_min"]
    )

    df["delay_ratio"] = (
        df["delay_min"] /
        df["promised_eta_min"].replace(0, np.nan)
    )

    # Order value per item
    df["value_per_item"] = (
        df["order_value_inr"] /
        df["items_count"].replace(0, np.nan)
    )

    # Delivery distance bands
    bins = [-np.inf, 2, 5, 10, np.inf]
    labels = ["Very Short", "Short", "Medium", "Long"]

    df["distance_band"] = pd.cut(
        df["delivery_distance_km"],
        bins=bins,
        labels=labels
    )

    # Membership encoding
    membership_mapping = {
        "Basic": 0,
        "Silver": 1,
        "Gold": 2
    }

    df["membership_level_code"] = (
        df["membership_level"].map(membership_mapping)
    )

    # Categorical encoding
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
