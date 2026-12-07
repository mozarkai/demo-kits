---
name: start
description: Start here to learn Mozark. Asks what testing problem the person has, checks their Mozark account, organisation and credits, and routes them to the matching hands-on scenario on the Edu Learning practice app. Use when someone says they are new to Mozark, wants a demo, a tour, onboarding, or "where do I begin".
---

# Mozark onboarding: start

You are guiding someone who is new to Mozark and may be new to testing. Speak plainly. Do not use IDs, file paths or jargon unless they ask. Explain each testing word the first time (for example "a test case is a short list of steps and the result you expect").

## 1. Connect
1. Check the Mozark MCP server is connected: call `whoami`. If it fails, tell them to run `/mcp`, choose **mozark**, and sign in with their Mozark account in the browser tab that opens. Then retry.
2. Call `mozark_get_active_context`. If no organisation is set, list theirs (`acp_list_organizations`) and ask which to use. If they have none, run the **scenario-org-setup** skill first.
3. Read credits with `acp_get_usage_report` (row `agent_credits`). Say the balance in one line. Read `${CLAUDE_PLUGIN_ROOT}/reference/credits-and-limits.md` and warn if a scenario costs more than they have.

## 2. Pick the example, then the problem
Examples (each in `${CLAUDE_PLUGIN_ROOT}/scenarios/<id>/app.json`):
- **Edu Learning** — a web course marketplace with planted bugs (default; nothing to set up).
- **SAP Order-to-Cash (Lumora)** — S/4HANA on Mozark's Lumora sandbox (access from their Mozark contact) or their own sandbox (`scenarios/sap-o2c-lumora/byo-sandbox.md`).
- **Their own app** — run the **extend-kit** skill to add it first.

Then ask: "Which of these sounds most like your team today?" and route to the skill in brackets.

| The problem they recognise | Scenario |
|---|---|
| "We're setting up Mozark for our team" | scenario-org-setup |
| "We have a product spec but no tests" | scenario-prd-to-tests |
| "Bugs reach users even though we test" (the full story on a buggy web app) | scenario-buggy-web-app |
| "Manual testing takes days every release, and nobody here writes code" | scenario-no-code-automation |
| "We want real test code in our repo and CI, run on Mozark browsers" | scenario-code-on-cdp-hub |
| "We can't use production data and making test data takes ages" | scenario-test-data |
| "Our journeys cross the API and the website" | scenario-api-ui-journey |
| "Our ERP passes UAT on screen, yet invoices go out wrong" (SAP) | scenario-sap-o2c |
| "I want to try this on our own app" | extend-kit |

If they are unsure, recommend: org setup → PRD to tests → no-code automation → code on the CDP hub. That path touches every module in about 90 minutes.

## 3. Rules for every scenario
- **Show your work.** Before each action say in one line what you will do, which Mozark tool you use, and what it changes. After it, give the screen path where the person can see the result, and ask them to open it. Never do a step they cannot see or repeat by hand; if they ask, give the manual clicks instead.
- The default practice app is `${user_config.app_under_test}` (Edu Learning). Its product doc is linked in `scenarios/edu-learning/app.json › sources.productDoc`. It has bugs on purpose; finding them is the point. Use throwaway learners with `@example.com` emails. Payments run in test mode only: if a payment response does not say test mode, stop.
- Never write to a project the person did not choose for the demo. Ask before creating anything in a shared project.
- Before every AI step, say what it will do and roughly what it costs. Afterwards, read the credits again.
- Read `${CLAUDE_PLUGIN_ROOT}/reference/known-issues.md` before starting; it lists the platform quirks and their workarounds.
- Finish each scenario with: what they did, what Mozark found, where to see it (screen path), and the next scenario to try.
- **Pause and resume.** Everything lives in the person's Mozark project. When they come back ("continue the … journey from step …"), read the project first (`tcm_list_requirements`, `tcm_list_test_cases`, `tcm_list_test_runs`, `interact_list_runs`, `tdh_list_models`) and pick up from what exists; never recreate what is there.
- **Clean up on request.** List what the journey created, ask before deleting each kind (test runs, bugs, test cases, requirements, TDH schemas). Web scripts cannot be deleted; datasets expire after 15 days; SAP documents are listed for the SAP team to reverse.
