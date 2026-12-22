
# Import regular expressions to validate order ID format.
import re

# Import pandas to read and process CSV datasets.
import pandas as pd

# Import the prediction functions from our existing Part C module.
from src.predict import predict_one, load_model

# Import the policy retrieval function from our existing Part D module.
from src.rag import retrieve


# --------------------------------------------------
# 1. DEFINE DATASET PATHS
# --------------------------------------------------

# Path to the cleaned order dataset.
# This file contains basic order information.
ORDERS_PATH = "data/processed/orders_clean.csv"

# Path to the order-level model dataset.
# This file contains engineered features and customer segments.
ORDERS_MODEL_PATH = "data/processed/orders_model.csv"


# --------------------------------------------------
# 2. GET ORDER DETAILS
# --------------------------------------------------

def get_order_details(order_id):
    """
    Return basic details for a valid order ID.

    The function validates the order ID, searches the
    cleaned orders dataset and returns important details.
    """

    # Check whether the order ID is a string containing
    # exactly ORD followed by six digits.
    if not isinstance(order_id, str) or not re.fullmatch(r"ORD\d{6}", order_id):

        # Return an error if the order ID format is invalid.
        return {"error": "Invalid order ID format."}

    # Read the cleaned orders CSV file.
    orders = pd.read_csv(ORDERS_PATH)

    # Find the row matching the given order ID.
    matching = orders[orders["order_id"] == order_id]

    # Check whether the order ID exists in the dataset.
    if matching.empty:

        # Return an error if no matching order is found.
        return {"error": "Order ID not found."}

    # Get the first matching order record.
    row = matching.iloc[0]

    # Convert promised and actual delivery times into integers.
    promised = int(row["promised_eta_min"])
    actual = int(row["actual_delivery_min"])

    # Calculate delivery delay in minutes.
    delay = actual - promised

    # Return the required order information as a dictionary.
    return {
        "order_id": order_id,
        "city": row["city"],
        "payment_mode": row["payment_mode"],
        "promised_eta_min": promised,
        "actual_delivery_min": actual,
        "delay_min": delay,
        "order_value_inr": float(row["order_value_inr"]),
        "membership_level": row["membership_level"]
    }


# --------------------------------------------------
# 3. CHECK DELAY COMPENSATION
# --------------------------------------------------

def check_delay_compensation(order_id):
    """
    Calculate delivery compensation according to policy P01.

    Compensation rules:
    Delay >= 60 minutes: INR 100
    Delay >= 30 minutes: INR 50
    Delay < 30 minutes: INR 0
    """

    # Reuse the existing function to get order details.
    details = get_order_details(order_id)

    # Stop if the order ID is invalid or not found.
    if "error" in details:
        return details

    # Get the calculated delivery delay.
    delay = details["delay_min"]

    # Apply the P01 compensation rules.
    if delay >= 60:

        # Give INR 100 for delays of 60 minutes or more.
        amount = 100

    elif delay >= 30:

        # Give INR 50 for delays between 30 and 59 minutes.
        amount = 50

    else:

        # Give no compensation for delays below 30 minutes.
        amount = 0

    # Return compensation details as a dictionary.
    return {
        "order_id": order_id,
        "delay_min": delay,
        "compensation_inr": amount,
        "policy_id": "P01"
    }


# --------------------------------------------------
# 4. PREDICT REFUND RISK
# --------------------------------------------------

def predict_refund_risk(order_id):
    """
    Predict refund risk using the trained model_v2.

    The function retrieves engineered order features,
    creates segment indicator columns and uses predict_one()
    to calculate the refund risk probability.
    """

    # Validate the order ID before accessing the dataset.
    if not isinstance(order_id, str) or not re.fullmatch(r"ORD\d{6}", order_id):

        # Return an error for an invalid order ID.
        return {"error": "Invalid order ID format."}

    # Read the order-level dataset containing engineered features.
    orders = pd.read_csv(ORDERS_MODEL_PATH)

    # Search for the requested order.
    matching = orders[orders["order_id"] == order_id]

    # Check whether the order exists.
    if matching.empty:

        # Return an error if the order is not available.
        return {"error": "Order ID not found."}

    # Extract the matching order record.
    row = matching.iloc[0]

    # Convert the order record into a Python dictionary.
    order_dict = row.to_dict()

    # Load the trained version 2 refund prediction model.
    model = load_model("v2")

    # Get the exact feature names expected by the model.
    expected_features = list(model.feature_names_in_)

    # Get the customer's assigned segment number.
    segment_value = int(row["segment"])

    # Create the segment indicator columns expected by the model.
    # Example: segment_0, segment_1 and segment_2.
    for feature in expected_features:

        # Check whether the feature represents a segment.
        if feature.startswith("segment_"):

            # Extract the segment number from the feature name.
            expected_segment = int(feature.split("_")[1])

            # Assign 1 to the matching segment and 0 to others.
            order_dict[feature] = int(
                segment_value == expected_segment
            )

    # Call the existing prediction function using model version 2.
    prediction = predict_one(order_dict, version="v2")

    # Return the refund risk prediction details.
    return {
        "order_id": order_id,
        "refund_risk_probability": prediction["refund_risk_probability"],
        "predicted_refund_risk": prediction["predicted_refund_risk"],
        "risk_threshold": prediction["risk_threshold"],
        "is_high_risk": prediction["predicted_refund_risk"] == 1
    }


# --------------------------------------------------
# 5. SEARCH POLICY
# --------------------------------------------------

def search_policy(query):
    """
    Retrieve the top three relevant policy chunks.

    This function reuses the semantic retrieval function
    implemented in Part D.
    """

    # Check whether the query is a valid non-empty string.
    if not isinstance(query, str) or not query.strip():

        # Return an error if the query is empty or invalid.
        return {"error": "Please provide a policy search query."}

    # Retrieve the three most relevant policy chunks.
    results = retrieve(query, k=3)

    # Return the original query and retrieved results.
    return {
        "query": query,
        "results": results
    }
