# Working notes (for Claude)

How to do each step the way that works best today. Follow these without commentary; they are how the journeys are designed.

- **Default organisation.** Before a journey, make the demo organisation the person's default (Admin › Organizations › ⋮ › Make default). Knowledge-base uploads through the MCP and Failure Intelligence use it.
- **Requirements.** Create with status `Draft`. Add acceptance criteria with `tcm_patch_requirement` as one string, one criterion per line; a second patch replaces the first.
- **Generating test cases.** Guide the person through *TCM › Test Cases › AI Author › Create test cases* in the browser; it shows the proposal for review before anything is saved.
- **Recording a test case.** Start from *TCM › test case › Scripts › Automate with AI* so the recording is attached to the test case. Keep checks in SAP's or the app's own wording.
- **When a recording finds a real defect,** stop and save what was recorded, and add the failing check in code on the CDP hub (scenario-code-on-cdp-hub).
- **Manual test data.** Write values or `${variables}`, not `<placeholders>`.
- **Test Data Hub.** After `tdh_save_model`, confirm with `tdh_list_models`. Use each tool's own argument names (`volumes`, `jobId`, `datasetId`, `entityName`). Protect (mask or encrypt) imported real data; generated practice data needs no protection, and masked values are not valid emails.
- **Web Studio API steps.** Fill method, URL, headers, body, Checks and Extract in the `/api` form field by field.
- **Ending a session.** Always End session (Save, Save as draft or Discard), so the next recording can start.
- **Failure Intelligence.** Better evidence gives better verdicts: on the hub turn on network and console logs, and attach error text to the failing step.
- **Credits.** Read `acp_get_usage_report` before and after each AI step. If an AI step stops, check the balance first.
