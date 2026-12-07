# STLC demo kit: runbook for Claude

You are building, for the person running you, a demo of Mozark TCM: a PRD becomes requirements,
then test cases, then an automated run, and Failure Intelligence explains every failure. The
person may not be technical. They have given you a credentials file and this kit. Do every step
yourself. Ask them only where this runbook says **ASK**. Speak to them in plain language, with
no jargon, IDs or file paths unless they ask.

The finished demo has three private pages in their claude.ai account:
1. **Video page**: ten short videos (Gather, Design, Execute, Analyse overview, five failure deep-dives, human review).
2. **Outline deck**: 18 slides, ending with an appendix of the Playwright code and the files.
3. **Downloads page**: the PRD, screenshots, TCM exports, Playwright code, results, failure evidence, verdicts.

It takes 2 to 3 hours, mostly waiting on the AI Author and the test run. Tell them that at the start
and give a one-line progress note at the end of each phase.

## 0. Ground rules

- Kit folder = the folder holding this file. Run every command from it. All run data goes to `run/`.
- Never print, log, echo or copy the password. Tools read it from the credentials file.
- Never write to a project the person did not choose for the demo. To protect a project, list it in `kit.json` under `forbiddenProjects` ({"org","project","id"}).
- Never show or record the Test Infrastructure "Schedules" page: it shows another customer's data.
- Do not submit reviews, bookings, support tickets or newsletter sign-ups on the app under test.
  The suite registers its own throwaway learners and pays only in Razorpay test mode; it refuses to pay otherwise.
- Everything you publish stays private. The person shares it themselves.
- If a step fails twice the same way, stop and tell the person in one or two sentences what is wrong and what they can do.
- **AI credits.** The AI Author and Failure Intelligence spend the org's AI credits. A full demo (sandbox rehearsal plus
  recorded run) needs a well-stocked org; there is no API to read the balance, so ask the person at the start whether
  their org has credits to spare. If any scene or tool prints `AI_JOB_ERROR … INSUFFICIENT_CREDITS` or stops with
  `INSUFFICIENT_CREDITS`, stop at once and tell them: "Your organisation has run out of AI credits. Ask an org admin to
  top up, then tell me to carry on." Everything done so far is kept; resume from the step that failed.
- When the AI Author screen shows "Something went wrong", the real reason is printed by the scene as `AI_JOB_ERROR`.
  Scenes press Retry at most twice, then stop with `AI_JOB_FAILED`. A screenshot of any long wait is in `run/rec/<name>/wait.png`.

## 1. Tools (install what is missing)

Check: `node -v` (need 20+, 22 recommended), `python3 --version`, `ffmpeg -version`, Google Chrome in /Applications.
- macOS with Homebrew: `brew install node@22 ffmpeg`. Without Homebrew, **ASK** before installing it
  (it needs their Mac password; they type it, not you). Chrome: if missing, ask them to install it from google.com/chrome.
- Then: `cd suite && npm ci && cd ..` (installs Playwright 1.64.0 and playwright-bdd 9.2.1).

## 2. Pre-flight: account, org, projects

1. Credentials: the file named in the prompt, else `~/mozark-demo/creds.txt`. Line 1 email, line 2 password.
   If missing, tell them exactly how to create it (TextEdit → Format → Make Plain Text → two lines → save there).
2. `python3 tools/preflight.py --creds <path>` and read the result:
   - `ORG_CHOICE_NEEDED` → **ASK** which org to use (list the names). Re-run with `--org "<name>"`.
   - `PERMISSIONS_MISSING` → stop; tell them which access to request from their org admin.
   - `WOULD_CREATE` → **ASK** "I'll create an app 'Edu Learning' and two projects, 'Edu Learning Sandbox' (for trying things)
     and 'Edu Learning Assurance' (the clean demo). OK?" Then re-run with `--create`.
     If the demo project already has content, use a fresh name: `--demo "Edu Learning Assurance <date>"`.
   - `DEFAULT_ORG_DIFFERENT` → **ASK**: "Failure Intelligence charges its AI step to your default organisation.
     May I switch your default to <org> for this demo? I'll switch it back at the end if you want." Re-run with `--switch-default`.
   - `READY` → continue.
3. `node browser/login.js` (saves a browser session; repeat whenever a scene ends on the sign-in page).

## 3. PRD

Default: use the shipped PRD, `inputs/prd/edu-learning-requirements.md` (the requirements-only cut of
https://claude.ai/artifact/NiSaReqZ5bXBDnxTs7ufe7). It is written so the generated tests catch the app's
planted bugs. Set nothing.

Only if the prompt says "create the PRD from the app": explore `https://testing.dev.mozark.ai` with Playwright
(read-only browsing; register one throwaway learner with an `@example.com` email if you need signed-in pages;
pay only in test mode). Write `run/prd/edu-learning-prd.md` with the same section layout as the shipped PRD
(overview, personas, then functional requirements per module with IDs and acceptance criteria, then non-functional).
It **must** state every item in `kit.json` → `mustCoverInPrd`, or the Analyse videos will have nothing to show.
Save 10 screenshots to `inputs/screens/` (replace the shipped ones, keep 10). Then
`python3 tools/set.py prdPath=run/prd/edu-learning-prd.md`.
Publish the PRD as a private page and record its link: `python3 tools/build_pages.py --set prdUrl=<link>` (later is fine).

## 4. Rehearse in the sandbox (no videos kept)

Run each phase against the sandbox first, so the demo project stays clean. `--project sandbox --no-video` everywhere.

1. Gather: `node browser/rec.js browser/scenes/gather.js sb-gather --project sandbox --no-video`
2. `python3 tools/tcm_export.py sandbox requirements` → expect roughly 70 to 100. Then `python3 tools/pick_requirements.py sandbox --size 15`.
3. Design: `python3 tools/design_jobs.py sandbox` runs every job in turn (no video). A job that fails is split into
   single-requirement jobs automatically; it prints `SKIPPED` for any that still fail and `DONE` at the end.
   To save credits you may stop the sandbox after the first two jobs succeed (`Ctrl-C`): the aim is to prove the flow, not cover everything.
   If a scene prints `MISSING_FROM_PICKER`, run one more job with only those (edit `designJobs` in run/state.json, then `--from N`).
4. `python3 tools/tcm_export.py sandbox testcases` → roughly 2 per requirement covered (fewer if you stopped early).
5. `python3 tools/map_suite.py sandbox` (proposal only). Skim it to learn how the generated titles look. Do not apply.
Fix anything that broke here before touching the demo project. If a selector changed in the TCM UI, edit the scene,
re-run, and note the change for the final report.

## 5. Demo project, recorded

All scenes below without `--project` (defaults to demo) and **with** video. Close nothing else on screen; the
recorder uses its own browser window.

1. **Gather (video 1):** `node browser/rec.js browser/scenes/gather.js gather`
   Then `python3 tools/tcm_export.py demo requirements` and `python3 tools/pick_requirements.py demo`.
   Save the count: `python3 tools/set.py reqCount=<n>`.
2. **Design (video 2):** `python3 tools/pick_requirements.py demo --size 15` (hero requirements go in job 1), then
   `python3 tools/design_jobs.py demo --video-first design-1`: job 1 is recorded as `design-1`, the rest run without video.
   Later jobs see a slightly different AI Author ("Create more test cases", and "Save N changes" instead of
   "Create N test cases"); the scene handles both. If it stops with `INSUFFICIENT_CREDITS`, follow the ground rule, then
   resume with `--from <job>`. Reported `SKIPPED` requirements simply have no test cases; mention them at the end.
   `python3 tools/tcm_export.py demo testcases`; `python3 tools/set.py tcCount=<n>`.
3. **Map the suite:** `python3 tools/map_suite.py demo`, then open `run/mapping.json` and check **every** pair:
   the scenario's intent must match the test case's intent. Fix or move pairs (to `unmatched`); you may also map an
   unmatched scenario by hand to a test case with the same intent (fill new, newTitle, testCaseId, req).
   The five heroes must map to test cases for these behaviours: special-character search (backend), footer help link
   (link), padded search (data), playing a lesson video (video), lesson completion without watching (logic).
   Set `"reviewed": true`, then `python3 tools/map_suite.py demo --apply`.
   **When a hero is missing:** generate it with the AI Author ("Create test cases" → "Describe a feature", describe the
   behaviour from `kit.json`), export test cases again, and map it.
4. **Run the suite (the CI step, not recorded):** `python3 tools/run_suite.py`. Expect most to pass and roughly 15 to 25
   failures, including all five heroes. A hero that passes means the app's bug may be fixed: tell the person, since that
   video cannot be made. If many unrelated scenarios fail on timeouts, the app may be slow; run again once.
5. **Execute (video 3):** `node browser/rec.js browser/scenes/execute.js execute` (CI replay, report, upload to TCM).
   It prints `RUN_ID <id>`. Then `python3 tools/tcm_export.py demo runs`, and save
   `python3 tools/set.py demoRunId=<id> demoRunTr=TR-<n>`.
6. **Failure Intelligence:** `python3 tools/wait_fi.py demo <run id>`. If it reports `RULE_BASED_ONLY`, the default org has
   no agent credits: fix the default org (step 2) or ask the person to get credits, then `--reanalyze`.
7. **Your review of every verdict.** For each failure, read its error, steps and logs in
   `suite/demo/reports/results.json` and the verdict in `run/demo-fi-<run>.json`. Decide whether the verdict is right,
   partly right or wrong, and why, in one short sentence. You will write these into `run/review.csv` in step 9.
   Pick a verdict that correctly blames the test (right) and one that is wrong.
8. `python3 tools/pick_heroes.py <run id> --right TC-<a> --wrong TC-<b> --wrong-category "Test script"` → must print READY.
9. **Analyse videos:**
   `node browser/rec.js browser/scenes/overview.js overview`
   `node browser/rec.js browser/scenes/analyse.js hero-backend --hero backend` and the same for `link`, `data`, `video`, `logic`
   (output names `hero-<key>`)
   `node browser/rec.js browser/scenes/review.js review` (add `--save` to really save the correction; ask first, since it changes TCM data).
10. **Edit:** `python3 tools/make_videos.py --specs-only`, read every `run/specs/*.json` (titles, captions, end cards make sense
    for this run; fix wording in place if a verdict reads oddly), then `python3 tools/make_videos.py`.
    Watch at least one frame of each: `ffmpeg -ss 2 -i run/videos/<name>.mp4 -frames:v 1 /tmp/x.png`, then look at it.

## 6. Pages

1. `python3 tools/build_pages.py` creates `run/review.csv`; fill `our_review` and `our_note` from step 5.7 and build again.
2. Publish with the Artifact tool, in this order, reading each `run/site/*-publish.json` for the exact arguments:
   - **Video page:** publish `run/site/hub/index.html` with `root` and `files` from `hub-publish.json`. Icon "video".
   - **Downloads page:** publish `run/site/files/index.html` with `root`, `files` and `capabilities` from `files-publish.json`. Icon "folder".
     If it has more than 250 files, publish in two calls to the same URL.
   - **Deck:** run a quickstart for slides, create the deck from the Slides type it names (title
     "STLC with Failure Intelligence: Demo Outline"), upload the stills listed in `deck-publish.json` as assets of that deck,
     write `{ "gather": "<url>", "design": ..., "hero-backend": ..., ... }` (keys = still file names without .png) to
     `run/site/deck/assets.json`, run `python3 tools/build_pages.py --assets run/site/deck/assets.json`, then publish the
     deck files from `deck-publish.json` to the deck's URL with that `root`. Follow the Slides type's own instructions where they differ.
3. Record the links and rebuild so the pages link to each other:
   `python3 tools/build_pages.py --set hubUrl=<video page> --set deckUrl=<deck> --set filesUrl=<downloads> --assets run/site/deck/assets.json`,
   then republish all three to the same URLs.

## 7. Finish

Tell the person, briefly:
- The three links, and that they are private until shared.
- The numbers: requirements, test cases, scenarios, passed, failed; verdict mix and average confidence; your review tally.
- Anything that differed from a clean run (a hero that could not be shown, selectors you had to fix).
- What changed outside the two projects: default org (offer to switch back with `python3 tools/restore_defaults.py`),
  throwaway learners and test-mode enrolments on the app under test, one auto-filed "TIMEOUT" bug per failure in TCM.
- Where the files are: `run/videos/` and `run/site/`.
