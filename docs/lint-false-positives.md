# Lint false positives

One row per lint or spec-check finding that was wrong: the text was fine and the rule matched it. Add a row when it happens; T8 counts the rows (plan T8, ROADMAP M2.7). A true positive is not an entry, even when it was a surprise. Never quote text that a hygiene rule (L14) protects: describe it instead.

| Date | Rule | File | Quoted line | Why it is a false positive | Rule change needed |
|---|---|---|---|---|---|
| Before 2026-12-11 (date not recorded) | L14 | A spec under `spec/` (file not recorded) | Not quoted: the line holds the protected term | An exact-match term (a `=` line of the local term list) matched inside a longer, ordinary word in a spec; `scripts/scrub-check.sh` matches exact terms as substrings, with no word boundary | Match exact terms on word boundaries in `scripts/scrub-check.sh`, or list that term in its normalised form; not yet decided |
