
# Swiggy Care Copilot - Model Registry

## Model V1 - Baseline

- File: model_v1.pkl
- Model Type: Logistic Regression
- Purpose: Baseline refund risk prediction
- Training Dataset: orders_model.csv
- Status: Saved and verified

## Model V2 - Champion

- File: model_v2.pkl
- Model Type: Tuned XGBoost
- Purpose: Champion refund risk prediction
- Training Dataset: orders_model.csv
- Selection: Selected based on cross-validation ROC AUC
- CV ROC AUC: 0.7703
- Status: Saved and verified

## Prediction Configuration

- Default Model Version: v2
- Risk Threshold: 0.2

## Prediction Functions

Implemented in src/predict.py:

1. load_model(version)
2. predict_one(order_dict, version)
3. predict_batch(input_csv, output_csv, version)

## Registry Date

2026-12-19
