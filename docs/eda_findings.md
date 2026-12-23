
# Exploratory Data Analysis Findings

## 1. Dataset Overview

The project uses synthetic food delivery order and customer support ticket data.

| Dataset | Rows | Columns |
|---|---:|---:|
| Cleaned Orders | 4000 | 22 |
| Cleaned Tickets | 960 | 4 |

## 2. Order Analysis

| Metric | Average |
|---|---:|
| Order value | ₹404.44 |
| Actual delivery time | 50.43 minutes |
| Promised delivery time | 36.52 minutes |
| Delivery distance | 4.13 km |

The average actual delivery time is higher than the average promised delivery time.

## 3. Refund Analysis

- Total orders: 4000
- Refund requests: 416
- Refund request percentage: 10.40%

## 4. Outlier Analysis

- Outlier records identified: 384
- Outlier percentage: 9.60%

Outlier records were flagged using the IQR method and retained in the cleaned dataset.

## 5. City Distribution

| city_tier   |   Order Count |
|:------------|--------------:|
| Metro       |          3183 |
| Tier-2      |           817 |

## 6. Membership Distribution

| membership_level   |   Order Count |
|:-------------------|--------------:|
| Gold               |          2216 |
| Silver             |          1107 |
| Basic              |           677 |

## 7. Cuisine Distribution

| cuisine_category   |   Order Count |
|:-------------------|--------------:|
| North Indian       |           932 |
| Fast Food          |           854 |
| Biryani            |           760 |
| South Indian       |           730 |
| Chinese            |           428 |
| Desserts           |           296 |

## 8. Payment Mode Distribution

| payment_mode     |   Order Count |
|:-----------------|--------------:|
| UPI              |          2157 |
| Card             |           743 |
| Cash on Delivery |           694 |
| Wallet           |           406 |

## 9. Weather Distribution

| weather   |   Order Count |
|:----------|--------------:|
| Clear     |          3230 |
| Rain      |           770 |

## 10. Ticket Category Distribution

| category              |   Ticket Count |
|:----------------------|---------------:|
| app_or_account        |            160 |
| late_delivery         |            160 |
| refund_status         |            160 |
| food_quality          |            160 |
| payment_failure       |            160 |
| wrong_or_missing_item |            160 |

Total ticket categories: 6

## 11. Key Findings

1. The average order value is ₹404.44.
2. Average actual delivery time is 50.43 minutes.
3. Refund requests account for 10.40% of orders.
4. The dataset contains 384 flagged outlier records.
5. Customer orders are distributed across different city tiers, membership levels, cuisines, payment modes, and weather conditions.
6. The ticket dataset contains 960 support tickets across 6 categories.

## 12. Conclusion

The exploratory analysis provides an overview of customer orders, delivery performance, refunds, and customer support ticket categories.

These findings support the next stages of customer segmentation, refund-risk prediction, ticket classification, and customer support automation.
