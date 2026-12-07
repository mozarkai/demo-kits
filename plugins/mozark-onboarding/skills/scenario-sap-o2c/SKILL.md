---
name: scenario-sap-o2c
description: Onboarding scenario "Our ERP passes UAT on screen, yet invoices go out wrong". SAP S/4HANA Order-to-Cash assurance on the Lumora Consumer Brands sandbox (or the person's own sandbox) - a data pack and 11 business policies become requirements and test cases, key checks are automated in Web Studio on SAP GUI for HTML, a three-layer test (screen, OData API, posting status) runs on the CDP hub, and Failure Intelligence explains each policy gap. Use for SAP, ERP, order-to-cash, billing, tax or segregation-of-duties testing.
---

# Scenario: SAP Order-to-Cash assurance (Lumora)

**Problem:** an ERP change passes user acceptance on screen, but invoices still go out without tax, duplicate orders slip in, and an invoice "saved" on screen never reaches accounting. Screens alone cannot prove what SAP posted.
**Modules:** TCM (knowledge base, AI Author, requirements, runs), Web Studio (Automate with AI on SAP GUI for HTML, Secrets, Variables), code generation, CDP hub, Failure Intelligence.
**Time:** 60–90 minutes. **Credits:** keep AI Author jobs to 2–4 policies (all 11 policies with about 60 test cases used more than a Free month); Web Studio about 0.03 per instruction.

Files: `${CLAUDE_PLUGIN_ROOT}/scenarios/sap-o2c-lumora/` — `data-pack.md` (Part A facts, Part B policies C-01..C-11), `sandbox-spec.yaml`, `byo-sandbox.md`, `code/test_o2c_three_layer.py`, `app.json` (known gaps).

## 0. Which SAP system?
Ask: "Do you want to use Mozark's Lumora sandbox, or your own SAP S/4HANA sandbox?"
- **Lumora:** the person needs the host address and UI user from their Mozark contact; Claude never invents or guesses them. Read `app.json` for what the sandbox is expected to show.
- **Own sandbox:** walk through `byo-sandbox.md` steps 1–4 with them first (firewall, users, OData services, data pack). Do not continue until the OData `$metadata` test passes and the UI user can sign in once in a normal browser.

## 1. Project and secrets
Organisation, app ("SAP S/4HANA 2025 – client 500"), project ("Lumora O2C Assurance"), default organisation, as in scenario-org-setup. The person adds the org secret for the SAP UI password in *Web Studio › Secrets* themselves (Claude never handles it) and a global variable `sap_base_url`.

## 2. Policies to requirements to tests
- `upload_document` with `data-pack.md` (or their own), named "<Company> O2C data pack and business policy".
- One requirement per policy C-01..C-11 (`tcm_create_requirement`, status `Draft`, acceptance = the "Evidence that proves it" column).
- AI Author in TCM (*Test Cases › AI Author › Create test cases › From requirements*), 2–4 policies per job. Suggested first job: C-03 tax, C-07 zero quantity, C-08 duplicate reference.
- Review: check every expected value against Part A (in an earlier run the AI computed 10,002.09 for 1,541 × 6.49; correct is 10,001.09).

## 3. Automate on SAP (Web Studio)
For each chosen test case: *Scripts › Automate with AI*. Edit the plan before running:
- Start URL `${global.sap_base_url}/sap/bc/gui/sap/its/webgui?~transaction=VA01&sap-client=500&sap-language=EN`. With a self-signed certificate add a first step: "If 'Your connection is not private' appears, click Advanced, then Proceed".
- Login step: "Type MZK_DEMO into User, type `${secret.org.<secret name>}` into Password, click Log On".
- Use SAP's own titles in checks ("Create Sales Documents"), exact values from Part A, and click "the first empty cell in the Material column" style instructions for item grids.
- Expected on Lumora: C-03, C-07, C-08 and C-09 checks fail (see `app.json` knownGaps); others pass. Stop and Save after a failed check (it is not kept in the script; the code layer adds it).

## 4. Three layers on the CDP hub
Generate the bundle from one SAP script (*Report › Playwright › Download*), add `code/test_o2c_three_layer.py`, set its environment variables (the person types the passwords into their own shell), then `MOZARK_ARGS=--ignore-certificate-errors pytest -v --hub --junitxml=junit.xml`.
- TC-29 (C-03): invoice tax on screen and in `API_BILLING_DOCUMENT_SRV`. Lumora: TaxAmount 0.00 → fails.
- TC-11 (C-05): VF01 says "Document … has been saved", but `AccountingPostingStatus` is not `C` → fails. The screen alone would have passed it.
Upload `junit.xml` to *TCM › Test Runs › Upload Report*.

## 5. Why it failed
Read Failure Intelligence (`tcm_get_run_failure_analysis`). On Lumora it reported TC-11 as *Actual bug: invoice not posted, status A instead of C, policy C-05*. Point out that confidence was moderate because API and database evidence has no channel into FI yet; attach the `EVIDENCE` lines from the pytest output to the failing step.

## Finish
Summarise per policy: passed, failed with evidence, not covered. On Lumora, never revert the planted demo settings yourself; on their own sandbox, list every order, delivery and invoice the run created (they are real documents) so the owner can reverse them.
