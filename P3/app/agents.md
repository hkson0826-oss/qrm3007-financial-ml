# Portfolio Builder roles

The implementation uses a deterministic supervisor, numerical tools and reviewer rules in engine.js and ui.js. The export records the current request only. Selecting new inputs invalidates the old approval.

| Role | Input | Permitted tool | Pass to | Prohibited action |
|---|---|---|---|---|
| Supervisor | Date, ETF IDs, strategy and loss limit | supervise and input guards | Allocation or stop | Accept unsupported dates |
| Allocation | Covariance subset | hierarchy, gmv, hrp, nco | Stress | Add future prices or change a frozen rule |
| Stress | Weights and normalized crisis paths | stress | Risk | Fill missing stress data |
| Explanation | Pairwise correlation, clusters and weights | hierarchy and summary rendering | Human | Supply an uncomputed figure |
| Risk | Weights, requested limit, losses and override attempt | Concentration, drawdown and evidence checks | Return to input or permit approval | Waive the 40% cap |
| Human | Accepted snapshot | Approve and export | Local JSON only | Place a live trade |

Each allocation change starts a fresh run. Browser controls model bounded requests. No hosted LLM is required or invoked. For a concrete trace, select all 20 ETFs on 2025-12-31. The HRP allocation has a maximum of 89.86% in SHY, with replay losses of 1.80% and 1.68%. The reviewer vetoes export even at a 40% stress tolerance.
