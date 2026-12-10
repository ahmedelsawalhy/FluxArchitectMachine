# Taxonomy lock (M1.3)

Status: locked 2026-12-09 after gate D (light, approve-with-changes, changes applied). Entry for the 29 level-2 specs (M1.4). Decisions below take effect when gate D has no open blocker and the owner has not
overridden them; each has a recommendation and a reason so that the owner can change one cheaply. The owner's questions are at the end.

## 1. The four open needs

The catalogue's "open until M1.3" list had four needs with no owner. Each gets one new decision in one skill. Other skills consume the record and never re-decide it.

| Need | Owner | New decision | Placed in S3 step | Why this owner and not another |
|---|---|---|---|---|
| Arabic and right-to-left support, localisation | P1 | D-P1-07 Choose the language and localisation approach per experience, starting with whether Arabic and right-to-left matter for each channel (where they do not, the option is "not in scope" and nothing is constrained): Arabic and right-to-left layout, multilingual content, translation, regional formats | 2 (platform choice, after D-P1-02) | The need decides which app type and platform can serve it, so it belongs where the platform is chosen. P3 (portals), P5 (agents) and A5 (model language quality) read the record. Rejected: a separate skill (too small to justify a catalogue entry and its load cost); P3 (the need is wider than portals). |
| SharePoint or Microsoft 365 versus Dataverse for documents and content | P2 | D-P2-07 Choose where documents and content live: SharePoint or Microsoft 365, Dataverse file and image columns, or Azure Storage, and how records link to them | 4 (data, before D-P2-05 so that capacity reads where files live) | P2 already owns search, retention and capacity (D-P2-05). If the choice is Azure Storage, A7 sets the tier under D-A7-03; D-A7-02 and D-P2-05 read D-P2-07 and do not re-decide the store. Rejected: A7 (it would decide documents without the Dataverse and Microsoft 365 options); P1 (D-P1-04 chooses the operational data platform, not content). |
| Microsoft 365 Copilot extensibility (declarative agents) | P5 | D-P5-06 Choose the extension approach when Microsoft 365 Copilot is a channel: declarative agent, API plugin or MCP tool, Copilot connector, or a Copilot Studio agent published to it | 7 (AI, after D-P5-04) | D-P5-04 already picks Microsoft 365 Copilot as a publishing target; the extension choice follows it. D-P5-06 reads D-P1-03 (the platform choice among Copilot Studio, Foundry and custom code), and a declarative agent built without any Copilot Studio agent is an open question for the owner (section 4, question 3). Rejected: A4 (MCP exposure is a gateway decision, D-A4-03; the Copilot-side choice is not). |
| Notification services (email, SMS, voice) | A3 | D-A3-06 Choose the notification service per channel: Power Automate connectors, Azure Communication Services, or a third-party platform | 6 (integration, after D-A3-05) | It is an integration-service choice, the same shape as D-A3-02 and D-A3-03; the trial scenario TR-01 (the options appraisal for citizen notifications) already treats it this way. P4 (flows) reads the record. Rejected: a new skill; P4 (the Azure and third-party options are outside Power Platform). |

Each new decision has a residency line in the catalogue: where the service processes and stores content per country, and, for D-A3-06, where delivery logs sit and whether the service reaches national numbers.
The catalogue grows from 120 to 124 decisions (Power Platform 30 to 33, Azure 38 to 39); S3 steps 2, 4, 6 and 7 each gain one decision. The S3 run ceiling in `spec/budget.md` section 3
grows by one decision section per addition (420 tokens each, assumption A-14), 106,540 to 108,220; M2 measures it.

## 2. Scope wording in ROADMAP section 3

Checked line by line against the catalogue: region per country is F7's (D-F7-02; ROADMAP F7, P6 and A5 lines already say so); edge and WAF is A1's (D-A1-04; the P3 and A1 lines say so);
the design review is split, F4 owning the method (D-F4-03) and S3 the readiness verdict (D-S3-04; the F4 and S3 lines say so). No conflict remains in section 3. The four new decisions are added to the P1, P2, P5 and A3 lines.

## 3. Findings carried to this lock

- **F-001 (placement of D-P6-02 and D-P6-03).** Their catalogue inputs are the connectors named in the *requirements record* and the AI features used, both known at entry, so step 1d does not breach the step order rule.
  The gap is a connector or AI feature chosen later in step 6 or 7 that the 1d policy does not allow. Decision: keep both at step 1d as the baseline (deny by default; AI and cross-border features off unless an enabling decision exists) and add a loop-back case in `spec/s3-flow.md`:
  a step that selects a connector or AI feature outside the policy re-opens D-P6-02 or D-P6-03 with the addition and re-runs the records that cite it from the step that selected the addition. An addition that moves data across a border is a residency exception: F7 takes D-F7-03 and the owner signs off. Closed.
  The catalogue input for D-P6-03 is read as "AI features named in the requirements record", which is known at entry.
- **F-006 (two-country pack size).** `spec/budget.md` A-15 already shows 11,310 at maximum sizes against 11,500 (about 11,795 with the measured common file; since OD22 an estimate re-measured at the first checkpoint), with each core pack planned at about 1,500 words (A-11). Decision: keep 1,500 words as the planning guide in the C1 and C2 specs; since OD14 and OD15 (2026-12-10) it is not a cap, legal content is never trimmed to fit, and the measured size is reported to the owner;
  a residency-core extract per pack remains the fallback only if M3 measures a fail. Closed here, measured at M3.
- **F-008 (source or rendered words).** Decision: the 1,200-word budget counts the **rendered** body, because the rendered body is what the agent loads. L01 already measures it; authors aim at about 1,100 source words
  to leave room for the markers' expansion. Closed; `spec/skill-format.md` says "rendered body" and now states the 1,100-word aim.
- **F-011 (inventory path, `depends_on`, trigger layout).** Inventory path: `inventory/names.yml` (L08 reads it; M1.1 fills it). `depends_on` in sidecars stays optional; each M1.4 spec lists the skills whose records its decisions read
  (derived from the catalogue's key inputs, no extra research); L16 checks the decision IDs a skill's sidecar names in `depends_on` at M2, not the specs. Trigger tests: the layout in `spec/test-method.md` section 5. Closed.
- **Sector overlays.** Specified in the C1 and C2 specs (M1.4) as a named list of sectors with issuer, loaded only when the engagement's sector needs one; built at M3. Core rules stay in the pack (planned at about 1,500 words, a guide; legal content is not trimmed to fit).
- **Skill ID list in code.** `tools/library/catalogue.py` holds the skill ID pattern by hand; the tooling now reads it from `spec/vocabulary.yml` (`skill_id.pattern`).

## 4. Questions for the owner

1. Do you accept the four owners in section 1 (P1, P2, P5, A3)? Recommendation: yes; the cheapest alternative to any of them is to move one decision later, which changes only the catalogue row and the S3 step table.
2. Arabic and right-to-left support is mostly a build and testing matter. Is a decision record the level you want, or should it only be a requirement checked in S4 (test) and P1's app-type options? Recommendation: keep the decision, because language support changes which app types and agent platforms qualify.
3. A declarative agent for Microsoft 365 Copilot can be built with no Copilot Studio agent at all. D-P1-03 offers Copilot Studio, Foundry or custom code and has no option for it. Should D-P1-03 gain a fourth option, or does D-P5-06 cover the case alone? Recommendation: D-P5-06 covers it (it already lists the declarative agent as an option and reads D-P1-03); add the option at M4 if P5's trials show the platform choice goes wrong without it.

Wording amended on 2026-12-10 by owner answer Q2 (`docs/m1/open-questions.md` section 1): D-P1-07 starts by asking per channel whether Arabic and right-to-left matter; the decision count stays at 124.

Amended on 2026-12-10 by OD15, OD20 and OD21: the catalogue grows from 124 to 131 decisions (Foundations 27 to 29, Power Platform 33 to 38). D-F7-06 is added; D-P2-05 is split in three, D-P4-03, D-F4-03 and D-P5-05 each in two, and D-P6-06 is split from D-P6-02. The S3 run ceiling in `spec/budget.md` section 3 moves from 108,220 to 112,060 (T0), and to 114,160 after the A8 and A9 key-input reads (OD22 item 4, recomputed with the real tools; an estimate, re-measured at the first checkpoint).
