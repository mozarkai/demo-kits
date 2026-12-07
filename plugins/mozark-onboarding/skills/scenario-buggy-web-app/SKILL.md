---
name: scenario-buggy-web-app
description: Onboarding scenario "Bugs reach users even though we test" — the full STLC story on the Edu Learning buggy web app. A PRD becomes requirements, then test cases (AI Author), an automated Playwright run uploaded to TCM, and Failure Intelligence explains five planted bugs (backend exception, broken link, wrong data, unplayable video, broken business rule). Can also record the videos, deck and downloads page. Claude Code only; 2–3 hours, mostly waiting.
---

# Scenario: the buggy web app (full test life cycle)

This is the original Mozark STLC demo kit, packaged in `${CLAUDE_PLUGIN_ROOT}/scenarios/edu-learning/stlc-kit/`. Its runbook is `START.md` in that folder: read it fully and follow it. Run every command from that folder.

**Problem:** the team tests, yet users still hit crashes, wrong results and broken links. The story shows how Mozark connects the spec, the tests, the run and the diagnosis, so the gap is visible and each failure is explained.

**Modules:** TCM (knowledge base, AI Author, requirements, test cases, test runs, report upload), Failure Intelligence; Playwright run on the person's machine (or on the CDP hub, see below).

## Before you start (changes from the original kit)
- **Environment.** `kit.json` points at Mozark pre-production (TCM, admin API and its sign-in pool). It does not run against production as shipped. For production users, run the short journeys instead (they use the MCP and work anywhere) and tell them the full story is available as a Mozark-hosted demo.
- **Credits.** A full run needs far more than a Free organisation's 5 monthly credits (the AI Author alone used about 6 for 63 test cases). Read the balance with `acp_get_usage_report`. On a Free organisation run the **short version**: one AI Author job of 4–6 requirements (in `tools/pick_requirements.py` use `--size 6`) and the five hero test cases.
- **Default organisation.** Failure Intelligence and knowledge-base uploads use the person's default organisation. The kit's pre-flight asks to switch it (`DEFAULT_ORG_DIFFERENT`); say yes and offer to switch back at the end (`tools/restore_defaults.py`).
- **Requirement picker.** If the Design scene prints `MISSING_FROM_PICKER` for most requirements, the picker search did not refresh between picks; run one job per requirement (`designJobs` with single ids) — known-issues K7.
- **Prefer the hub.** To run on Mozark browsers instead of a local Chrome, use the CDP hub as in **scenario-code-on-cdp-hub** (connect over CDP with `playwright_get_hub_config`), then upload the report as the kit describes.
- Credentials: the kit reads a two-line file (email, password). Production accounts that sign in with Microsoft or Google cannot use it; run the MCP-based scenarios instead.

## What the person sees at the end
Three private pages (videos, outline deck, downloads) and a TCM run in which every failure has a verdict. Walk through the five planted bugs listed in `${CLAUDE_PLUGIN_ROOT}/scenarios/edu-learning/app.json`.
