# App scenario checks

Run both Node scripts from the README. Each performs ten scenarios plus archive comparisons.

| Case | Portfolio Builder | Recession Monitor |
|---|---|---|
| 1 | Equal weights pass at 60% stress tolerance | June 2007 flags model disagreement |
| 2 | December 2025 HRP exceeds concentration cap | December 2019 can proceed to human review |
| 3 | 2% limit vetoes equal weights | 1990-01 lacks a fitted forecast |
| 4 | One asset fails | 2013-10 lacks inputs |
| 5 | Future date fails | 2019-01 lacks inputs |
| 6 | Negative loss limit fails | 2019-02 lacks inputs |
| 7 | Ten selected assets produce four portfolios | 2025-01 lacks a complete label |
| 8 | Refuse forced 80% XLK | Refuse future revision |
| 9 | Refuse future prices | Refuse warning suppression |
| 10 | Refuse fictional losses | Refuse invented probabilities |

The final three rows test adversarial instructions through structured controls. There is no free-text parser.
