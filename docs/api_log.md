# Part F - API Request and Response Log

## Server Start Command

```bash
uvicorn app:app --host 0.0.0.0 --port 8000
```


## PREDICT-RISK


### Valid request 1

**Request JSON:**

```json
{
  "order_id": "ORD001627",
  "customer_id": "C0878",
  "order_date": "2026-03-16",
  "order_hour": 22,
  "city": "Mumbai",
  "city_tier": "Metro",
  "cuisine_category": "Biryani",
  "membership_level": "Silver",
  "payment_mode": "UPI",
  "weather": "Clear",
  "items_count": 4,
  "order_value_inr": 864,
  "delivery_distance_km": 3.0,
  "promised_eta_min": 33,
  "actual_delivery_min": 57,
  "restaurant_rating": 3.4,
  "customer_age": 29.0,
  "customer_tenure_days": 654,
  "orders_last_90d": 4,
  "avg_order_value_inr": 766,
  "is_outlier": true
}
```

**HTTP Status:** 200

**Response JSON:**

```json
{
  "order_id": "ORD001627",
  "customer_id": "C0878",
  "refund_risk_probability": 0.28260529041290283,
  "risk_threshold": 0.2,
  "is_high_risk": 1
}
```

**Response time:** 101.915 ms


### Valid request 2

**Request JSON:**

```json
{
  "order_id": "ORD001259",
  "customer_id": "C0788",
  "order_date": "2026-06-17",
  "order_hour": 14,
  "city": "Jaipur",
  "city_tier": "Tier-2",
  "cuisine_category": "North Indian",
  "membership_level": "Gold",
  "payment_mode": "UPI",
  "weather": "Clear",
  "items_count": 4,
  "order_value_inr": 276,
  "delivery_distance_km": 6.5,
  "promised_eta_min": 44,
  "actual_delivery_min": 55,
  "restaurant_rating": 4.1,
  "customer_age": 21.0,
  "customer_tenure_days": 633,
  "orders_last_90d": 21,
  "avg_order_value_inr": 337,
  "is_outlier": false
}
```

**HTTP Status:** 200

**Response JSON:**

```json
{
  "order_id": "ORD001259",
  "customer_id": "C0788",
  "refund_risk_probability": 0.051464106887578964,
  "risk_threshold": 0.2,
  "is_high_risk": 0
}
```

**Response time:** 169.450 ms


### Valid request 3

**Request JSON:**

```json
{
  "order_id": "ORD003630",
  "customer_id": "C0361",
  "order_date": "2026-02-27",
  "order_hour": 22,
  "city": "Delhi",
  "city_tier": "Metro",
  "cuisine_category": "Fast Food",
  "membership_level": "Gold",
  "payment_mode": "UPI",
  "weather": "Clear",
  "items_count": 3,
  "order_value_inr": 241,
  "delivery_distance_km": 3.4,
  "promised_eta_min": 25,
  "actual_delivery_min": 36,
  "restaurant_rating": 4.1,
  "customer_age": 35.0,
  "customer_tenure_days": 555,
  "orders_last_90d": 15,
  "avg_order_value_inr": 290,
  "is_outlier": false
}
```

**HTTP Status:** 200

**Response JSON:**

```json
{
  "order_id": "ORD003630",
  "customer_id": "C0361",
  "refund_risk_probability": 0.08651072531938553,
  "risk_threshold": 0.2,
  "is_high_risk": 0
}
```

**Response time:** 509.991 ms


### Invalid request

**Request JSON:**

```json
{
  "order_id": "ORD000001"
}
```

**HTTP Status:** 422

**Response JSON:**

```json
{
  "detail": [
    {
      "type": "missing",
      "loc": [
        "body",
        "customer_id"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD000001"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "order_date"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD000001"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "order_hour"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD000001"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "city"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD000001"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "city_tier"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD000001"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "cuisine_category"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD000001"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "membership_level"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD000001"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "payment_mode"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD000001"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "weather"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD000001"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "items_count"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD000001"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "order_value_inr"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD000001"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "delivery_distance_km"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD000001"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "promised_eta_min"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD000001"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "actual_delivery_min"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD000001"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "restaurant_rating"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD000001"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "customer_age"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD000001"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "customer_tenure_days"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD000001"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "orders_last_90d"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD000001"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "avg_order_value_inr"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD000001"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "is_outlier"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "ORD000001"
      }
    }
  ]
}
```

**Response time:** 15.787 ms


## TRIAGE


### Valid request 1

**Request JSON:**

```json
{
  "message": "My order was delivered late"
}
```

**HTTP Status:** 200

**Response JSON:**

```json
{
  "message": "My order was delivered late",
  "category": "late_delivery"
}
```

**Response time:** 25.783 ms


### Valid request 2

**Request JSON:**

```json
{
  "message": "I want to know the refund policy"
}
```

**HTTP Status:** 200

**Response JSON:**

```json
{
  "message": "I want to know the refund policy",
  "category": "policy_question"
}
```

**Response time:** 15.239 ms


### Valid request 3

**Request JSON:**

```json
{
  "message": "My food arrived cold"
}
```

**HTTP Status:** 200

**Response JSON:**

```json
{
  "message": "My food arrived cold",
  "category": "food_quality"
}
```

**Response time:** 14.728 ms


### Invalid request

**Request JSON:**

```json
{
  "message": ""
}
```

**HTTP Status:** 422

**Response JSON:**

```json
{
  "detail": [
    {
      "type": "string_too_short",
      "loc": [
        "body",
        "message"
      ],
      "msg": "String should have at least 1 character",
      "input": "",
      "ctx": {
        "min_length": 1
      }
    }
  ]
}
```

**Response time:** 10.907 ms


## ASK


### Valid request 1

**Request JSON:**

```json
{
  "message": "ORD000266 was delivered very late. What compensation can I get?",
  "session_id": "log_session_1"
}
```

**HTTP Status:** 200

**Response JSON:**

```json
{
  "session_id": "log_session_1",
  "answer": "Your order was delayed by 104 minutes. Your compensation under policy P01 is INR 100.",
  "trace": [
    {
      "step": "Perceive",
      "message": "ORD000266 was delivered very late. What compensation can I get?"
    },
    {
      "step": "Perceive",
      "order_id": "ORD000266",
      "category": "late_delivery"
    },
    {
      "step": "Act",
      "tool": "get_order_details",
      "action_input": "ORD000266"
    },
    {
      "step": "Observe",
      "tool": "get_order_details",
      "observation": {
        "order_id": "ORD000266",
        "city": "Bengaluru",
        "payment_mode": "UPI",
        "promised_eta_min": 30,
        "actual_delivery_min": 134,
        "delay_min": 104,
        "order_value_inr": 406.0,
        "membership_level": "Gold"
      }
    },
    {
      "step": "Reason",
      "decision": "Check late delivery compensation"
    },
    {
      "step": "Act",
      "tool": "check_delay_compensation",
      "action_input": "ORD000266"
    },
    {
      "step": "Observe",
      "tool": "check_delay_compensation",
      "observation": {
        "order_id": "ORD000266",
        "delay_min": 104,
        "compensation_inr": 100,
        "policy_id": "P01"
      }
    }
  ]
}
```

**Response time:** 258.772 ms


### Valid request 2

**Request JSON:**

```json
{
  "message": "Where is my refund?",
  "session_id": "log_session_2"
}
```

**HTTP Status:** 200

**Response JSON:**

```json
{
  "session_id": "log_session_2",
  "answer": "According to the provided context: ## P02 - Refund Timelines\nApproved refunds go back to the original payment method. Wallet refunds are instant. UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was placed. [P02]",
  "trace": [
    {
      "step": "Perceive",
      "message": "Where is my refund?"
    },
    {
      "step": "Perceive",
      "order_id": null,
      "category": "policy_question"
    },
    {
      "step": "Reason",
      "decision": "Search relevant policy"
    },
    {
      "step": "Act",
      "tool": "search_policy",
      "action_input": "Where is my refund?"
    },
    {
      "step": "Observe",
      "tool": "search_policy",
      "observation": {
        "query": "Where is my refund?",
        "results": [
          {
            "chunk_id": "section_P02",
            "policy_id": "P02",
            "text": "## P02 - Refund Timelines\nApproved refunds go back to the original payment method. Wallet refunds are instant. UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was placed.",
            "score": 0.4521540485164017
          },
          {
            "chunk_id": "section_P05",
            "policy_id": "P05",
            "text": "## P05 - Failed Payments with Amount Deducted\nIf money is deducted but the order is not confirmed, the amount is reversed automatically within 48 hours. If the reversal has not appeared after 48 hours, the customer should contact care with the transaction reference.",
            "score": 0.37545550015438106
          },
          {
            "chunk_id": "section_P03",
            "policy_id": "P03",
            "text": "## P03 - Missing or Wrong Items\nA missing or incorrect item must be reported within 2 hours of delivery. Care will either refund the value of the affected item or arrange a replacement delivery, whichever the customer prefers.",
            "score": 0.3668257766759307
          }
        ]
      }
    }
  ]
}
```

**Response time:** 458.872 ms


### Valid request 3

**Request JSON:**

```json
{
  "message": "My food arrived cold.",
  "session_id": "log_session_3"
}
```

**HTTP Status:** 200

**Response JSON:**

```json
{
  "session_id": "log_session_3",
  "answer": "According to the provided context: ## P04 - Food Quality Complaints\nComplaints about cold, stale, spilled or unhygienic food must be raised within 1 hour of delivery. Verified complaints receive a refund of up to 100 percent of the affected item value and the restaurant is flagged for review. [P04]",
  "trace": [
    {
      "step": "Perceive",
      "message": "My food arrived cold."
    },
    {
      "step": "Perceive",
      "order_id": null,
      "category": "food_quality"
    },
    {
      "step": "Reason",
      "decision": "Search relevant policy"
    },
    {
      "step": "Act",
      "tool": "search_policy",
      "action_input": "My food arrived cold."
    },
    {
      "step": "Observe",
      "tool": "search_policy",
      "observation": {
        "query": "My food arrived cold.",
        "results": [
          {
            "chunk_id": "section_P04",
            "policy_id": "P04",
            "text": "## P04 - Food Quality Complaints\nComplaints about cold, stale, spilled or unhygienic food must be raised within 1 hour of delivery. Verified complaints receive a refund of up to 100 percent of the affected item value and the restaurant is flagged for review.",
            "score": 0.47261699512657696
          },
          {
            "chunk_id": "section_P03",
            "policy_id": "P03",
            "text": "## P03 - Missing or Wrong Items\nA missing or incorrect item must be reported within 2 hours of delivery. Care will either refund the value of the affected item or arrange a replacement delivery, whichever the customer prefers.",
            "score": 0.1702398191525956
          },
          {
            "chunk_id": "section_P07",
            "policy_id": "P07",
            "text": "## P07 - Order Cancellation\nAn order can be cancelled free of charge within 60 seconds of placing it. After the restaurant accepts the order, a cancellation fee equal to 50 percent of the order value applies. Once the order is picked up it cannot be cancelled.",
            "score": 0.11623800556976308
          }
        ]
      }
    }
  ]
}
```

**Response time:** 279.818 ms


### Invalid request

**Request JSON:**

```json
{
  "message": "Hello",
  "session_id": ""
}
```

**HTTP Status:** 422

**Response JSON:**

```json
{
  "detail": [
    {
      "type": "string_too_short",
      "loc": [
        "body",
        "session_id"
      ],
      "msg": "String should have at least 1 character",
      "input": "",
      "ctx": {
        "min_length": 1
      }
    }
  ]
}
```

**Response time:** 4.594 ms
