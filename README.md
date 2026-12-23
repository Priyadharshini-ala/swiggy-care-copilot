
# Swiggy Care Copilot

## Project Overview

Swiggy Care Copilot is an AI-powered customer support assistant designed to help manage food delivery complaints, predict refund risks, classify customer tickets, retrieve relevant policies, and provide automated customer support responses.

The project combines machine learning, natural language processing, retrieval-augmented generation (RAG), and an AI agent with conversation memory.


## Setup

Install the project dependencies:

    pip install -r requirements.txt

Clone the repository:

    git clone https://github.com/Priyadharshini-ala/swiggy-care-copilot.git
    cd swiggy-care-copilot

## How to Reproduce

1. Clone the GitHub repository.
2. Install dependencies using requirements.txt.
3. Review the synthetic datasets in data/raw/.
4. Review data cleaning and feature engineering in src/data.py.
5. Review customer segmentation and refund-risk modelling.
6. Review ticket classification in src/text.py.
7. Review policy retrieval in src/rag.py.
8. Review the agent and memory implementation.
9. Start the FastAPI application using the API command below.
10. Review the evaluation reports in docs/.

To regenerate synthetic data, run:

    python src/generate_data.py

This may overwrite existing raw CSV files.

## Repository Layout

    swiggy-care-copilot/
    ├── app.py
    ├── requirements.txt
    ├── README.md
    ├── data/
    │   ├── raw/
    │   └── processed/
    ├── src/
    ├── models/
    ├── docs/
    ├── prompts/
    ├── reports/
    └── tests/

## Versions Used

Project dependencies and their pinned versions are documented in requirements.txt.

## Project Structure

```text
swiggy-care-copilot/
├── app.py
├── data/
│   ├── raw/
│   └── processed/
├── src/
├── models/
├── docs/
├── prompts/
├── reports/
└── tests/


---

## 3. Model Performance and Evaluation

### Customer Segmentation
- Algorithm: K-Means
- Number of clusters selected: 3
- Number of customers: 1,048
- Best silhouette score: 0.684444
- Random state: 42
- Customer segments: Occasional Customers, Frequent Customers, Regular Customers.

### Refund Risk Prediction
- Model versions: v1 and v2.
- Prediction threshold: 0.2.
- Threshold evaluation at 0.2:
  - Precision: 0.352941
  - Recall: 0.361446
  - F1-score: 0.357143
  - Total evaluation cost: INR 7,185.
- The champion XGBoost model achieved a cross-validation ROC-AUC of approximately 0.7703. This is the cross-validation result, not the final holdout-test ROC-AUC.

### Ticket Text Classification
| Model | Macro-F1 |
|---|---:|
| TF-IDF | 0.911760 |
| MiniLM + MLP | 0.978979 |

MiniLM + MLP achieved the higher Macro-F1 score in the reported comparison.

### Retrieval-Augmented Generation (RAG)
| Retrieval Method | Hit@1 | Hit@3 |
|---|---:|---:|
| Section Semantic | 83.33% | 91.67% |
| Fixed Semantic | 83.33% | 91.67% |
| Keyword | 41.67% | 66.67% |

- Embedding model: all-MiniLM-L6-v2.
- Embedding dimensions: 384.
- Correct in-scope policy answers: 10/12.
- Correct out-of-scope refusals: 3/3.
- Similarity threshold: 0.13807549.

---

## 4. Model Card

### Intended Use
The system is designed to support food-delivery customer service by:
- Predicting refund risk for orders.
- Segmenting customers based on ordering behaviour.
- Classifying customer support tickets.
- Retrieving relevant policies.
- Generating responses using an AI agent and conversation memory.

### Models and Techniques
- Customer segmentation: K-Means.
- Refund risk prediction: Machine learning models, with v1 and v2 versions.
- Ticket classification: TF-IDF and MiniLM embeddings with an MLP classifier.
- Policy retrieval: Semantic search using sentence embeddings and cosine similarity.
- Agent: Tool-based customer support assistant with conversation memory.

### Data
The project uses a synthetic food-delivery dataset containing order, customer and support-ticket information.

### Limitations
- Synthetic data may not represent all real-world customer behaviours.
- Refund-risk predictions are estimates, not final refund decisions.
- Ticket classification may make mistakes on unusual or ambiguous messages.
- RAG retrieval can return an incorrect policy for some queries.
- Human review is recommended for important customer-service decisions.

---

## 5. Fairness and Responsible AI

Fairness evaluation was performed across customer city tiers.

| City Tier | Sample Size | Recall | Precision |
|---|---:|---:|---:|
| Metro | 652 | 0.327586 | 0.327586 |
| Tier-2 | 148 | 0.440000 | 0.407407 |

The results show differences in prediction performance between the two groups. These differences should be monitored and investigated before real-world deployment.

### Responsible AI Checklist

1. [x] Use synthetic data for project development and testing.
2. [x] Evaluate model performance using appropriate metrics.
3. [x] Compare prediction performance across city-tier groups.
4. [x] Document model limitations.
5. [x] Use a configurable prediction threshold.
6. [x] Include an out-of-scope refusal mechanism in RAG.
7. [x] Keep policy references available to support answers.
8. [ ] Conduct further fairness, privacy and security validation before real-world deployment.

---

## 6. Monitoring and Retraining

The following are proposed monitoring triggers for future deployment.

| Monitoring Signal | Proposed Trigger | Action |
|---|---|---|
| Refund model ROC-AUC | Drop greater than 0.05 | Evaluate and retrain |
| High-risk prediction rate | Change greater than 20% | Investigate data or behaviour changes |
| Missing feature rate | Greater than 5% | Check data pipeline |
| Ticket classifier Macro-F1 | Drop greater than 0.05 | Review and retrain classifier |
| RAG retrieval quality | Declining Hit@1 or Hit@3 | Review policies and embeddings |
| Fairness metrics | Significant group performance gap | Investigate and evaluate mitigation |

Monitoring thresholds are proposed project guidelines and should be validated against production data.

---

## 7. Model Versioning

The project maintains versioned model artifacts to support reproducibility and comparison.

- `models/model_v1.pkl`: Refund-risk model version 1.
- `models/model_v2.pkl`: Refund-risk model version 2.
- `models/segmenter.pkl`: Customer segmentation model.
- `models/ticket_tfidf_v1.pkl`: TF-IDF ticket classifier artifact.
- `models/ticket_mlp_v1.pt`: MiniLM + MLP classifier artifact.
- `models/model_registry.md`: Model registry documentation.

Git is used for source-code version control. Model artifacts and evaluation reports are maintained in the project structure. DVC can be used for future dataset and model-artifact versioning.

---

## 8. API Documentation

The project provides a FastAPI application through `app.py`.

### Available Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Check API health |
| POST | `/predict-risk` | Predict refund risk |
| POST | `/triage` | Classify a customer ticket |
| POST | `/ask` | Ask the AI support agent |

### Start the API

Run the following command from the project root:

```bash
uvicorn app:app --host 0.0.0.0 --port 8000
```

API documentation is available at:

```text
http://127.0.0.1:8000/docs
```

Detailed request and response examples are available in `docs/api_log.md`.

---

## 9. Prediction Performance

Prediction performance was measured using the v2 refund-risk model.

| Measurement | Result |
|---|---:|
| Average single prediction time | 93.8095 ms |
| Total batch prediction time | 326.1607 seconds |
| Batch size | 4,000 orders |
| Average batch time per order | 81.5402 ms |
| Consistency test | 20 orders |
| Maximum probability difference | 8.33 × 10⁻¹⁷ |

Single and batch predictions were consistent within the required tolerance of 1e-9.

The batch prediction output is saved at:

`data/processed/refund_risk_predictions_timed.csv`

---

## 10. Project Conclusion

Swiggy Care Copilot combines machine learning, NLP, RAG, FastAPI and conversation memory to demonstrate an AI-powered food-delivery customer support system.

The project includes customer segmentation, refund-risk prediction, ticket classification, policy retrieval, automated support responses, API endpoints and performance evaluation.

The system is a prototype intended for educational and demonstration purposes. Further validation is required before production deployment.
