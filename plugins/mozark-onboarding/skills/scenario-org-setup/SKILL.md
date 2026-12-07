---
name: scenario-org-setup
description: Onboarding scenario "We're setting up Mozark for our team". Walks a new admin through creating the organisation, app and project, inviting a colleague, generating an API key and connecting the Mozark MCP server to Claude, Cursor or VS Code. Use for first-time setup or when someone has no organisation yet.
---

# Scenario: set up your team on Mozark

**Problem:** a team lead has a Mozark login but nothing set up. By the end they have a workspace ready for testing, and Claude can drive Mozark for them.

**Time:** 10 minutes. **Credits:** none.

## Words to explain first
- **Organisation**: your company's space in Mozark. Billing, users and credits live here.
- **App**: the product you test (here, the Edu Learning website).
- **Project**: one testing effort inside an app (for example "Onboarding"). Requirements, tests and runs live in a project.

## Steps
0. **Account.** If they have no Mozark login: the sign-in page has *Sign up* (email and password, or Continue with Google / Microsoft). Every signup starts on the Free plan (5 AI credits a month, 1 user, 1 concurrent slot, 1000 testing minutes, 0.5 GB). Their own *Admin › License Management* shows the plan; *Admin › Dashboard* shows usage.
1. **Organisation.** The MCP can only read organisations, so the person creates one in the browser: *Admin › Organizations › Create organization*, enter a name (for example "<Company> – Mozark trial") and press **Create organization**. A new organisation starts on the Free plan and gets a *Starter App › Starter Project* automatically.
   - Check with `acp_list_organizations`, then `mozark_set_active_context`.
2. **App and project.** In *Admin › Apps › Create app*, name it "Edu Learning". Then *Admin › Projects › Create project* inside it, named "Edu Learning Onboarding". Check with `acp_list_apps` and `acp_list_projects`, then set the active context to the new project.
3. **Make it the default.** In *Admin › Organizations*, set the new organisation, app and project as the default. Explain why: some AI features (knowledge base uploads through Claude, Failure Intelligence) use the default organisation (see known-issues).
4. **Invite a colleague (optional).** *Admin › Users › Invite user*. On the Free plan the button is disabled (1 user); a paid plan enables it. *Admin › Roles* explains Org.Admin / Org.User and the project roles.
5. **API key (only for CI or scripts).** *Admin › Integrations › API keys › Generate API key*. Tell them to keep it in their CI secret store, never in code or chat.
6. **Connect Claude to Mozark.** *Admin › Integrations › MCP* shows the one-line command for each client. For Claude Code: `claude mcp add --transport http mozark <endpoint>`. This plugin already includes the connection; they only need `/mcp` → **mozark** → sign in.
7. **Plan and credits.** Call `acp_get_entitlements` and `acp_get_usage_report` and explain the numbers in plain words (credits for AI steps, minutes for browsers and devices, storage).

8. **Look around.** The left rail switches between the products: Test Context Manager, Test Infrastructure, Test Data Hub, Test Studio (Web Studio). In an empty TCM project, *Load Demo Data* and *Take the guided tour* give a quick feel before the scenarios.

## Finish
Show where to see it: *Admin › Dashboard* (usage), *Organizations*, *Projects*. Next scenario: **scenario-prd-to-tests**.
