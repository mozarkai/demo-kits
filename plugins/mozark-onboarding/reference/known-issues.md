# Known issues and workarounds (preprod dry run, 7 Dec 2026)

Read before starting a scenario. When one of these happens, say it plainly, apply the workaround and carry on.

| # | Where | What happens | Workaround |
|---|---|---|---|
| K1 | MCP knowledge base (`upload_document`, `list_available_screens`, image indexing) | HTTP 403 unless the project is in the person's **default** organisation | Make the demo organisation the default (*Admin › Organizations*, or the person agrees and Claude does it). Offer to switch back at the end |
| K2 | MCP `generate_test_cases` | Spends about 0.4 credits but returns only "I've generated N test cases"; nothing is shown or saved | Use the AI Author in the TCM screen (*Test Cases › AI Author › Create test cases*) |
| K3 | MCP `tcm_create_requirement` | `status: "Ready"` is offered by the tool but rejected by the server (400) | Use `Draft` |
| K4 | Web Studio Automate with AI | When the app fails mid-step, the step shows *Needs you*. A failed check is not saved into the script, and the script report can say "passed" for the recorded steps while TCM shows the version as Failed | Stop and save, then add the check in code (scenario-code-on-cdp-hub) or re-record after the fix |
| K5 | Web Studio plan | `<placeholders>` in manual test data are stripped (`" @example.com"`) | Write values or `${variables}` in manual steps, not `<...>` |
| K6 | MCP `tdh_save_model` | Can return an empty error although the model was saved | Confirm with `tdh_list_models` before retrying |
| K7 | TCM AI Author requirement picker (scripted) | After the first pick, searching the next requirement id may not show it | Pick by scrolling the list, or run one requirement per job |
| K8 | MCP TDH argument names | `tdh_generate_relational` returns `job_id`, `tdh_get_job` wants `jobId`; `tdh_get_dataset_rows` wants `entityName` and `datasetId` | Use the names in each tool's schema |
| K9 | TDH masking | Masked email/phone become `masked_<hex>`, not valid formats | Mask imported real data only; for generated data use none |
| K10 | Web Studio `/api` | The URL box says "or paste a cURL" but a pasted cURL is sent as the URL | Fill method, URL, headers and body in the form |
| K11 | Free plan | 5 agent credits a month; out of credits shows as "Something went wrong" or a command that silently disappears (HTTP 402) | Read `acp_get_usage_report` before each AI step; see credits-and-limits.md |
| K12 | MCP `interact_start_session` | Cannot attach the recording to a TCM test case | Start recordings from *TCM › test case › Scripts › Automate with AI* |
| K13 | Failure Intelligence | Bills and runs against the default organisation; with only screenshots evidence coverage is about 45% and confidence 50–60% | Default organisation as in K1; attach network logs or error text to the failing step for better verdicts |
