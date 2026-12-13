# Disposition of the existing packs (generic)

The knowledge-base pipeline (the KB) holds 34 existing packs. Each was audited in M0 (requirement R1). This file gives the outcome by
category only: counts per verdict, the library skill that takes over, and the milestone that closes the row. The per-pack table names
packs and engagement detail, so it is kept local and untracked.

## Verdicts

| Verdict | Meaning | End state |
|---|---|---|
| keep | Pipeline-specific, outside the library's scope | Stays a KB pack, at most a small trim |
| trim | Stays a KB pack at a reduced size | The target skill covers the generic decision content; the KB keeps only what its pipeline needs |
| merge | The decision content moves into one library skill | The pack retires at the closing milestone |
| retire | No longer needed as a pack | Removed; any live content moves to a KB role file, not to a library skill |

Interim actions from the audit (trimming, moving a pack to on-demand loading) are applied in the KB through a reviewed worktree with KB
tests and the owner's approval (M0a.2 to M0a.4, together with M2.5a and M7). Every KB-side change, including an alias-list trim, rides with
the bridge (M2.5a) or the cutover (M7); none is scheduled earlier (owner decision 4). The verdict here is the end state.

## Totals

| Verdict | Packs |
|---|---|
| merge | 21 |
| trim | 10 |
| keep | 1 |
| retire | 2 |
| **Total** | **34** |

## Merge: 21 packs into 16 library targets

| Category | Packs | Target skill | Closing milestone |
|---|---|---|---|
| Decision records and ADR method | 1 | F5 | M2 |
| Integration architecture | 1 | A3 | M2 |
| Quality attributes and Well-Architected guidance | 2 | F4 | M2b |
| Licensing and capacity | 1 | F2 | M3 |
| UAE regulatory and residency context (monolith, split) | 1 | C1 | M3 |
| Architecture method and platform architecture (platform choice, fit-gap, layer separation) | 2 | P1 (design-documentation templates also feed F5) | M4 |
| Solution design (Dataverse data and security rules) | 1 | P2 (the design statement template also feeds F5) | M4 |
| Customer-facing portal and external apps | 1 | P3 | M4 |
| Landing zone and networking | 1 | A1 | M5 |
| Security architecture | 1 | A8 | M5 |
| Operations, resilience and cost | 1 | A9 | M5 |
| Environments and ALM | 1 | X1 | M6 |
| Test strategy | 1 | S4 | M6 |
| Migration (on-premises Customer Engagement to online; data migration) | 2 | S5 | M6 |
| Transition and cutover planning | 1 | S6 | M6 |
| Business analysis, requirements, tender reading and process documentation | 3 | S2 (tender reading also feeds S1) | M2b |
| **Total** | **21** | | |

A pack whose content feeds more than one skill is assigned to the skill that owns most of it (see `spec/decision-catalogue.md` for decision
ownership); the rest is recorded as a secondary receiver in the local table. S3 is a routing table and receives no pack: the flow is the
only content it keeps. Backup and restore content goes to A9, and national digital identity onboarding rules go to C1 (see the local table).
KSA context (C2) has no predecessor pack.

## Trim: 10 packs

| Category | Packs | Related skill | Closing milestone |
|---|---|---|---|
| Verifier and review-gate packs (KB verifier method, review codes, evidence and template rules) | 3 | F4 and F5 (templates and review method) or none | M7 |
| System documentation baseline for the KB analyst | 1 | none (S3 keeps only the flow) | M7 |
| Project governance and RAID record rules | 1 | F5 | M7 |
| Pipeline method packs (source triage, meeting notes, technical writing, translation) | 4 | none | M7 |
| Product-name alias list | 1 | alias map in the facts register (`facts/aliases.yml`) | M7 |
| **Total** | **10** | | |

## Keep: 1 pack

| Category | Packs | Related skill | Closing milestone |
|---|---|---|---|
| Diagram and visuals rendering rules tied to the KB code | 1 | none | M7 |

## Retire: 2 packs

| Category | Packs | Note | Closing milestone |
|---|---|---|---|
| Rules for a paused diagram role | 1 | Cannot be expressed in the current spec; unverified sources | M7 |
| Code documentation for one rarely used extraction role | 1 | Content moves into that role's file | M7 |

## Library skills with no predecessor pack

F1, F3, F6, F7, P4, P5, P6, A2, A4, A5, A6, C2 are built from research.
P1 and P2 take the platform-architecture and solution-design packs and add research for the gaps below. S1 has no predecessor pack of its own; it receives the
tender-reading checklist from the business analysis group. The audit confirms the gaps (Copilot Studio, Foundry and Azure OpenAI, Code Apps,
generative pages, AI Builder, Power Automate governance, elastic tables, Fabric, Monitor and Application Insights, the assumptions and risks method).

## Closing rule

A disposition row closes when its closing milestone's exit holds: the replacing skill is released with evidence, or (for M7 rows) the KB
cutover is approved by the owner. A milestone does not close with an open disposition row for a pack it replaces (ROADMAP 4, standard exit);
the M8 coherence review checks that none is open.
