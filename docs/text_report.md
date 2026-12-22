# Part C - Ticket Text Classification
## 1. Text Cleaning Examples
### Ticket 1
**Original:** I want to change my registered mobile number. please help
**Cleaned:** i want to change my registered mobile number please help
### Ticket 2
**Original:** rider keeps circling and my order has not arrived yet
**Cleaned:** rider keeps circling and my order has not arrived yet
### Ticket 3
**Original:** order delayed by almost an hour, nobody is updating me. thanks
**Cleaned:** order delayed by almost an hour nobody is updating me thanks
### Ticket 4
**Original:** Why is my dinner so delayed, the eta keeps increasing. need a quick solution!!!
**Cleaned:** why is my dinner so delayed the eta keeps increasing need a quick solution
### Ticket 5
**Original:** WHERE IS MY REFUND, IT HAS BEEN 7 DAYS SINCE THE CANCELLATION
**Cleaned:** where is my refund it has been days since the cancellation
## 2. Stemming vs Lemmatization
**Chosen technique:** Porter Stemming.
Stemming is lightweight and groups different word forms to help identify similar customer support complaints.
| Original word | Stemming | Lemmatization |
|---|---|---|
| increas | increa | increas |
| suppos | suppo | suppos |
| ined | ine | ined |

## 3. Bag of Words and TF-IDF
- Vocabulary size: 170
- Bag of Words matrix shape: (960, 170)
- Bag of Words zero cells: 96.14%
- TF-IDF matrix shape: (960, 170)
- TF-IDF zero cells: 96.14%

## 4. Manual TF-IDF Calculation
**Selected ticket:** WHERE IS MY REFUND, IT HAS BEEN 7 DAYS SINCE THE CANCELLATION
**Selected term:** refund
- Term frequency = 1/3 = 0.333333
- Inverse document frequency = log(960/154) = 1.829981
- Manual TF-IDF = 0.333333 x 1.829981 = 0.609994

## 5. Five Highest-Scoring Terms
| Term | Manual TF-IDF Score |
|---|---|
| day | 0.984970 |
| cancel | 0.897515 |
| refund | 0.609994 |
