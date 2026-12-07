---
name: scenario-test-data
description: Onboarding scenario "We can't use production data and making test data takes ages". Imports the Edu Learning schema (learners, enrolments, payments) into Test Data Hub, reviews relationships, value rules and personal-data protection with the person, generates a related dataset, reads and exports it, and shows how to use it in tests. Teaches Test Data Hub.
---

# Scenario: realistic test data without production data

**Problem:** tests need believable learners with enrolments and payments that hang together, but copying production is not allowed and hand-made spreadsheets go stale.
**Module:** Test Data Hub (TDH). **Time:** 10–15 minutes. **Credits:** about 0.01 for 100 rows.

Read `get_workflow_rules("tdh")` first and follow it: the person decides what goes into the schema; Claude proposes and says who changed what.

## Steps
1. **Import.** `tdh_import_ddl` with `${CLAUDE_PLUGIN_ROOT}/scenarios/edu-learning/tdh/edu-learning.sql` (dialect `postgres`). Nothing is saved yet.
2. **Review with the person** (one short list, plain words):
   - Relationships: the import assumed one enrolment per learner and one payment per enrolment. Ask how many enrolments a learner really has (suggest 1–3).
   - Columns that can be empty in the source but will always be filled (phone, city, progress, coupon). Fine for testing; say so.
   - Value rules: suggest real program names (the five in `edu-learning-model.reviewed.json`), real fees (1500, with coupon prices), statuses `paid` (85%), `refunded`, `failed`.
   - Personal data: email and phone are flagged. **Teach the trade-off:** masking turns values into `masked_…`, which is right for imported real data but breaks sign-up tests. Generated data is already fictional, so for this practice set choose *none*, or keep emails on `@example.com`.
   - A one-line description, for example "An online course marketplace: learners sign up, enrol in mentor-led programs and pay a one-time fee, sometimes with a coupon."
3. **Save.** Check the name is free (`tdh_list_models`), then `tdh_save_model` with the reviewed entities and relationships and the agreed `context`. Note: the tool may answer with an empty error even when the save worked; confirm with `tdh_list_models` (known-issues K6).
4. **Estimate, then generate.** `tdh_estimate_relational` with `volumes: {"learners": 20}` → about 20 learners, 40 enrolments, 40 payments. On the person's yes, `tdh_generate_relational`, then poll `tdh_get_job` with `jobId` until complete (about a minute).
5. **Look at it.** `tdh_get_dataset_rows` (`datasetId`, `entityName`) for a few learners and their enrolments. In the browser: *Test Data Hub › Datasets*.
6. **Use it.** Export CSV (`tdh_create_dataset_export`, then `tdh_get_dataset_export` for the link). Show two uses: a Web Studio **Dataset** (*Web Studio › Datasets*, columns named after variables like `email`) to run one script per row, and a pytest parametrised test reading the CSV. Datasets expire after 15 days.

## Finish
Explain reservations (*TDH › Reservations*) for teams that share data, and that a schema edit saves a new version. Next: **scenario-api-ui-journey**.
