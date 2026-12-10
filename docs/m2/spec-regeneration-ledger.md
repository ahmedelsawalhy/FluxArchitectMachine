# Spec regeneration ledger (OD17)

Budget: about 7,000,000 tokens (OD17), raised by the owner to about 13,000,000 (OD18, 2026-12-10), outside the M2 table. Notice to the owner at 100% of 13,000,000; stop and re-plan at 125% (16,250,000). (The 100% notice at 7M was given after batch 3.) Figures are sub-agent totals reported by the harness (lower bounds; they may include cached reads); the main thread is excluded.

| Batch | Work | Sonnet | Opus | Running total | % of 7M |
|---|---|---|---|---|---|
| 0 (before OD17, not counted) | Regenerate F7, A3, S3, F5, C1, A2; compare | 1,705k | 273k | n/a | n/a |
| 0 apply and 1 regenerate | Apply batch 0 to six tracked specs (6 agents); regenerate P5, C2, A1, A5, A6, F6 (6 agents) | 2,629k | 0 | 2,629k | 38% |
| 1 compare and apply | Opus comparison of P5, C2, A1, A5, A6, F6 (Opus 302k); apply to the six tracked specs (Sonnet 959k) | 959k | 302k | 3,890k | 56% |
| 2 regenerate | Regenerate X1, A9, F2, A8, S5, F1 (6 Sonnet agents) | 2,001k | 0 | 5,891k | 84% |
| 3 regenerate | Regenerate P1, P2, P3, P4, P6, F3 (6 Sonnet agents) | 1,417k | 0 | 7,308k | 104% |

Notice to the owner given at 100% (batch 3). Work paused before comparing and applying batches 2 and 3 and before regenerating batch 4. Projection to finish: batch 4 regeneration (7 specs) about 1.7M; three comparisons about 0.9M; three apply runs about 3M; total about 12.9M (184%). The 125% stop line is 8,750,000.
