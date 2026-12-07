---
name: extend-kit
description: Add a new example app or a new problem scenario to the Mozark onboarding kit. Use when someone wants to adapt the kit to their own application, website, ERP or API, write a new scenario skill, package its PRD, screens, data and code, dry-run it on a fresh organisation and publish a new plugin version.
---

# Extend the kit: a new example or a new problem

The kit has two kinds of building blocks:
- an **example** (an app to test) in `scenarios/<example-id>/`, described by `app.json`;
- a **problem scenario** skill in `skills/scenario-<problem>/SKILL.md`, which walks a person through Mozark modules to solve one problem on one or more examples.

Templates are in `${CLAUDE_PLUGIN_ROOT}/templates/`.

## Add an example app
1. Make `scenarios/<id>/` and copy `templates/app.json`. Fill name, kind (web, mobile, api, erp), URL or system, and how access is given.
2. **Product doc first.** Add the product document the tests come from: an existing PRD, or write one by exploring the app (overview, personas, site map, numbered requirements with acceptance criteria, business rules, known issues). Keep requirement IDs stable (`FR-<AREA>-nn`). Save the full doc and a requirements-only cut, and record the original's link in `app.json › sources.productDoc`.
3. Add 3–10 screenshots (`screens/`, webp or png) of the screens the scenarios use.
4. Optional: a test-data schema (`tdh/*.sql` or JSON) and hand-written checks (`code/`).
5. List the known bugs or policy gaps the scenarios should reveal in `app.json › knownBugs`; a demo with nothing to find teaches little.
6. Never put passwords, tokens or personal data in the folder. Access details go in `access` as instructions ("ask your Mozark contact", "set SAP_UI_PASSWORD in your shell").

## Add a problem scenario
1. Copy `templates/scenario-SKILL.md` to `skills/scenario-<problem>/SKILL.md`. The `description` must name the problem in the user's words and the modules, so Claude picks it.
2. Write it as: Problem (one sentence a customer would say) · Modules · Time · Credits · Steps (person clicks, Claude explains; MCP tool names where Claude acts) · What to say about limits · Finish (what they saw, where, next scenario).
3. Use only Mozark tools; where the MCP cannot do a step, give the exact screen path.
4. Add a row to the routing table in `skills/start/SKILL.md`.
5. Add any new how-to guidance to `reference/working-notes.md` and measured costs to `reference/credits-and-limits.md`.

## Dry-run before publishing (checklist)
- [ ] Fresh organisation on the Free plan, made default; credits read before and after each AI step (`acp_get_usage_report`).
- [ ] Every step run as written, by someone who did not write it; screenshots of each result.
- [ ] Known bugs actually reproduce; expected values checked by hand.
- [ ] Nothing created outside the demo project; throwaway data marked (`@example.com`, a prefix).
- [ ] `claude plugin validate --strict ./plugins/mozark-onboarding` passes; SKILL.md frontmatter has only `name` and `description` (portable to claude.ai).

## Publish
Bump `version` in `.claude-plugin/plugin.json` (users get updates only when it changes), update the README scenario list, commit and open a pull request on the kit repository. After merge users run `/plugin marketplace update mozark-demo-kits`.
