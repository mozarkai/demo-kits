---
name: scenario-code-on-cdp-hub
description: Onboarding scenario "We want real test code in our repo and CI, run on Mozark browsers". Takes the Web Studio web script, generates its Playwright (pytest) bundle, adds the checks a recording cannot capture, runs it on the Mozark Playwright CDP hub, records the result in a TCM test run with hub screenshots as evidence, and lets Failure Intelligence explain each failure. Teaches code generation, Test Infrastructure (Hub Automation) and Failure Intelligence.
---

# Scenario: from recorded script to code on the CDP hub

**Problem:** recorded tests are fine for smoke checks, but the team wants code it owns, in git and CI, on real browsers without running a browser farm.
**Modules:** Web Studio code generation, Test Infrastructure › Hub Automation › Playwright (CDP hub), TCM test runs, Failure Intelligence.
**Time:** 20 minutes. **Credits:** none for code and runs; Failure Intelligence runs automatically.
**Needs:** Python 3.10+ on the person's machine (Claude runs the commands).

## Steps
1. **Generate the code.** In the web script report (*TCM › test case › Scripts › Report › Studio*), open the **Playwright** tab. Web Studio generates a pytest bundle: the test file, `optics_helpers.py` (smart locator fallbacks, screenshots), `conftest.py` (local or hub mode), `requirements.txt`, `README.md`, `.env.example`. Press **Download** and unzip into `./mozark-tests/<test name>/`.
2. **Read it together.** Show that each recorded step became one `perform_action(...)` line with several fallback locators, and that the C++ check is missing (the recording stopped at the bug).
3. **Add the missing checks.** Create `test_search_checks.py` next to it from `${CLAUDE_PLUGIN_ROOT}/scenarios/edu-learning/code/test_search_checks.py`. It checks that `/api/courses` never returns 5xx for C++ (TC-11) and that "python " returns the same count as "python" (TC-12). Each step calls `page.screenshot()`; the hub only stores screenshots the script takes.
4. **Install.** `python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt`. No browser download is needed for hub runs.
5. **Credentials.** The person creates a user API key (*Admin › Integrations › API keys*) and sets `MOZARK_USERNAME` and `MOZARK_API_KEY` in their shell, or copies their session token from *Test Infrastructure › Hub Automation › Playwright* into `MOZARK_TOKEN`. Never paste it into chat; never commit `.env`. Also set `MOZARK_PROJECT_ID` (from `mozark_get_active_context`) and, outside production, `MOZARK_HUB_URL` (from `playwright_get_hub_config`).
6. **Check the hub, then run.** `playwright_hub_health`, then `pytest -v --hub --junitxml=junit.xml` (add `MOZARK_NETWORK_LOGS=true MOZARK_CONSOLE_LOGS=true MOZARK_VIDEO=true` for richer evidence).
   Expected on the practice app: the generated test **passes** (it has no check), TC-11 **fails** with `500 …/api/courses?search=C%2B%2B`, TC-12 **fails** with `'02 RESULTS' vs '00 RESULTS'`.
7. **See it in Test Infrastructure.** `playwright_list_sessions` shows the run (for example `cdp-… · Completed · 7 shots`). The person can open it under *Test Infrastructure › Sessions*.
8. **Record the result in TCM.** `tcm_create_test_run` with TC-11 and TC-12, `tcm_add_test_cases_to_run`, then `tcm_execute_testcase_owncloud` for each with the step results from pytest. Attach the hub screenshots to the failing step with `playwright_attach_session_evidence` (run, test case, step, session id).
9. **Why did it fail?** Failure Intelligence starts by itself on a failed run (`tcm_get_run_failure_analysis` to read it; `tcm_analyze_failed_run` to re-run it). In the dry run both were *Product bug* (61% and 54% confidence, "requires human review"). Ask the person to accept or correct each verdict in *TCM › Test Runs › run › Failure analysis*: this is how the team teaches it.

## CI
`.github/workflows` example: install, set the two secrets, `pytest --hub --junitxml=junit.xml`, then upload `junit.xml` in *TCM › Test Runs › Upload test report* (titles must start with `TC-n:` to match test cases). Hub runs start when the code connects, so scheduling is the CI's job.

## Finish
Next: **scenario-test-data** (realistic learners for these tests) or **scenario-api-ui-journey**.
