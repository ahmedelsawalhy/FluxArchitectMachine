# Load-token calibration (T1, 2026-12-11)

Purpose: measure the tokens an agent spends reading a library file, because `spec/test-method.md` and `spec/budget.md` estimate load at 1.5 tokens per word. The measure replaces 1.5 only through a recorded test-method change at a gate (plan T1); nothing is changed here.

## Method
Ten Sonnet sub-agents, general-purpose type, two runs per condition. One condition read nothing and replied "OK"; four read one file with a single Read call and replied "OK". The measure is the total token count each sub-agent reported at completion (the same figure the ledger uses). The files are slices of this library's own plan and catalogue (the working copies are in the session scratch area and are not tracked), measured with `tools/library/words.py`.

## Result
| Condition | Words | Characters | Reported tokens (both runs identical) |
|---|---|---|---|
| Reads nothing | 0 | 0 | 54,449 |
| Prose, small | 393 | 2,411 | 63,357 |
| Prose, medium | 1,818 | 11,022 | 66,705 |
| Prose, large | 5,971 | 36,092 | 76,528 |
| Table-heavy (catalogue rows) | 1,967 | 11,641 | 67,170 |

Fitted on the three prose files: 2.36 tokens per word (2.56 characters per token), plus a fixed cost of about 8,000 tokens for the first tool call. The table-heavy file comes out at 2.41 tokens per word on the same fixed cost (about 100 tokens above the prose line). Repeat runs gave identical totals, so the run-to-run noise on this measure is nil at this resolution.

## What it means (estimates, to confirm at the first checkpoint)
- The figure includes the line-number prefix the Read tool adds, which is how a skill body is read in practice; reads through another route may differ.
- Against 1.5, the measured read cost is about 1.6 times higher (2.36 to 2.41). If it holds, the S3 steps that the budget puts at 7,650 tokens (steps 4 and 7) would measure about 12,000, above the 8,000-token step figure, and the run ceiling and the common-file load would rise by a similar factor. These are warning levels (OD22), so nothing is trimmed; the effect is on the budget basis, which waits for the first checkpoint (OD23 g).
- The fixed first-call cost of about 8,000 tokens is not part of a file's size; it is paid once per sub-agent that uses any tool.
- One tier (Sonnet) and one tool path were measured. An Opus-tier check and a read through a different route are not done.

## Decision needed
Whether to record a test-method change replacing 1.5 with a measured figure (and which route and tier it describes) is a gate decision. The plan's rule: the measured value replaces 1.5 only through a recorded test-method change at a gate.
