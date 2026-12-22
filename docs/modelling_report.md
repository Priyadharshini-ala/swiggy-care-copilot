
# Customer Segmentation Modelling Report

## 1. Dataset Details

- Total customers: 1048
- Customer features used: orders_last_90d, avg_order_value_inr, customer_tenure_days
- Clustering algorithm: K-Means
- Random state: 42

## 2. K-Means Evaluation

The following table shows the inertia and silhouette
scores for K values from 2 to 6.

|   K |   Inertia |   Silhouette |
|----:|----------:|-------------:|
|   2 |  1410.28  |     0.542117 |
|   3 |   489.866 |     0.684444 |
|   4 |   381.214 |     0.569505 |
|   5 |   324.452 |     0.564388 |
|   6 |   277.331 |     0.481564 |

## 3. Final K Selection

The selected number of clusters is K = 3.

K=3 was selected because it achieved the highest
silhouette score among the tested values, indicating
good separation between customer segments. Its inertia
also decreased substantially compared with K=2.
Although inertia decreases further for larger K values,
their silhouette scores are lower.

## 4. Customer Segment Profiles

|   segment |   customer_count |   orders_last_90d |   avg_order_value_inr |   customer_tenure_days |   refund_rate | business_name        |
|----------:|-----------------:|------------------:|----------------------:|-----------------------:|--------------:|:---------------------|
|         0 |              367 |           2.22888 |               357.447 |                81.3106 |      10.7511  | Occasional Customers |
|         1 |              412 |          14.0049  |               278.585 |               704.573  |       9.63532 | Frequent Customers   |
|         2 |              269 |           5.12268 |               740.907 |               511.558  |      12.8492  | Regular Customers    |

## 5. Output Files

- data/processed/customer_segments.csv
- data/processed/orders_model.csv
- data/processed/segment_profiles.csv
- data/processed/kmeans_evaluation.csv
- models/segmenter.pkl
