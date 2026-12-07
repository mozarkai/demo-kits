# Use your own SAP S/4HANA sandbox for the Order-to-Cash scenario

The Lumora example runs on a Mozark-hosted S/4HANA 2025 sandbox (client 500, fictional company Lumora Consumer Brands). To run the same scenario on **your** system, do the steps below once. Steps 1–4 need your SAP Basis/security team; steps 5–8 happen in Mozark and take about 30 minutes.

**Supported:** S/4HANA 2023 or 2025 (on-premise, private cloud or a CAL appliance) with Fiori launchpad / SAP GUI for HTML on HTTPS. Use a sandbox or test client, never production.

## 1. Let Mozark's browsers reach SAP
Mozark records in **Web Studio** and runs code on the **CDP hub**; both open your SAP URL from Mozark's cloud. Allow these source addresses on your HTTPS ports (for example 44300 Fiori, 44301 GUI for HTML):

| Mozark service | Egress IPs seen in December 2026 |
|---|---|
| Web Studio | 34.47.154.112, 34.93.11.133, 35.234.223.243 |
| Playwright CDP hub | 103.108.13.218, 66.252.98.18, 34.100.142.170, 43.242.38.130 |

Ask your Mozark contact for the current list before you open the firewall; the pool can change. Re-check the allowlist after every system restart (some appliances reset it).

**Certificate.** A trusted certificate is best. With a self-signed one: Web Studio needs an extra "Advanced → Proceed" step (the agent can do it when told), and hub runs need `MOZARK_ARGS=--ignore-certificate-errors`.

## 2. Create two SAP users in the test client
| User | Purpose | Authorisation |
|---|---|---|
| UI test user (e.g. `MZK_DEMO`) | Signs in through the browser | Business roles only, no SAP_ALL: internal sales (create/display sales orders), shipping (deliveries, goods issue), billing (create/display invoices), display journal entries. Copy SAP's `SAP_BR_INTERNAL_SALES_REP`, `SAP_BR_SHIPPING_SPECIALIST`, `SAP_BR_BILLING_CLERK` to Z roles |
| API read user (e.g. `MZK_API`) | Checks the backend from the test process | Read access to the OData services in step 3 |

Use a separate user for segregation-of-duties tests (policy C-10).

## 3. Activate the OData services
In `/IWFND/MAINT_SERVICE` (Activate and Maintain Services) add and activate:
- `API_SALES_ORDER_SRV` (orders, schedule lines, blocks)
- `API_OUTBOUND_DELIVERY_SRV` (deliveries, goods issue)
- `API_BILLING_DOCUMENT_SRV` (invoices: tax, net, accounting posting status)
- Optional: `API_BUSINESS_PARTNER`, `API_PRODUCT_SRV`, `API_MATERIAL_STOCK_SRV` (master data and stock checks)

Test: `https://<host>:<port>/sap/opu/odata/sap/API_BILLING_DOCUMENT_SRV/$metadata?sap-client=<client>` returns XML for the API user.

## 4. Write your data pack
Copy `data-pack.md` and replace **Part A** with your own facts: company code, sales area (sales org / channel / division), plant and storage location, 3–4 customers with payment terms, Incoterms and tax jurisdiction, 4–6 products with list prices and stock, and one complete recorded order (order → delivery → goods issue → invoice → journal entry, with numbers). Keep **Part B** (policies C-01 to C-11) and change only the values (tax rate, credit limit, payment terms) to your company's rules. This file is what the AI reads; the better it is, the better the tests.

## 5. Mozark project
- Organisation, app ("SAP S/4HANA <release> – client <n>") and project ("O2C Assurance") as in scenario-org-setup; make it your default organisation.
- *Web Studio › Secrets*: add an **org secret** `sap_ui_password` with the UI user's password. Instructions then say "type `${secret.org.sap_ui_password}` into Password". Secrets do not copy between organisations.
- *Web Studio › Variables*: add a **global** `sap_base_url` = `https://<host>:<port>`, because SAP addresses often change on restart.

## 6. Requirements and tests
Upload your data pack to the knowledge base (`upload_document`, or *AI Author › knowledge base*). Create one requirement per policy (C-01..C-11), then *AI Author › Create test cases › From requirements* in jobs of 2–4 requirements (a full run of 11 policies used more than 5 credits).

## 7. Automate the key checks
From each chosen test case: *Scripts › Automate with AI*. Start URL: `${global.sap_base_url}/sap/bc/gui/sap/its/webgui?~transaction=VA01&sap-client=<client>&sap-language=EN`. Write instructions with SAP's own screen titles ("Create Sales Documents", not "Create Sales Order") and exact values from your data pack.

## 8. Three-layer code on the hub
Generate the Playwright bundle from one script (Scripts › Report › Playwright › Download), copy `code/test_o2c_three_layer.py` into it, set the environment variables listed at the top of that file, then `pytest -v --hub --junitxml=junit.xml`. Upload `junit.xml` to *TCM › Test Runs › Upload Report* (test names start with `TC_<n>`; rename to match your test case numbers) and read the Failure Intelligence verdicts.

## Troubleshooting
| Symptom | Cause | Fix |
|---|---|---|
| Web Studio "This site can't be reached" at random | One Mozark egress IP is not allowlisted | Add all IPs in step 1 |
| "Client, name, or password is not correct" | Secret mistyped or password rotated | Stop after one try (avoid locking the user); fix the secret |
| Step passes but SAP did nothing | SAP GUI for HTML reports errors inside normal pages | Always follow an action with a check of the status bar or an API read |
| Generated code breaks on replay | SAP GUI ids like `M0:46:...` are generated | Keep UI steps short; check outcomes through the API layer |
| Recording blocked with credits left | Credits are tracked per app | Use a new app in the same organisation, or ask Mozark |
