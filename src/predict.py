
import os
import joblib
import pandas as pd
import numpy as np
import time

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MODELS_DIR = os.path.join(PROJECT_DIR, "models")
PROCESSED_DIR = os.path.join(PROJECT_DIR, "data", "processed")

MODEL_PATHS = {
    "v1": os.path.join(MODELS_DIR, "model_v1.pkl"),
    "v2": os.path.join(MODELS_DIR, "model_v2.pkl")
}

FEATURES_FILE = os.path.join(PROCESSED_DIR, "orders_features.csv")
SEGMENTS_FILE = os.path.join(PROCESSED_DIR, "customer_segments.csv")
PROFILES_FILE = os.path.join(PROCESSED_DIR, "segment_profiles.csv")

RISK_THRESHOLD = 0.2

MEMBERSHIP_MAPPING = {
    "Basic": 0,
    "Silver": 1,
    "Gold": 2
}

DISTANCE_BINS = [0, 2, 5, 10, np.inf]

DISTANCE_LABELS = [
    "Very Short",
    "Short",
    "Medium",
    "Long"
]


def load_model(version="v2"):

    if version not in MODEL_PATHS:
        raise ValueError("Version must be either 'v1' or 'v2'.")

    model_path = MODEL_PATHS[version]

    if not os.path.exists(model_path):
        raise FileNotFoundError(
            f"Model file not found: {model_path}"
        )

    return joblib.load(model_path)


def load_reference_data():

    features = pd.read_csv(FEATURES_FILE)
    segments = pd.read_csv(SEGMENTS_FILE)
    profiles = pd.read_csv(PROFILES_FILE)

    return features, segments, profiles


def build_order_features(order_dict, segment, profiles):

    order = pd.DataFrame([order_dict])

    required_columns = [
        "customer_id",
        "order_date",
        "order_hour",
        "city",
        "city_tier",
        "cuisine_category",
        "membership_level",
        "payment_mode",
        "weather",
        "items_count",
        "order_value_inr",
        "delivery_distance_km",
        "promised_eta_min",
        "actual_delivery_min",
        "restaurant_rating",
        "customer_age",
        "customer_tenure_days",
        "orders_last_90d",
        "avg_order_value_inr",
        "is_outlier"
    ]

    missing = [
        col for col in required_columns
        if col not in order.columns
    ]

    if missing:
        raise ValueError(
            f"Missing required order fields: {missing}"
        )

    # Convert date
    order["order_date"] = pd.to_datetime(
        order["order_date"],
        errors="raise"
    )

    # Date features
    order["order_month"] = order["order_date"].dt.month
    order["order_dayofweek"] = order["order_date"].dt.dayofweek

    order["is_weekend"] = (
        order["order_dayofweek"] >= 5
    )

    # Derived features
    order["delay_min"] = (
        order["actual_delivery_min"]
        - order["promised_eta_min"]
    )

    order["delay_ratio"] = (
        order["delay_min"]
        / order["promised_eta_min"]
    )

    order["value_per_item"] = (
        order["order_value_inr"]
        / order["items_count"]
    )

    # Distance band
    order["distance_band"] = pd.cut(
        order["delivery_distance_km"],
        bins=DISTANCE_BINS,
        labels=DISTANCE_LABELS,
        include_lowest=True
    )

    if order["distance_band"].isnull().any():
        raise ValueError(
            "Delivery distance is outside the supported range."
        )

    # Membership encoding
    order["membership_level_code"] = (
        order["membership_level"].map(MEMBERSHIP_MAPPING)
    )

    if order["membership_level_code"].isnull().any():
        raise ValueError("Unknown membership level.")

    order["membership_level_code"] = (
        order["membership_level_code"].astype(int)
    )

    # One-hot encode nominal columns
    categorical_columns = [
        "city_tier",
        "cuisine_category",
        "payment_mode",
        "weather"
    ]

    encoded = pd.get_dummies(
        order[categorical_columns],
        prefix=categorical_columns,
        dtype=int
    )

    order = pd.concat(
        [order, encoded],
        axis=1
    )

    # Add customer segment
    order["segment"] = int(segment)

    # Add business name
    name_mapping = dict(
        zip(
            profiles["segment"].astype(int),
            profiles["business_name"]
        )
    )

    order["business_name"] = name_mapping[int(segment)]

    # Create all expected segment columns
    for segment_number in [0, 1, 2]:

        column = f"segment_{segment_number}"

        order[column] = int(
            int(segment) == segment_number
        )

    return order


def prepare_model_input(order_dict, version="v2"):

    model = load_model(version)

    _, segments, profiles = load_reference_data()

    customer_id = order_dict.get("customer_id")

    if not customer_id:
        raise ValueError("customer_id is required.")

    customer_segment = segments[
        segments["customer_id"] == customer_id
    ]

    if customer_segment.empty:
        raise ValueError(
            f"No segment found for customer: {customer_id}"
        )

    segment = int(
        customer_segment.iloc[0]["segment"]
    )

    input_df = build_order_features(
        order_dict,
        segment,
        profiles
    )

    expected_columns = list(model.feature_names_in_)

    # Add missing one-hot columns as zero.
    for column in expected_columns:

        if column not in input_df.columns:
            input_df[column] = 0

    # Keep exact model feature order.
    input_df = input_df[expected_columns]

    return model, input_df


def predict_one(order_dict, version="v2"):

    model, input_df = prepare_model_input(
        order_dict,
        version
    )

    probability = model.predict_proba(
        input_df
    )[0][1]

    prediction = int(
        probability >= RISK_THRESHOLD
    )

    return {
        "refund_risk_probability": float(probability),
        "predicted_refund_risk": prediction,
        "risk_threshold": RISK_THRESHOLD
    }



def predict_batch(input_csv, output_csv, version="v2"):

    data = pd.read_csv(input_csv)

    # Add is_outlier from the processed feature dataset
    if "is_outlier" not in data.columns:

        feature_path = os.path.join(
            PROJECT_DIR,
            "data",
            "processed",
            "orders_features.csv"
        )

        feature_data = pd.read_csv(feature_path)

        data = data.merge(
            feature_data[["order_id", "is_outlier"]],
            on="order_id",
            how="left"
        )

    if data["is_outlier"].isnull().any():
        raise ValueError("Some orders have no matching is_outlier value.")

    results = []

    for _, row in data.iterrows():

        order_dict = row.to_dict()

        prediction = predict_one(
            order_dict,
            version=version
        )

        results.append({
            "order_id": order_dict.get("order_id"),
            "customer_id": order_dict.get("customer_id"),
            "refund_risk_probability":
                prediction["refund_risk_probability"],
            "predicted_refund_risk":
                prediction["predicted_refund_risk"]
        })

    results_df = pd.DataFrame(results)

    output_directory = os.path.dirname(
        os.path.abspath(output_csv)
    )

    os.makedirs(output_directory, exist_ok=True)

    results_df.to_csv(
        output_csv,
        index=False
    )

    print("Batch predictions saved successfully!")
    print("Total orders:", len(results_df))
    print("Output file:", output_csv)

    return results_df
