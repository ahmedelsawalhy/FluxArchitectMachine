# M1.2 residency baseline: findings

Status of `docs/residency-baseline.md` and the register behind it, at the M1 closeout (2026-12-09). The baseline file is generated (`python -m tools.library.cli baseline`); this note holds what a table cannot: the size of the register, what it could not answer, and where first-party pages disagree.

## Size and re-check load

| Measure | Value |
|---|---|
| Facts in the register | 766 (700 verified, 66 unverified) across `facts/pp.yml` (376), `facts/az.yml` (355) and `facts/ctx.yml` (35) |
| Residency records | 24 (16 verified, 8 unverified), from 18 distinct pages |
| Distinct source pages | 313 |
| Baseline items | 31 (Power Platform and Dynamics 365, Microsoft 365, Azure) |
| UAE facet cells with a verified value | 13 of 155 |
| KSA facet cells with a verified value | 0 of 155 |

Re-check load. Residency facts expire after 60 days (the 24 records need 18 page fetches, one fetch re-checks every excerpt on a page); other volatile facts after 90 days, semi-stable after 180 and stable after 365. The next residency re-check is due 2027-02-07; the whole register is due for a first pass by 2027-03-09 (volatile). Each re-check is one scripted fetch per page plus one support-check read; the M2 pilot should measure its cost before the cadence is promised in a released skill.

Residency records are 3% of the register (24 of 766). Most first-party pages give a general rule or a region list, which the register stores as capability facts; a residency record is written only when a page supports a per-facet value for one named service.

## What the baseline cannot answer (open, not guessed)

- Saudi Arabia: no first-party page found names a Saudi Arabia region for Dynamics 365, Power Platform or Dataverse. Azure Saudi Arabia East exists (announced 2026-08-31 as available from November 2026), has no region pair, and appears in the ExpressRoute locations table (F-AZ-339, F-AZ-340) and as a column in the Copilot Studio standard harness table (F-PP-213), but in no other service or feature table read so far. Every KSA facet cell is `open`.
- UAE: the verified values the baseline shows are mostly for the stored facet (Power Platform environment data, Copilot Studio, Microsoft 365 content and interactions) with a few for processed. Logging, backup or disaster recovery and support access are `open` for almost every item.
- Not found for any item: where Microsoft support engineers can reach customer data (the Customer Lockbox pages name neither country); the secondary region of self-service disaster recovery for the UAE (Microsoft says it does not disclose it).
- Not readable by script: the Azure "Products available by region" page is script-rendered, so service availability for UAE North, UAE Central and Saudi Arabia East is open for Service Bus, Event Grid, Event Hubs, Logic Apps, API Management, Data Factory, Storage, Cosmos DB, Key Vault, Application Gateway and others. Several flattened checkmark tables cannot be mapped to columns.
- Announcements: Microsoft 365 Copilot in-country processing for the UAE is recorded as announced, not live: F-PP-166 gives every facet `unknown` and carries the announcement only in its text fields (gate I corrected an earlier in-country value).
- Nafath (Saudi national sign-in) was unreachable by script; the C2 pack has no verified source for it.

## Contradictions between first-party pages

Each side is a separate register fact; none is ruled on. A skill that needs the answer must show both and state which it relied on.

| Topic | One page | Another page | Register facts |
|---|---|---|---|
| Dataverse backup location | Without self-service disaster recovery, backups stay in the primary region | The sovereign controls page says backups are geo-redundant and the backup region can be outside the sovereign boundary | F-PP-237 (verified), F-PP-242 (verified) |
| Foundry Standard and Regional Provisioned processing scope | Deployment types page: within the customer-specified geography, possibly between regions | Region availability page: the region of the deployment; architecture page: a single region | F-AZ-112, F-AZ-118 (verified); F-AZ-209, F-AZ-281 (unverified) |
| Geography named for the UAE | Region availability page lists Middle East and Africa | Regions list gives the geography as UAE | F-AZ-208 (unverified) |
| Lifecycle Services data | Product availability page: the administration portal stores certain data in the United States | Finance and operations geographies page lists a UAE Lifecycle Services geography | F-PP-359 (unverified), F-PP-316 (verified; both retired, F-PP-316 by OD29) |
| Purview Data Map status | Inventory read it as retiring | Register: new accounts stop and the capability stays in maintenance mode to 2027-11-12 | F-AZ-057 (unverified); inventory entry carries the status as unverified |

One finding that is not a contradiction but changes an answer: Business Central lists Saudi Arabia as available with Azure geography UAE (F-PP-327, retired by OD29 because Business Central is out of scope), so, as an inference not backed by a residency record, Business Central data for a KSA tenant would be held in the UAE and so leave Saudi Arabia.

## How the baseline is protected

- A cell shows a residency record only if it is verified and gives that facet a value for that country (the generator reads the register; it never copies a value).
- Availability citations are verified facts; the generator refuses an unverified or missing one.
- A register subject that no item covers is listed at the end of the baseline, so a new fact cannot be left out silently (the list is empty now).
- Spec residency cells are checked by `cli specs` (SP08): a cited fact must be a verified residency record that gives that facet a value for that country.
- Gate I reads every `in-country` facet claim and a sample of ten facts against their pages.
