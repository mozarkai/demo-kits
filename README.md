# Mozark demo kits

Problem-led onboarding kits for the Mozark quality platform, packaged as Claude plugins.

## Install (Claude Code)

```
/plugin marketplace add mozarkai/demo-kits
/plugin install mozark-onboarding@mozark-demo-kits
/mcp   # choose "mozark" and sign in with your Mozark account
```

Then ask: "I'm new to Mozark, where do I start?"

On claude.ai or Claude Desktop: Customize › Plugins › Add marketplace (or Upload plugin) with this repository.

## What is inside

| Path | What it is |
|---|---|
| `.claude-plugin/marketplace.json` | The marketplace listing |
| `plugins/mozark-onboarding/.claude-plugin/plugin.json` | Plugin manifest; asks for your Mozark MCP endpoint (default: production) |
| `plugins/mozark-onboarding/.mcp.json` | Connects the Mozark MCP server (you sign in through Mozark; no keys are stored) |
| `plugins/mozark-onboarding/skills/start` | Asks your problem, checks your account and credits, routes you |
| `plugins/mozark-onboarding/skills/scenario-*` | One hands-on scenario per problem |
| `plugins/mozark-onboarding/reference/` | Platform map, credits and limits, working notes |
| `plugins/mozark-onboarding/scenarios/edu-learning/` | The practice app's PRD, screens, test-data schema, added checks, and the full STLC kit |

## Scenarios

1. `scenario-org-setup`: set up your team (Admin, MCP)
2. `scenario-prd-to-tests`: from a spec to reviewed tests (TCM, AI Author, Cleaner, Planner, Skills)
3. `scenario-no-code-automation`: automate a manual test in plain English (Web Studio)
4. `scenario-code-on-cdp-hub`: generated Playwright code on Mozark browsers, results in TCM, Failure Intelligence
5. `scenario-test-data`: realistic related data from a schema (Test Data Hub)
6. `scenario-api-ui-journey`: one test across the API and the website (Web Studio /api, variables)
7. `scenario-buggy-web-app`: the full test life cycle with five planted bugs (Claude Code; 2–3 hours)
8. `scenario-sap-o2c`: SAP S/4HANA Order-to-Cash assurance on the Lumora sandbox or your own (`scenarios/sap-o2c-lumora/byo-sandbox.md`)
9. `extend-kit`: add your own example app or problem (templates in `templates/`)

Examples: `scenarios/edu-learning` (product doc: https://claude.ai/artifact/NiSaReqZ5bXBDnxTs7ufe7) and `scenarios/sap-o2c-lumora` (scope: https://claude.ai/artifact/4yukkgs6ZzzHdPcpVt2tqL).

Guide for readers: https://claude.ai/artifact/W3GrAa1XurrF2D7pQx93G9

## Maintainers

- Test locally: `claude --plugin-dir ./plugins/mozark-onboarding`
- Validate: `claude plugin validate ./plugins/mozark-onboarding`
- Bump `version` in `plugin.json` for users to receive an update.
- Never commit credentials. The dry-run tooling (explore/) is excluded by .gitignore.
- Publishing and sharing: see PUBLISHING.md.
