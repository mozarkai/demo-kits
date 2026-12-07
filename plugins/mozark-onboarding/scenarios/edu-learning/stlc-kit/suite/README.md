# Edu Learning — BDD end-to-end suite

Playwright + playwright-bdd scenarios written from the test cases the TCM AI Author generated
(Edu Learning Sandbox project). Each scenario is named `TC-<n>: <title>` and tagged `@TC-<n> @REQ-<n>`
so results map back to TCM test cases and requirements.

## Run
```bash
npm ci
npx bddgen && npx playwright test          # BASE_URL defaults to https://testing.dev.mozark.ai
```
Node 20+ is required (Playwright 1.64). Locally: `export PATH=~/.nvm/versions/node/v22.15.1/bin:$PATH`.

## Evidence captured per scenario (what TCM Failure Intelligence reads)
| File | What it holds |
|---|---|
| `step-NN.png` | Screenshot after every Gherkin step |
| `console-log.json` | Browser console messages and page errors (`con-1`, `con-2`, …) |
| `network-log.json` | Every `/api/` call with method, status, timing, request and response body (`net-1`, …) |
| `network.har` | Full HAR of the scenario |
| `video/`, `trace.zip` | Kept on failure |

Reports: `reports/results.json` (Playwright JSON), `reports/junit.xml`, `reports/html/`.

## Test data
`support/api.ts` registers fresh learners per scenario and, where a scenario needs an enrolment,
enrols through the server's Razorpay **test mode** (it refuses to pay if test mode is off).

## Known product bugs this suite catches
`@known-bug` marks scenarios that fail on purpose against the current build: special characters in search
(500), trailing-space search, the footer "Help & support" link (/suport), private lesson videos, and lessons
counted complete when merely opened.
