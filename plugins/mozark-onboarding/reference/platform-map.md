# Mozark platform map (for Claude)

Use this to pick the right Mozark tool for each step. Prefer the Mozark MCP server (`mozark`, tools `mcp__plugin_mozark-onboarding_mozark__*`) for anything it can do. Send the person to a screen only when the MCP cannot do the step, and give them the exact screen path.

| Module | What it is for | Web app (production) | MCP tools |
|---|---|---|---|
| Admin (ACP) | Organisations, apps, projects, users, roles, API keys, MCP setup, usage and credits | admin.mozark.ai | `acp_*` (read only), `acp_get_usage_report` (credits) |
| Test Context Manager (TCM) | Requirements, test cases, test plans, test runs, bugs, reports, Skills for the AI agents | testcontext.mozark.ai | `tcm_*`, `upload_document`, `get_image_upload_url` + `process_uploaded_image`, `suggest_test_plan`, `find_duplicate_test_cases`, `tcm_analyze_failed_run` |
| TCM AI agents | AI Author (requirements and test cases), AI Cleaner (duplicates), AI Planner (test plans), Failure Intelligence (why a run failed) | inside TCM | Author: use the TCM screen (see known-issues); Cleaner: `find_duplicate_test_cases`; Planner: `suggest_test_plan`; FI: `tcm_analyze_failed_run`, `tcm_get_run_failure_analysis` |
| Web Studio | Record web tests from plain English (Interact), explore a site, variables, secrets, datasets, generated Playwright code | TCM test case > Scripts > Automate with AI | `interact_*` |
| Test Infrastructure | Real browsers and devices: interactive sessions, Cloud Automation (upload tests), Hub Automation (Appium hub, Playwright CDP hub) | testinfra.mozark.ai | `playwright_*`, `appium_*`, `optics_*` |
| Test Data Hub (TDH) | Turn a SQL or JSON schema into realistic, related test data; mask personal fields; export CSV | tdh.mozark.ai | `tdh_*` |

## Context first
Every call needs the organisation, app and project. Call `mozark_get_active_context` first. If its source is `none`, list with `acp_list_organizations` / `acp_list_apps` / `acp_list_projects`, ask the person which to use, then `mozark_set_active_context` with `organizationId`, `projectId`, `appId`.

## Recipes
`get_workflow_rules(section)` returns Mozark's own recipe for: context, generation, interact, playwright, tdh, testplan, duplicates, attachments, comments, optics, appium. Read the recipe before the first call of a section.
