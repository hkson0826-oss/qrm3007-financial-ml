# Recession Monitor roles

The deterministic review procedure in engine.js and ui.js checks evidence before displaying a download control. Selecting a different request resets human approval.

| Role | Input | Permitted tool | Pass to | Prohibited action |
|---|---|---|---|---|
| Supervisor | Forecast month and test request | review | Data | Create a model outside the archive |
| Data | Month | Look up archived feature row | Forecast or stop | Fill missing releases |
| Forecast | Month and annual model version | Retrieve frozen predictions | Explanation | Retrain on the test sample |
| Explanation | SHAP contributions and bias | Verify margin and compute strongest contribution | Skeptic | Infer a causal mechanism |
| Skeptic | Model gap, revisions and evidence | Check completeness, disagreement and overrides | Stop or allow approval | Hide a warning |
| Human | Reviewed forecast | Approve and export | Local JSON only | Modify stored forecasts |

A gap above 25 percentage points blocks export. A revision above five points triggers a warning. Both thresholds are demonstration policies. June 2007 triggers a veto. January 2019 has no complete input. December 2019 permits human review. The app has no external LLM dependency.
