# Part D: RAG Report

## 1. Chunking

- Section chunker: 12 chunks.
- Fixed-size chunker: 15 chunks.
- Section chunking preserves the complete policy section and its policy ID.
- Fixed-size chunking divides the handbook into consecutive 200-character sections.

## 2. Fixed-size chunk boundary examples


### Example 1
- Chunk ID: fixed_002
- Character range: 200 to 400
- Actual chunk: ` more after the promised ETA, the credit is 100 INR. Credits are added automatically within 24 hours and do not need a request.

## P02 - Refund Timelines
Approved refunds go back to the original paym`
- Explanation: The fixed character boundary splits a word or sentence. This can remove context and make the original meaning harder to understand during retrieval.

### Example 2
- Chunk ID: fixed_003
- Character range: 400 to 600
- Actual chunk: `ent method. Wallet refunds are instant. UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was pl`
- Explanation: The fixed character boundary splits a word or sentence. This can remove context and make the original meaning harder to understand during retrieval.

### Example 3
- Chunk ID: fixed_004
- Character range: 600 to 800
- Actual chunk: `aced.

## P03 - Missing or Wrong Items
A missing or incorrect item must be reported within 2 hours of delivery. Care will either refund the value of the affected item or arrange a replacement delivery`
- Explanation: The fixed character boundary splits a word or sentence. This can remove context and make the original meaning harder to understand during retrieval.

## 3. Embeddings and cosine similarity

- Section embedding shape: (12, 384)
- Fixed embedding shape: (15, 384)
- Model: all-MiniLM-L6-v2.
- Embedding dimensions: 384.
- Manual cosine similarity was compared against sklearn cosine_similarity using 20 vector pairs.
- Largest absolute difference: 0.000000059605

## 4. Retrieval evaluation

| Method | Hit@1 | Hit@1 % | Hit@3 | Hit@3 % |
|---|---:|---:|---:|---:|
| Section semantic | 10/12 | 83.33% | 11/12 | 91.67% |
| Fixed semantic | 10/12 | 83.33% | 11/12 | 91.67% |
| Keyword | 5/12 | 41.67% | 8/12 | 66.67% |

## 5. Top-1 results for all 12 questions

| No. | Question | Correct | Section semantic | Fixed semantic | Keyword |
|---:|---|---|---|---|---|
| 1 | My food reached after an hour, do I get anything for the wait? | P01 | P04 | fixed_005 | P04 |
| 2 | How long until the money is back in my bank account after cancelling? | P02 | P02 | fixed_003 | P05 |
| 3 | They forgot to include my raita | P03 | P03 | fixed_004 | P01 |
| 4 | The biryani was stone cold and soggy when it arrived | P04 | P04 | fixed_005 | P04 |
| 5 | Amount debited from my UPI but the order did not go through | P05 | P05 | fixed_006 | P02 |
| 6 | Can I pay by cash for a 3000 rupee order? | P06 | P06 | fixed_008 | P01 |
| 7 | I changed my mind right after placing the order, any charge? | P07 | P07 | fixed_009 | P07 |
| 8 | Can I use two coupons together? | P08 | P08 | fixed_010 | P01 |
| 9 | I got a new SIM and need to update my registered number | P09 | P09 | fixed_011 | P09 |
| 10 | The app freezes whenever I open the cart | P10 | P10 | fixed_013 | P10 |
| 11 | Do Gold members pay delivery fee on small orders? | P11 | P11 | fixed_008 | P11 |
| 12 | Nobody solved my issue for three days, who do I talk to? | P12 | P03 | fixed_015 | P02 |

## 6. Keyword failures and semantic successes

- How long until the money is back in my bank account after cancelling?: The customer uses conversational wording while the policy uses more formal or domain-specific terms.
- They forgot to include my raita: The customer uses conversational wording while the policy uses more formal or domain-specific terms.
- Amount debited from my UPI but the order did not go through: The customer uses conversational wording while the policy uses more formal or domain-specific terms.
- Can I pay by cash for a 3000 rupee order?: The customer uses conversational wording while the policy uses more formal or domain-specific terms.
- Can I use two coupons together?: The customer uses conversational wording while the policy uses more formal or domain-specific terms.

## 7. Semantic retrieval failures

- My food reached after an hour, do I get anything for the wait?: The top retrieved policy was P04 instead of P01. Possible reason: overlapping policy vocabulary, short query wording, or insufficient context in the embedding representation.
- Nobody solved my issue for three days, who do I talk to?: The top retrieved policy was P03 instead of P12. Possible reason: overlapping policy vocabulary, short query wording, or insufficient context in the embedding representation.

## 8. Hallucination check

- Selected MIN_SCORE: 0.13807549
- Threshold evidence: it was set slightly above the largest observed top-1 score among the three out-of-scope questions.
- Out-of-scope score for 'What is the capital of Australia?': 0.020693
- Out-of-scope score for 'Recommend a good laptop under 60000 rupees': 0.138074
- Out-of-scope score for 'How do I invest in mutual funds?': 0.048000

| Question | Correct policy | Top-1 score | Answer |
|---|---|---:|---|
| My food reached after an hour, do I get anything for the wait? | P01 | 0.445999 | According to the provided context: ## P04 - Food Quality Complaints
Complaints about cold, stale, spilled or unhygienic food must be raised within 1 hour of delivery. Verified complaints receive a refund of up to 100 percent of the affected item value and the restaurant is flagged for review. [P04] |
| How long until the money is back in my bank account after cancelling? | P02 | 0.524068 | According to the provided context: ## P02 - Refund Timelines
Approved refunds go back to the original payment method. Wallet refunds are instant. UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was placed. [P02] |
| They forgot to include my raita | P03 | 0.307988 | According to the provided context: ## P03 - Missing or Wrong Items
A missing or incorrect item must be reported within 2 hours of delivery. Care will either refund the value of the affected item or arrange a replacement delivery, whichever the customer prefers. [P03] |
| The biryani was stone cold and soggy when it arrived | P04 | 0.276282 | According to the provided context: ## P04 - Food Quality Complaints
Complaints about cold, stale, spilled or unhygienic food must be raised within 1 hour of delivery. Verified complaints receive a refund of up to 100 percent of the affected item value and the restaurant is flagged for review. [P04] |
| Amount debited from my UPI but the order did not go through | P05 | 0.519016 | According to the provided context: ## P05 - Failed Payments with Amount Deducted
If money is deducted but the order is not confirmed, the amount is reversed automatically within 48 hours. If the reversal has not appeared after 48 hours, the customer should contact care with the transaction reference. [P05] |
| Can I pay by cash for a 3000 rupee order? | P06 | 0.550656 | According to the provided context: ## P06 - Cash on Delivery Rules
Cash on Delivery is available only for orders up to 2000 INR. Orders above 2000 INR must be paid online. Customers with repeated refused deliveries may lose the cash option. [P06] |
| I changed my mind right after placing the order, any charge? | P07 | 0.408788 | According to the provided context: ## P07 - Order Cancellation
An order can be cancelled free of charge within 60 seconds of placing it. After the restaurant accepts the order, a cancellation fee equal to 50 percent of the order value applies. Once the order is picked up it cannot be cancelled. [P07] |
| Can I use two coupons together? | P08 | 0.424650 | According to the provided context: ## P08 - Promo Codes and Discounts
Only one promo code can be applied to an order. Expired or minimum-value-not-met codes are rejected at checkout. Discounts are not combinable with wallet cashback offers. [P08] |
| I got a new SIM and need to update my registered number | P09 | 0.490538 | According to the provided context: ## P09 - Account and Mobile Number Changes
The registered mobile number can be changed from the account settings after verifying a one-time password sent to the existing number. Accounts locked after repeated failed sign-in attempts are unlocked after identity verification. [P09] |
| The app freezes whenever I open the cart | P10 | 0.530621 | According to the provided context: ## P10 - App Problems
For crashes, freezing or blank screens, customers should update the app to the latest version and clear its cache. If the problem continues, care logs a technical ticket and shares the ticket number. [P10] |
| Do Gold members pay delivery fee on small orders? | P11 | 0.662287 | According to the provided context: ## P11 - Gold Membership Benefits
Gold members get free delivery on orders above 199 INR and priority handling of care tickets. Membership is granted to customers with 12 or more orders in the last 90 days. [P11] |
| Nobody solved my issue for three days, who do I talk to? | P12 | 0.332237 | According to the provided context: ## P03 - Missing or Wrong Items
A missing or incorrect item must be reported within 2 hours of delivery. Care will either refund the value of the affected item or arrange a replacement delivery, whichever the customer prefers. [P03] |
| What is the capital of Australia? | OUT_OF_SCOPE | 0.020693 | No policy found for this question. |
| Recommend a good laptop under 60000 rupees | OUT_OF_SCOPE | 0.138074 | No policy found for this question. |
| How do I invest in mutual funds? | OUT_OF_SCOPE | 0.048000 | No policy found for this question. |

- Correct in-scope policy answers: 10/12.
- Correct out-of-scope refusals: 3/3.
- In-scope questions wrongly refused: 0/12.

## 9. RAG versus fine-tuning

- Retrieval-Augmented Generation is suitable for a care-policy handbook because policies can change frequently.
- When a policy changes, we only need to update the handbook and rebuild the vector store.
- We do not need to retrain the language model for every policy update.
- Retrieval provides the original policy text as context, making answers easier to verify.
- It also allows the assistant to cite the exact policy ID used in its answer.
- A similarity threshold helps the system refuse questions that are not supported by its policy context.
- Retraining a model every time a compensation threshold changes would require additional time and computational resources.
- Part B refund-risk prediction is a better task for a trained machine-learning model because it learns patterns from historical order features and predicts the likelihood of a future refund.

### Fixed-size semantic retrieval failures

- My food reached after an hour, do I get anything for the wait?:
  The top retrieved chunk was fixed_005, which did not contain the expected P01 policy. Fixed-size chunking can split policy information across different chunks, reducing the context available for retrieval.

- Do Gold members pay delivery fee on small orders?:
  The top retrieved chunk was fixed_008, which did not contain the expected P11 policy. The fixed-size boundary may separate relevant policy information, making retrieval less accurate.

Note: Fixed semantic results are shown using chunk IDs. Their correctness was evaluated by checking whether each retrieved chunk overlaps with the expected policy section.
