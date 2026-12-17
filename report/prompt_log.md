# Development log, 18 December 2026

Summaries of the implementation requests and checks, without personal correspondence.

1. Reproduce the assigned ETF and recession tasks within the proposal scope. No extra research hypothesis or alternative allocation strategy.
2. Audit each data window before model fitting. Retrieve Yahoo adjusted closes and FRED inputs. Query archived macro releases in small batches and withhold dates where observations are missing.
3. Compare the four allocation rules and the three denoised variants. Freeze one clustering specification. Audit costs, dates, weights, robustness and the source of concentrated allocations.
4. Use four fixed probability models. No tuning after inspecting evaluation outcomes. Validate SHAP additivity, purged label windows and stored model predictions.
5. Create offline-capable apps with explicit tool outputs, reviewer vetoes and user approval. Exercise the normal and hostile scenarios.

OpenAI Codex assisted implementation and testing. Claude Code was not authenticated. The .claude/agents definitions describe an optional review workflow and are not evidence of a Claude Code run. The deployed agents are deterministic programs.
