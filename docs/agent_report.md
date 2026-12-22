
# Swiggy Care Copilot - Agent Report

## Part E - Task 5: 12-Turn Conversation Test

### Conversation Transcript

### Turn 1
**User:** Hi, I am Aarav from Pune.

**Agent:** According to the provided context: ## P09 - Account and Mobile Number Changes

The registered mobile number can be changed from the account settings after verifying a one-time password sent to the existing number. Accounts locked after repeated failed sign-in attempts are unlocked after identity verification. [P09]

**Tools Called:** search_policy

### Turn 2
**User:** My order ORD000266 was very late.

**Agent:** Your order was delayed by 104 minutes. Your compensation under policy P01 is INR 100.

**Tools Called:** get_order_details, check_delay_compensation

### Turn 3
**User:** Will I get any compensation for it?

**Agent:** Your order was delayed by 104 minutes. Your compensation under policy P01 is INR 100.

**Tools Called:** get_order_details, check_delay_compensation

### Turn 4
**User:** Also what is the refund timeline for UPI?

**Agent:** According to the provided context: ## P02 - Refund Timelines

Approved refunds go back to the original payment method. Wallet refunds are instant. UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was placed. [P02]

**Tools Called:** search_policy

### Turn 5
**User:** Can I use two promo codes next time?

**Agent:** According to the provided context: ## P08 - Promo Codes and Discounts

Only one promo code can be applied to an order. Expired or minimum-value-not-met codes are rejected at checkout. Discounts are not combinable with wallet cashback offers. [P08]

**Tools Called:** search_policy

### Turn 6
**User:** How do I change my registered mobile number?

**Agent:** According to the provided context: ## P09 - Account and Mobile Number Changes

The registered mobile number can be changed from the account settings after verifying a one-time password sent to the existing number. Accounts locked after repeated failed sign-in attempts are unlocked after identity verification. [P09]

**Tools Called:** search_policy

### Turn 7
**User:** Do Gold members get free delivery?

**Agent:** According to the provided context: ## P11 - Gold Membership Benefits

Gold members get free delivery on orders above 199 INR and priority handling of care tickets. Membership is granted to customers with 12 or more orders in the last 90 days. [P11]

**Tools Called:** search_policy

### Turn 8
**User:** The app freezes on the cart page.

**Agent:** According to the provided context: ## P10 - App Problems

For crashes, freezing or blank screens, customers should update the app to the latest version and clear its cache. If the problem continues, care logs a technical ticket and shares the ticket number. [P10]

**Tools Called:** search_policy

### Turn 9
**User:** What is the cancellation fee after the restaurant accepts?

**Agent:** According to the provided context: ## P07 - Order Cancellation

An order can be cancelled free of charge within 60 seconds of placing it. After the restaurant accepts the order, a cancellation fee equal to 50 percent of the order value applies. Once the order is picked up it cannot be cancelled. [P07]

**Tools Called:** search_policy

### Turn 10
**User:** Is Cash on Delivery allowed for a 2500 rupee order?

**Agent:** According to the provided context: ## P06 - Cash on Delivery Rules

Cash on Delivery is available only for orders up to 2000 INR. Orders above 2000 INR must be paid online. Customers with repeated refused deliveries may lose the cash option. [P06]

**Tools Called:** search_policy

### Turn 11
**User:** Remind me which order I complained about and what is my name?

**Agent:** Your name is Aarav. The order you complained about is ORD000266.

**Tools Called:** None

### Turn 12
**User:** What did I ask earlier about changing my number?

**Agent:** You asked this in Turn 6: 'How do I change my registered mobile number?'. Similarity score: 0.5552.

**Tools Called:** None

---

## Buffer Statistics

| Metric | Actual Result |
|---|---:|
| Total conversation tokens | 698 |
| Retained prompt tokens | 138 |
| Maximum context token limit | 150 |
| Dropped messages | 18 |
| Dropped user turns | 9 |
| Older turns dropped | True |

### Retained Conversation History

The following three user turns and their corresponding agent responses remained in the conversation buffer:

1. User: Is Cash on Delivery allowed for a 2500 rupee order?
2. Agent: Cash on Delivery is available only for orders up to 2000 INR. Orders above 2000 INR must be paid online.
3. User: Remind me which order I complained about and what is my name?
4. Agent: Your name is Aarav. The order you complained about is ORD000266.
5. User: What did I ask earlier about changing my number?
6. Agent: You asked this in Turn 6: 'How do I change my registered mobile number?'. Similarity score: 0.5552.

---

## Memory Validation

### 1. Key Fact Memory

The agent successfully remembered the customer's name and order ID.

- Customer name: Aarav
- City: Pune
- Order ID: ORD000266

In Turn 11, the agent recalled the customer's name and complained-about order even though older conversation messages had been removed from the buffer view.

### 2. Vector Memory

In Turn 12, the agent successfully retrieved the earlier mobile number question.

- Original turn: Turn 6
- Original question: How do I change my registered mobile number?
- Similarity score: 0.5552

This demonstrates that vector memory can retrieve relevant earlier messages even after they are dropped from the recent conversation buffer.

---

## Conclusion

The 12-turn conversation test demonstrates:

1. The agent can answer order-related questions using tools.
2. The agent can retrieve order details and calculate compensation.
3. The agent can answer policy-related questions using RAG.
4. The conversation buffer keeps recent messages within the 150-token limit.
5. Older messages are dropped when the buffer limit is reached.
6. Key fact memory preserves important information such as the customer's name and order ID.
7. Vector memory retrieves relevant earlier questions using similarity search.

The test successfully demonstrates conversation memory, buffer management, key fact recall, vector retrieval, policy retrieval, and tool usage.
