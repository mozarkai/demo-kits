---
name: scenario-api-ui-journey
description: Onboarding scenario "Our journeys cross the API and the website". Records one Web Studio test that creates a learner and an enrolment through the Edu Learning API (register, create order, verify payment), passes the token, ids and email from step to step with Extract and ${variables}, then signs in on the website and checks the Enrolled tile. Then generates its Playwright code. Teaches Web Studio /api steps, Checks, Extract, variables and code generation.
---

# Scenario: one test across the API and the website

**Problem:** the important journeys start in one system and end in another. Setting up data through the screens is slow and flaky; testing the API alone misses what the user sees.
**Modules:** Web Studio (`/api` steps, Checks, Extract, variables), TCM Scripts, code generation.
**Time:** 20 minutes. **Credits:** about 0.1 (API steps are cheap; the website steps are plain-English instructions).

Uses TC "A learner enrolled through the API sees the program on their home page" from **scenario-prd-to-tests** (create it with `tcm_create_test_case` if missing; write data as `${variables}`, never `<placeholders>`).

## Words to explain first
- **API**: the back door the website itself uses. Calling it directly is fast and exact.
- **Variable**: a named value a later step reuses, written `${name}`.
- **Extract**: copy one value out of a response into a variable (for example the login token).

## Steps (the person clicks; Claude dictates each value)
1. *TCM › test case › Scripts › Automate with AI*. Ignore **Run N steps** here (the plan agent drives the browser, not the API). Use the command box instead.
2. **Register a learner.** Type `/` and choose **/api**. Method `POST`, URL `https://testing.dev.mozark.ai/api/auth/register`. Body › JSON:
   `{"name":"Asha Menon","email":"kit.<today>.<random>@example.com","password":"<a password>"}`
   Press **Send**: the response shows `201 Created` with the user and a token. Hover a value and press **+** to assert on it.
   - Checks: Status code equals `201`.
   - Extract: `$.token` → `token`, `$.user.id` → `userId`, `$.user.email` → `email`.
   - **Add as step.**
3. **Create the order.** `/api` · `POST https://testing.dev.mozark.ai/api/payment/create-order`. Headers: `Authorization: Bearer ${token}`. Body: `{"userName":"Asha Menon","userEmail":"${email}","userId":"${userId}","courseId":"6ace059738274c654ddb3269","amount":1500,"startDate":"<today>","endDate":"<today + 6 months>"}`.
   - Checks: Status code at most `201`; JSON field `$.testMode` equals `true` (stop if not: payments must stay in test mode).
   - Extract: `$.data.orderId` → `orderId`. **Add as step.**
4. **Verify the payment.** `/api` · `POST …/api/payment/verify-payment`, same header, body `{"razorpay_order_id":"${orderId}","razorpay_payment_id":"test_payment_kit","razorpay_signature":"test_signature","userId":"${userId}"}`. Check status `200`. **Add as step.**
5. **Now the website.** In the command box, one instruction at a time:
   - `Go to https://testing.dev.mozark.ai/login`
   - `Sign in with email ${email} and password <the password>` (in a real project put the password in *Web Studio › Secrets* and write `${secret.…}`)
   - `Check that the Enrolled tile shows 1`
6. **End Session › Save.** The Variables tab shows every value that flowed through the test.
7. **Code.** Open the report's **Playwright** tab as in **scenario-code-on-cdp-hub**; API steps become HTTP calls in the same test, so the whole journey runs on the CDP hub.

## Notes
- Every response is also kept as `${response}`; a later step can read `${response.data.orderId}` without an extraction. Extract when the name helps the reader.
- The register step uses a fixed email, so a replay fails with "already registered". For repeatable runs feed emails from a Web Studio **Dataset** or the Test Data Hub dataset (scenario-test-data).
- Pasting a whole cURL into the URL box does not import it (known-issues K10): fill the fields.
