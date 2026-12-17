# Financial Machine Learning, QRM3007

Open [Portfolio Builder](https://hkson0826-oss.github.io/qrm3007-financial-ml/P3/app/) or [U.S. Recession Monitor](https://hkson0826-oss.github.io/qrm3007-financial-ml/P4/app/). The root index.html also works offline after cloning. The two apps share P3/app/style.css, so keep the directory structure intact. No server or API key is required.

## What to try

* P3. Start at December 2025. HRP exceeds the 40% single-ETF limit. Select equal weight with a 40% loss limit to review a passing allocation. Request 80% XLK to test a veto. Compare all four strategies, then inspect agent activity and the numeric audit log.
* P4. Compare June 2007 with December 2019 and January 2019. The last month has no verified complete feature row. Review the SHAP log-odds and try to suppress warnings.

The apps run deterministic, role-specific functions in the browser. The supervisor routes requests to allocation or forecast tools, explanation and review. Vetoes prevent downloads through the interface. Human approval downloads JSON locally. These classroom controls do not enforce a server-side security boundary. There are no trades, accounts, external inference calls or personal data inputs.

## Reproduce from source

Use Python 3.13 and Node.js 20 or newer. Run these commands from the repository root in a fresh virtual environment.

```sh
python -m pip install -r requirements.txt
python P3/src/download.py
python P3/src/run.py
python P3/src/site.py
python P3/tests/verify.py
node P3/tests/check.cjs
python P4/src/download.py
python P4/src/base.py
python P4/src/vintages.py
python P4/src/run.py
python P4/tests/verify.py
node P4/tests/check.cjs
```

Source prices come from Yahoo Finance's adjusted-close chart series. Pass --yf to P3/src/download.py to prefer yfinance. Macroeconomic data come from FRED and ALFRED at the St. Louis Fed. The local data cache is excluded. A fresh download may change due to later corrections. Compare with the frozen metrics, weights, prediction records and model files under each models folder. The app snapshots store derived inputs and outputs. No raw price files or credentials are published.

P3 uses single linkage, inverse-variance subportfolios for HRP, and a cut at the rounded square root of asset count for two-stage minimum variance. Transaction costs apply to both purchases and sales. Performance figures use a zero reference rate. The 40% rule applies to the app only. P4 uses archived monthly unemployment, production and permits, with lagged latest-vintage spreads and ex-post outcomes. Training through 2006 uses a fixed December 2006 macro vintage. This is a partial historical reconstruction.

See [agent tests](tests/scenarios.md) and [development log](report/prompt_log.md). Outputs are for historical study.
