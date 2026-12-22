

import os
import pickle
import numpy as np
import pandas as pd

from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score


# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

PROJECT_DIR = "/content/drive/MyDrive/swiggy-care-copilot"

os.chdir(PROJECT_DIR)

FEATURE_FILE = "data/processed/orders_features.csv"

CUSTOMER_SEGMENTS_FILE = "data/processed/customer_segments.csv"
ORDERS_MODEL_FILE = "data/processed/orders_model.csv"
SEGMENT_PROFILES_FILE = "data/processed/segment_profiles.csv"

MODEL_FILE = "models/segmenter.pkl"
REPORT_FILE = "docs/modelling_report.md"

SELECTED_K = 3

EXPECTED_CUSTOMERS = 1048

os.makedirs("data/processed", exist_ok=True)
os.makedirs("models", exist_ok=True)
os.makedirs("docs", exist_ok=True)


# --------------------------------------------------
# 2. LOAD FEATURE DATASET
# --------------------------------------------------

orders = pd.read_csv(FEATURE_FILE)

print("Orders dataset loaded successfully!")
print("Dataset shape:", orders.shape)


# --------------------------------------------------
# 3. CHECK REQUIRED COLUMNS
# --------------------------------------------------

required_columns = [
    "customer_id",
    "refund_requested",
    "orders_last_90d",
    "avg_order_value_inr",
    "customer_tenure_days"
]

for column in required_columns:
    if column not in orders.columns:
        raise ValueError(f"Missing required column: {column}")

print("\nAll required columns are available!")


# --------------------------------------------------
# 4. CREATE CUSTOMER-LEVEL DATASET
# --------------------------------------------------

features = [
    "orders_last_90d",
    "avg_order_value_inr",
    "customer_tenure_days"
]

# Check whether customer features are consistent
# across all orders belonging to the same customer.

for column in features:
    customer_variation = orders.groupby("customer_id")[column].nunique()

    if (customer_variation > 1).any():
        raise ValueError(
            f"Inconsistent customer feature values found in {column}"
        )

# Keep one row per customer.

customers = (
    orders.groupby("customer_id")[features]
    .first()
    .reset_index()
)

print("\nCustomer-level dataset created!")
print("Customer dataset shape:", customers.shape)
print("Unique customers:", customers["customer_id"].nunique())


# --------------------------------------------------
# 5. VALIDATE CUSTOMER COUNT
# --------------------------------------------------

if len(customers) != EXPECTED_CUSTOMERS:
    raise ValueError(
        f"Expected {EXPECTED_CUSTOMERS} customers, "
        f"but found {len(customers)}"
    )

print("\nCustomer count validation successful!")


# --------------------------------------------------
# 6. CHECK MISSING VALUES
# --------------------------------------------------

print("\nMissing values:")
print(customers.isnull().sum())

if customers[features].isnull().any().any():
    raise ValueError("Missing values found in customer features.")

print("\nNo missing values found!")


# --------------------------------------------------
# 7. STANDARDISE CUSTOMER FEATURES
# --------------------------------------------------

scaler = StandardScaler()

X_scaled = scaler.fit_transform(customers[features])

print("\nCustomer features standardised successfully!")


# --------------------------------------------------
# 8. EVALUATE K-MEANS FOR K=2 TO K=6
# --------------------------------------------------

evaluation_results = []

for k in range(2, 7):

    kmeans = KMeans(
        n_clusters=k,
        random_state=42,
        n_init=10
    )

    cluster_labels = kmeans.fit_predict(X_scaled)

    inertia = kmeans.inertia_

    silhouette = silhouette_score(
        X_scaled,
        cluster_labels
    )

    evaluation_results.append({
        "K": k,
        "Inertia": inertia,
        "Silhouette": silhouette
    })

    print(
        f"K={k}, "
        f"Inertia={inertia:.2f}, "
        f"Silhouette={silhouette:.4f}"
    )


# --------------------------------------------------
# 9. SAVE EVALUATION RESULTS
# --------------------------------------------------

evaluation_df = pd.DataFrame(evaluation_results)

evaluation_df.to_csv(
    "data/processed/kmeans_evaluation.csv",
    index=False
)

print("\nK-Means evaluation saved successfully!")


# --------------------------------------------------
# 10. TRAIN FINAL K-MEANS MODEL
# --------------------------------------------------

if SELECTED_K not in range(2, 7):
    raise ValueError("SELECTED_K must be between 2 and 6.")

final_model = KMeans(
    n_clusters=SELECTED_K,
    random_state=42,
    n_init=10
)

customers["segment"] = final_model.fit_predict(X_scaled)

print("\nFinal K-Means model trained successfully!")
print("Selected K:", SELECTED_K)


# --------------------------------------------------
# 11. CREATE CUSTOMER SEGMENT FILE
# --------------------------------------------------

customer_segments = customers[
    ["customer_id", "segment"]
].copy()

customer_segments.to_csv(
    CUSTOMER_SEGMENTS_FILE,
    index=False
)

print("\nCustomer segments saved successfully!")


# --------------------------------------------------
# 12. ATTACH SEGMENTS TO ORDER-LEVEL DATA
# --------------------------------------------------

orders_model = orders.merge(
    customer_segments,
    on="customer_id",
    how="left",
    validate="many_to_one"
)

if orders_model["segment"].isnull().any():
    raise ValueError("Some orders do not have a customer segment.")

print("\nCustomer segments attached to orders!")


# --------------------------------------------------
# 13. CALCULATE REFUND RATE
# --------------------------------------------------

def convert_refund_values(series):

    numeric_values = pd.to_numeric(
        series,
        errors="coerce"
    )

    text_values = (
        series.astype(str)
        .str.strip()
        .str.lower()
        .map({
            "true": 1,
            "false": 0,
            "yes": 1,
            "no": 0
        })
    )

    result = numeric_values.fillna(text_values)

    if result.isnull().any():
        raise ValueError(
            "Could not convert all refund_requested values to 0 or 1."
        )

    if not result.isin([0, 1]).all():
        raise ValueError(
            "refund_requested must contain only 0 and 1."
        )

    return result.astype(int)


orders_model["refund_requested"] = convert_refund_values(
    orders_model["refund_requested"]
)


# --------------------------------------------------
# 14. CREATE SEGMENT PROFILES
# --------------------------------------------------

customer_profile = (
    customers.groupby("segment")
    .agg(
        customer_count=("customer_id", "nunique"),
        orders_last_90d=("orders_last_90d", "mean"),
        avg_order_value_inr=("avg_order_value_inr", "mean"),
        customer_tenure_days=("customer_tenure_days", "mean")
    )
    .reset_index()
)

refund_profile = (
    orders_model.groupby("segment")
    .agg(
        refund_rate=("refund_requested", "mean")
    )
    .reset_index()
)

segment_profiles = customer_profile.merge(
    refund_profile,
    on="segment"
)

segment_profiles["refund_rate"] = (
    segment_profiles["refund_rate"] * 100
)


# --------------------------------------------------
# 15. ASSIGN BUSINESS NAMES TO SEGMENTS
# --------------------------------------------------

# Rank segments by average orders in the last 90 days.

ranked_segments = (
    segment_profiles
    .sort_values("orders_last_90d")
    ["segment"]
    .tolist()
)

business_names = [
    "Occasional Customers",
    "Regular Customers",
    "Frequent Customers"
]

name_mapping = {
    segment: business_names[index]
    for index, segment in enumerate(ranked_segments)
}

segment_profiles["business_name"] = (
    segment_profiles["segment"].map(name_mapping)
)

orders_model["business_name"] = (
    orders_model["segment"].map(name_mapping)
)


# --------------------------------------------------
# 16. SAVE SEGMENT PROFILES
# --------------------------------------------------

segment_profiles.to_csv(
    SEGMENT_PROFILES_FILE,
    index=False
)

print("\nSegment profiles:")
print(segment_profiles.to_string(index=False))

print("\nSegment profiles saved successfully!")


# --------------------------------------------------
# 17. SAVE ORDER-LEVEL MODEL DATASET
# --------------------------------------------------

orders_model.to_csv(
    ORDERS_MODEL_FILE,
    index=False
)

print("\nOrders model dataset saved successfully!")


# --------------------------------------------------
# 18. SAVE SCALER AND K-MEANS MODEL
# --------------------------------------------------

model_data = {
    "scaler": scaler,
    "kmeans_model": final_model,
    "features": features,
    "selected_k": SELECTED_K,
    "business_names": name_mapping
}

with open(MODEL_FILE, "wb") as file:
    pickle.dump(model_data, file)

print("\nSegmenter model saved successfully!")


# --------------------------------------------------
# 19. GENERATE MODELLING REPORT
# --------------------------------------------------

evaluation_table = evaluation_df.to_markdown(index=False)

report = f"""
# Customer Segmentation Modelling Report

## 1. Dataset Details

- Total customers: {len(customers)}
- Customer features used: {", ".join(features)}
- Clustering algorithm: K-Means
- Random state: 42

## 2. K-Means Evaluation

The following table shows the inertia and silhouette
scores for K values from 2 to 6.

{evaluation_table}

## 3. Final K Selection

The selected number of clusters is K = {SELECTED_K}.

K=3 was selected because it achieved the highest
silhouette score among the tested values, indicating
good separation between customer segments. Its inertia
also decreased substantially compared with K=2.
Although inertia decreases further for larger K values,
their silhouette scores are lower.

## 4. Customer Segment Profiles

{segment_profiles.to_markdown(index=False)}

## 5. Output Files

- data/processed/customer_segments.csv
- data/processed/orders_model.csv
- data/processed/segment_profiles.csv
- data/processed/kmeans_evaluation.csv
- models/segmenter.pkl
"""

with open(REPORT_FILE, "w", encoding="utf-8") as file:
    file.write(report)

print("\nModelling report saved successfully!")


# --------------------------------------------------
# 20. FINAL VERIFICATION
# --------------------------------------------------

print("\n========== FINAL VERIFICATION ==========")

output_files = [
    CUSTOMER_SEGMENTS_FILE,
    ORDERS_MODEL_FILE,
    SEGMENT_PROFILES_FILE,
    "data/processed/kmeans_evaluation.csv",
    MODEL_FILE,
    REPORT_FILE
]

for file_path in output_files:

    if os.path.exists(file_path):
        print("SUCCESS:", file_path)
    else:
        print("MISSING:", file_path)

print("\nTotal customers:", customers["customer_id"].nunique())
print("Selected K:", SELECTED_K)
print("Total segments:", customers["segment"].nunique())

print("\nCUSTOMER SEGMENTATION COMPLETED SUCCESSFULLY!")
