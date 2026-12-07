---
name: scenario-no-code-automation
description: Onboarding scenario "Manual testing takes days every release, and nobody here writes code". Turns a written TCM test case into an automated web script with Web Studio's Automate with AI (plain-English plan run in a cloud browser), saves it to the test case, replays it, and shows how a real bug appears while automating. Teaches TCM Scripts tab and Web Studio Interact.
---

# Scenario: automate a manual test without writing code

**Problem:** every release someone clicks through the same checks by hand. The team has no automation engineers.
**Modules:** TCM test case › Scripts › Automate with AI (Web Studio Interact), Replay, the session report.
**Time:** 15–20 minutes. **Credits:** about 0.03 per instruction (a 3-step test is about 0.1–0.2).

Uses the test case "Search for "C++" shows programs or the empty state without an error" from **scenario-prd-to-tests**. If it does not exist, create it with `tcm_create_test_case` (3 steps: open /courses and expect 25 programs; type C++ and expect results or "Nothing matches." without an error; type ( and expect no error toast).

## Steps (the person clicks; Claude explains)
1. Open the test case in *TCM › Test Cases*, tab **Scripts**. It says "No web script yet". Press **Automate with AI**.
2. Web Studio opens next to the agent with a **Plan**. The plan is built from the manual steps: a start URL, the steps, and one check per expected result. Explain that each line is plain English and can be edited before running.
3. Press **Run N steps**. The cloud browser opens the page, types, and checks. Watch the Execution log fill in: every instruction becomes small steps (Open URL, Type, Assert) with a locator the agent found.
4. **The bug appears.** After typing **C++** the program list goes blank and the step shows *"The agent could not complete this step"* with **Needs you**. Explain: the agent is not broken; the website is. The backend returns HTTP 500 for C++ (it treats it as a regular expression).
   - Choices: **Retry**, **Reword & retry**, **Skip** (drops this step), **Stop**.
   - For the demo choose **Stop**, then **End Session › Save**. Explain *Save* (the version used in runs) versus *Save as draft* (kept in history, not used).
5. Back in TCM, **Scripts** now shows *Web script v1* with its last result, **Replay v1** and **Report**. Open **Report**: each instruction with its steps and screenshots.
6. **Replay** (`interact_replay` or the button) re-runs the saved script in a fresh browser.

## What to say about the limits (honest and useful)
- The saved script contains only the steps that were recorded. The check after typing C++ never completed, so it is not in the script. To test that a bug is fixed, either re-record after the fix, or add the check in code (next scenario).
- Interact records screens and locators, not network calls. For network evidence use the code route on the CDP hub.
- Variables (`${name}`), Secrets and Datasets live in Web Studio. Use Secrets for passwords, never type them into an instruction.

## Finish
Next: **scenario-code-on-cdp-hub**, which turns this same script into Playwright code, adds the missing check and runs it on Mozark's browsers.
