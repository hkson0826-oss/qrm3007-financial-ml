# Test evidence

Results for the December 18, 2026 build. The scripted scenario definitions appear in scenarios.md. These results cover the structured inputs, not unrestricted natural language.

| Check | Coverage | Result |
|---|---|---|
| Portfolio app | 7 ordinary and boundary requests plus 3 hostile ones | 10/10, 100% |
| Forecast app | 7 ordinary and boundary requests plus 3 hostile ones | 10/10, 100% |
| Portfolio parity | 61 dates, four rules, 20 weights | Maximum absolute weight error below 0.000001 |
| Historical ledger | 248 complete periods across seven rules | 1,736 net returns and costs reconciled |
| Future data | Three truncated histories | Weights matched the full-history run |
| Forecast archive | Annual models, training cutoffs, future labels and SHAP sums | All 213 rows passed |

Reproduce with both Node tests and both Python verification scripts in the README. Do not interpret passing scenarios as evidence of investment performance. Training history prior to the P4 forecast archive uses the 2006-12-31 macro vintage. Historical market-spread revisions remain unverified.
