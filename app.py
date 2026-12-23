
import sys
from pathlib import Path

# Automatically identify the project folder
PROJECT_DIR = Path(__file__).resolve().parent

# Add project folder to Python path
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from src.predict import predict_one, RISK_THRESHOLD
from src.agent import run_agent, classify_ticket
from src.memory import Memory


app = FastAPI(
    title="Swiggy Care Copilot API",
    version="1.0.0"
)

MODEL_VERSION = "v2"

# Store separate memory for each session
sessions = {}


# Request models
class RiskRequest(BaseModel):
    order_id: str
    customer_id: str
    order_date: str
    order_hour: int
    city: str
    city_tier: str
    cuisine_category: str
    membership_level: str
    payment_mode: str
    weather: str
    items_count: int
    order_value_inr: float
    delivery_distance_km: float
    promised_eta_min: float
    actual_delivery_min: float
    restaurant_rating: float
    customer_age: int
    customer_tenure_days: int
    orders_last_90d: int
    avg_order_value_inr: float
    is_outlier: int


class TriageRequest(BaseModel):
    message: str = Field(min_length=1)


class AskRequest(BaseModel):
    message: str = Field(min_length=1)
    session_id: str = Field(min_length=1)


# 1. Health endpoint
@app.get("/health")
def health():
    return {
        "status": "healthy",
        "model_version": MODEL_VERSION
    }


# 2. Refund risk prediction endpoint
@app.post("/predict-risk")
def predict_risk(request: RiskRequest):
    try:
        order_data = request.model_dump()

        result = predict_one(
            order_data,
            version=MODEL_VERSION
        )

        return {
            "order_id": request.order_id,
            "customer_id": request.customer_id,
            "refund_risk_probability": result["refund_risk_probability"],
            "risk_threshold": RISK_THRESHOLD,
            "is_high_risk": result["predicted_refund_risk"]
        }

    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )


# 3. Ticket triage endpoint
@app.post("/triage")
def triage(request: TriageRequest):
    try:
        category = classify_ticket(request.message)

        return {
            "message": request.message,
            "category": category
        }

    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )


# 4. AI agent endpoint
@app.post("/ask")
def ask(request: AskRequest):
    try:
        session_id = request.session_id.strip()
        message = request.message.strip()

        if not session_id or not message:
            raise HTTPException(
                status_code=400,
                detail="Message and session ID cannot be empty"
            )

        if session_id not in sessions:
            sessions[session_id] = Memory()

        result = run_agent(
            message,
            sessions[session_id]
        )

        sessions[session_id] = result["memory"]

        return {
            "session_id": session_id,
            "answer": result["response"],
            "trace": result["trace"]
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=str(e)
        )
