
# Part F - Prediction Performance Report

## 1. Single Prediction Performance

Number of predictions tested: 100

Average prediction time: 93.8095 ms

## 2. Batch Prediction Performance

Total number of orders: 4000

Total batch prediction time: 326.1607 seconds

Average time per order: 81.5402 ms

Output file:
data/processed/refund_risk_predictions_timed.csv

## 3. Single vs Batch Prediction Consistency

Number of orders tested: 20

Maximum probability difference:
8.326672684688674e-17

Required tolerance: 1e-9

Result: SUCCESS

Single and batch prediction probabilities match within
the required tolerance.

## 4. Use Case Comparison

1. Single prediction is suitable for real-time API requests
   when a customer or support agent needs an immediate
   refund-risk prediction for one order.

2. Batch prediction is suitable for offline processing of
   thousands of orders for daily monitoring and reporting.

3. Single prediction provides an individual response,
   while batch prediction processes multiple records and
   saves the results to a CSV file.

4. Batch processing achieved an average processing time
   of 81.5402 ms per order in this run, compared with
   93.8095 ms per single prediction call.

5. Both methods produced consistent probabilities across
   the 20-order validation test.
