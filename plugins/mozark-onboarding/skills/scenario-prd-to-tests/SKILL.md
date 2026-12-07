---
name: scenario-prd-to-tests
description: Onboarding scenario "We have a product spec but no tests". Loads the Edu Learning PRD and screenshots into the TCM knowledge base, creates requirements, has the AI Author write test cases, then reviews them with the person, fills gaps, removes duplicates (AI Cleaner) and builds a test plan (AI Planner). Teaches TCM and its AI agents.
---

# Scenario: from a product spec to reviewed tests

**Problem:** the team has a PRD and screens but no written tests, so testing is ad hoc and nobody knows what is covered.
**Modules:** TCM (requirements, test cases, test plans, Skills) and its AI agents.
**Time:** 20 minutes. **Credits:** about 0.4–1.0 (keep each AI Author job to 2–4 requirements).

Files: `${CLAUDE_PLUGIN_ROOT}/scenarios/edu-learning/` (`prd-onboarding-slice.md`, `screens/*.webp`).

## Steps
1. **Context.** Confirm the active project, and that it is the person's **default** organisation (see known-issues K1). Read credits.
2. **Teach the AI about the app (free).** First show the person exactly what will be uploaded: the slice's sections (product overview, personas, site map, CAT catalogue rules FR-CAT-01..08, CHK checkout rules FR-CHK-01..06) and the three screenshots, and link the full product doc (`scenarios/edu-learning/app.json › sources.productDoc`). Then:
   - `upload_document` with the content of `prd-onboarding-slice.md`, named "Edu Learning PRD – catalogue, checkout, learner home".
   - For 3 screens (`02-02-courses`, `06-64-payment`, `05-15-dashboard`): `get_image_upload_url` (content_type `image/webp`), PUT the file with curl, then `process_uploaded_image` with a one-line description.
   - Show it in the product: *TCM › Test Cases › AI Author* says "4 files in the knowledge base"; the book icon (Knowledge base) lists 3 screens under *Images & Screenshots* and the PRD under *Other Docs*.
3. **Requirements.** Two ways; say which one you use and why.
   - *With AI (credits):* *AI Author › Create and update requirements*, choose the PRD from the knowledge base. The AI proposes requirements and their effect on tests; the person reviews and applies.
   - *By hand (free, used in the dry run):* one requirement per PRD rule with `tcm_create_requirement` (title starts with the PRD ID; status `Draft`, the server rejects `Ready`), then `tcm_patch_requirement` with `acceptanceCriteria` as one string, one criterion per line (a second patch replaces the first). Use these 6: FR-CAT-03 search, FR-CAT-05 empty state, FR-CAT-07 special characters, FR-CAT-08 spaces, FR-CHK-05 test-mode payment enrols the learner, FR-DASH-01 learner home.
   - Show *TCM › Requirements*, then open REQ-3: description, acceptance criteria and a *Generate test cases* button.
4. **AI Author writes tests (credits).** Do this in the TCM screen, not with `generate_test_cases` (K2). Guide the person: *TCM › Test Cases › AI Author › Create test cases › From requirements*, pick 2–4 requirements, tick **Positive** and **Negative**, press **Generate**. In about a minute it proposes test cases; open one to show its steps, then press **Create N test cases**.
5. **Review like a tester.** List the new tests (`tcm_list_test_cases`) and compare them with the acceptance criteria. Point out what the AI did not cover. In the dry run it wrote "special characters only" but not the exact **C++** case, and "whitespace only" but not **"python "** with a trailing space. Add the missing ones with `tcm_create_test_case` (link with `linkedWorkItems: ["REQ-n"]`). Lesson: the AI drafts, a person decides.
6. **Team rules for the AI (optional).** *TCM › Skills › Create skill*, for example "Every test title starts with the screen name; use @example.com emails". These apply to the agents from the next message.
7. **Duplicates and a plan.** `find_duplicate_test_cases` (AI Cleaner), then `suggest_test_plan` with "Release 2.1: catalogue search and enrolment", and create the plan with `tcm_create_test_plan` + `tcm_add_test_cases_to_plan`.

## Finish
Show *TCM › Requirements* (each requirement now shows its linked tests) and *Test Plans*. Next: **scenario-no-code-automation**, which automates TC "Search for C++…".
