## Audit of tickets_raw.csv (BEFORE cleaning)
- Rows: 46
- Missing text: 2 (4.3%) | Missing category: 3 (6.5%) | Rows with any missing value: 5 (10.9%)
- Exact duplicate rows: 0 | Duplicate tickets once casing/spaces are ignored: 5
- Category spellings found (inconsistent casing): ['Account', 'BILLING', 'Billing', 'TECHNICAL', 'Technical', 'account', 'billing', 'technical']
- Category balance (raw, case-folded): {'Technical': 15, 'Billing': 15, 'Account': 13}

## Before / after summary
| Metric | Before | After |
|---|---|---|
| Rows | 46 | 38 |
| Rows with missing values | 5 | 0 |
| Duplicate tickets (case-insensitive) | 5 | 0 |
| Category spellings | 8 | 3 |
| Category balance | {'Technical': 15, 'Billing': 15, 'Account': 13} | {'Technical': 13, 'Billing': 13, 'Account': 12} |

Rows 46 -> 38 after cleaning.

## Baseline vs TF-IDF + LogisticRegression (80/20 split: 30 train / 8 test)
Baseline always predicts: **Account**

**Baseline** - accuracy 0.25, macro F1 0.133
```
                pred_Account  pred_Billing  pred_Technical
true_Account               2             0               0
true_Billing               3             0               0
true_Technical             3             0               0
```

**TF-IDF + LogReg** - accuracy 1.0, macro F1 1.0
```
                pred_Account  pred_Billing  pred_Technical
true_Account               2             0               0
true_Billing               0             3               0
true_Technical             0             0               3
```

| Model | Accuracy | Macro F1 |
|---|---|---|
| Baseline | 0.25 | 0.133 |
| TF-IDF + LogReg | 1.0 | 1.0 |

**5-fold cross-validation on all 38 tickets (more reliable than the 8-ticket test split):**

| Model | CV accuracy | CV macro F1 |
|---|---|---|
| Baseline | 0.264 | 0.139 |
| TF-IDF + LogReg | 0.789 | 0.779 |

Note: the 8-ticket test set is tiny (one ticket = 12.5 points of accuracy), so treat the split score as optimistic and use the CV row as the honest estimate.

## Misclassified tickets (with reason)
1. "i need to merge two accounts created with different emails"  
   true = Account, predicted = Technical (found in 5-fold CV). Reason: the key word is 'accounts' (plural) but TF-IDF has no stemming, so it is a different feature from 'account' (7 of the 8 training uses of 'account' are Account tickets); 'merge' and 'emails' each appear in only one training ticket, so the model has almost no evidence.
2. "transfer ownership of the workspace to my colleague"  
   true = Account, predicted = Technical (found in 5-fold CV). Reason: 'transfer', 'ownership' and 'workspace' each occur in exactly one training ticket and the word 'account' is absent, so no strong Account signal exists and the model falls back on weak, accidental word matches.
3. "i forgot my password and the reset email never arrives"  
   true = Account, predicted = Billing (found in 5-fold CV). Reason: 'password' and 'reset' appear once each, and the word 'email' is shared with a Billing ticket ('reminder email'), so the shared word pulled the prediction to Billing; this is a keyword-overlap error, not a real topic confusion.

## KMeans (k=3) on the same TF-IDF vectors, labels NOT used
```
category  Account  Billing  Technical
cluster                              
0               5        7         13
1               7        2          0
2               0        4          0
```
- Cluster 0 top terms: billing, charged, payment, app, code
- Cluster 1 top terms: account, company, want, logged, secure
- Cluster 2 top terms: invoice, price, tax, wrong, month

**Comparison with the real categories:**
1. Cluster purity = 0.63 and Adjusted Rand Index = 0.17, so unsupervised clusters only partly recover the real categories.
2. Dominant category per cluster: {0: 'Technical', 1: 'Account', 2: 'Billing'}; clusters whose top terms are shared words (not topic words) mix categories.
3. KMeans groups by shared vocabulary, not by the business meaning of a label, so it is good for discovering themes but the supervised model is needed to assign the official category.