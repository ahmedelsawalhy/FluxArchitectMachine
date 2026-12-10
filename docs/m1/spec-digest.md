# M1 spec digest

One line per spec: what it decides, the milestone that drafts it, who drafts it, and what is open. Generated from `spec/skills/*.md` at the M1 closeout; the five pilot specs (marked *) are read in full by the owner, the rest are re-confirmed at their milestone's entry.

| Skill | Milestone | Decisions owned | Drafting tier | Open questions (count; first) |
|---|---|---|---|---|
| F1 Framing, vision and business case | M3 | 4: D-F1-01 to D-F1-04 | Sonnet | 3; Which Microsoft business case page to cite; none in the inventory |
| F2 Cost, licensing and capacity | M3 | 5: D-F2-01 to D-F2-05 | Sonnet | 2; Do billing or entitlements differ by region for UAE or KSA |
| F3 Governance, operating model and adoption | M3 | 4: D-F3-01 to D-F3-04 | Sonnet | 3; Rules for all four decisions |
| F4 Quality attributes and Well-Architected review | M3 | 4: D-F4-01 to D-F4-04 | Sonnet | 3; Azure Well-Architected and accessibility standard URLs not in inventory |
| F5* Decisions, risks and options appraisal | M2 | 3: D-F5-01 to D-F5-03 | Sonnet | 3; ADR threshold (cost, risk or residency level) |
| F6 Responsible AI and data governance | M3 | 3: D-F6-01 to D-F6-03 | Sonnet | 4; Do C1 and C2 or sector overlays supply class names |
| F7* Residency and sovereignty | M2 | 6: D-F7-01 to D-F7-06 | Opus | 4; Requirements per class (C1, C2) |
| P1 Platform and app selection | M4 | 7: D-P1-01 to D-P1-07 | Opus | 4; Which page lists Power Platform and Dynamics 365 regions |
| P2 Dataverse design | M4 | 9: D-P2-01 to D-P2-09 | Sonnet | 3; Which page gives Dataverse regions and backup location |
| P3 Power Pages and external apps | M4 | 4: D-P3-01 to D-P3-04 | Sonnet | 3; Which Learn pages cover Power Pages authentication and anonymous access limits |
| P4 Power Automate and process automation | M4 | 5: D-P4-01 to D-P4-05 | Sonnet | 3; Which Learn page gives flow limits and run-only user rules |
| P5* Copilot Studio and agents | M2 | 7: D-P5-01 to D-P5-07 | Opus | 4; Does Copilot Studio have a verified processing record for the UAE and KSA |
| P6 Administration and platform governance | M4 | 6: D-P6-01 to D-P6-06 | Sonnet | 4; Which page lists Power Platform geographies and tenant home location effects |
| A1 Landing zone, networking, edge and Power Platform connectivity | M5 | 4: D-A1-01 to D-A1-04 | Sonnet | 2; Which Learn pages cover Power Platform VNet support |
| A2 Identity | M5 | 5: D-A2-01 to D-A2-05 | Sonnet | 3; D-A2-03 needs components from steps 4 to 8; it runs at step 3 |
| A3* Integration and messaging | M2 | 6: D-A3-01 to D-A3-06 | Sonnet | 1; Do Learn pages state messaging residency |
| A4 API management and AI gateway | M5 | 4: D-A4-01 to D-A4-04 | Sonnet | 3; D-A4-01 feeds A1 (step 5) but runs at step 6 |
| A5 Foundry and AI platform | M5 | 5: D-A5-01 to D-A5-05 | Opus | 2; Which page lists model availability by region for UAE and KSA |
| A6 Data and analytics | M5 | 4: D-A6-01 to D-A6-04 | Sonnet | 3; Purview Data Map status differs between inventory and register |
| A7 Application hosting and data stores | M5 | 3: D-A7-01 to D-A7-03 | Sonnet | 3; Do Learn pages state compute and store residency |
| A8 Security and threat modelling | M5 | 4: D-A8-01 to D-A8-04 | Sonnet | 3; Which threat model methods to compare |
| A9 Observability, operations and resilience | M5 | 4: D-A9-01 to D-A9-04 | Sonnet | 3; Dataverse DR and Azure Backup pages missing from inventory |
| X1 ALM and DevOps | M6 | 5: D-X1-01 to D-X1-05 | Sonnet | 3; No first-party GitHub or Terraform source in inventory |
| S1 Pre-sales and proposal | M6 | 3: D-S1-01 to D-S1-03 | Sonnet | 4; D-F1-01 reads S2 requirements yet feeds S1, which runs first: which draft does S1 read? |
| S2 Discovery, requirements and fit-gap | M6 | 3: D-S2-01 to D-S2-03 | Sonnet | 5; Candidate products for D-S2-03 come from P1, which reads D-S2-03: where do they start? |
| S3* Design a solution | M2 | 4: D-S3-01 to D-S3-04 | Opus | 4; Step 7 applies only after D-P1-03 (step 2): how does D-S3-01 re-run when a later record changes applicability? |
| S4 Test and acceptance | M6 | 3: D-S4-01 to D-S4-03 | Sonnet | 4; Test tools are absent from the product inventory: which names and pages? |
| S5 Data and platform migration | M6 | 4: D-S5-01 to D-S5-04 | Sonnet | 3; D-S5-01 tooling overlaps D-A3-02 (Data Factory, Fabric pipelines): where is the line? |
| S6 Release, cutover, hypercare and operate | M6 | 3: D-S6-01 to D-S6-03 | Sonnet | 5; The title says operate, yet no decision covers operation beyond D-S6-03: confirm |
| C1 UAE regulatory and residency context | M3 | pack (15 items) | Sonnet | 5; Official URLs for the issuers marked "to find" |
| C2 KSA regulatory and residency context | M3 | pack (16 items) | Sonnet | 6; Official URLs for the issuers marked "to find" |

Decisions owned across the 29 skills: 131 (catalogue: 131 decisions, of which 5 are cross-cutting, none owned twice).

Amended 2026-12-10 (OD15, OD20, OD21): seven decisions added by splits and D-F7-06.

Amended 2026-12-10 (OD22 items 2 and 4): the scenario-seed limit is two to four per skill (the seed counts in the table above are as the M1 specs wrote them); the A8 and A9 key-input reads are added to the catalogue and their Inputs tables, so the open question on key inputs missing from the catalogue is answered in both specs (D-F2-04 stays a loop-back feed to A9). The decision count stays 131.
