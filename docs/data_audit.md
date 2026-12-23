
# Data Audit Report

## 1. Dataset Overview

The Swiggy Care Copilot project uses synthetic order and customer-support ticket data.

| Dataset | Rows | Columns |
|---|---:|---:|
| Raw Orders | 4080 | 21 |
| Raw Tickets | 960 | 4 |
| Cleaned Orders | 4000 | 22 |
| Cleaned Tickets | 960 | 4 |
| Feature Dataset | 4000 | 40 |

## 2. Raw Orders Audit

- Total records: 4080
- Duplicate order IDs: 80
- Exact duplicate rows: 80
- Missing values: 364

The raw orders dataset contained 80 duplicate records. These were exact duplicates.

## 3. Data Cleaning

The following cleaning operations were performed:

1. Removed duplicate order IDs.
2. Filled missing customer age values using the median.
3. Filled missing restaurant rating values using the median.
4. Filled missing ticket text and category values with "Unknown".
5. Identified order-value outliers using the IQR method.
6. Retained outlier records and added an outlier indicator.

## 4. Cleaned Orders Audit

- Total records: 4000
- Duplicate order IDs: 0
- Missing values: 0
- Outlier rows identified: 384

All duplicate order IDs and missing values were resolved.

The 384 outlier rows were flagged rather than deleted.

## 5. Ticket Dataset Audit

| Check | Result |
|---|---:|
| Raw ticket rows | 960 |
| Raw ticket missing values | 0 |
| Cleaned ticket missing values | 0 |
| Duplicate ticket IDs | 0 |

The ticket dataset did not contain missing values or duplicate ticket IDs.

## 6. Feature Dataset Audit

- Total records: 4000
- Total columns: 40
- Missing values: 0

The feature dataset contains engineered date, delivery-delay, order-value, distance-band, membership, and categorical features.

## 7. Conclusion

The data audit confirmed that the raw datasets were successfully cleaned.

The cleaned orders contain 4000 unique records, the ticket dataset contains 960 records, and the feature dataset contains 4000 records with 40 columns.

The resulting datasets are ready for exploratory data analysis, customer segmentation, and refund-risk modelling.
