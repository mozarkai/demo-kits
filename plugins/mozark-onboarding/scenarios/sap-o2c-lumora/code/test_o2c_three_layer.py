"""SAP Order-to-Cash, checked on three layers per scenario:
  UI   - SAP GUI for HTML in a Mozark CDP-hub browser (screenshots, video, HAR)
  API  - S/4HANA OData, read from this test process (credentials never pass through the hub browser)
  Data - the API answer is the system of record for what was posted

Place this file inside a Web Studio code bundle (it imports optics_helpers and uses its conftest for --hub).
Run:  pytest -v --hub --junitxml=junit.xml test_o2c_three_layer.py

Environment (nothing is hard-coded; see scenarios/sap-o2c-lumora/byo-sandbox.md):
  SAP_HOST           https://<your-host>:<https-port>        (Lumora: given by Mozark)
  SAP_CLIENT         500
  SAP_UI_USER        test user with business roles only (Lumora: MZK_DEMO)
  SAP_UI_PASSWORD
  SAP_API_USER       user allowed to read the OData services below (read-only is enough)
  SAP_API_PASSWORD
  SAP_VERIFY_TLS     0 for a self-signed sandbox certificate (default 1)
  O2C_INVOICE        an existing invoice to check for tax (Lumora: 90000000)
  O2C_DELIVERY       a goods-issued delivery that is not billed yet (Lumora: create one, see the scenario skill)
  O2C_TAX_RATE       expected sales-tax rate on taxable items, e.g. 0.0725 (Lumora: California base rate)
Also set MOZARK_ARGS=--ignore-certificate-errors for a self-signed certificate.
"""
import base64, json, os, re, ssl, urllib.request
from playwright.sync_api import Page

try:
    from optics_helpers import shot  # screenshot mirrored to the hub
except Exception:  # running outside a Web Studio bundle
    def shot(page, label):
        page.screenshot(path=f"{re.sub(r'[^a-z0-9]+', '-', label.lower())}.png")

SAP = os.environ["SAP_HOST"].rstrip("/")
CLIENT = os.environ.get("SAP_CLIENT", "500")
CTX = ssl.create_default_context()
if os.environ.get("SAP_VERIFY_TLS", "1") == "0":
    CTX.check_hostname = False
    CTX.verify_mode = ssl.CERT_NONE

# SAP GUI for HTML element ids differ between systems and releases. Record your own once in Web Studio
# (Automate with AI on VF03 / VF01) and copy the ids from the generated code if these do not match.
IDS = {
    "vf03_doc": os.environ.get("ID_VF03_DOC", "[id='M0:46:::2:17']"),
    "vf03_item1_tax": os.environ.get("ID_VF03_TAX", "[id='M0:46:1[1,8]']"),
    "vf01_delivery": os.environ.get("ID_VF01_DELIVERY", "[id='M0:46:1[1,1]_c']"),
    "save": os.environ.get("ID_SAVE", "[id='M0:50::btn[11]']"),
}


def odata(path: str):
    """GET an S/4HANA OData V2 entity as JSON with the API user."""
    url = f"{SAP}/sap/opu/odata/sap/{path}{'&' if '?' in path else '?'}$format=json&sap-client={CLIENT}"
    auth = base64.b64encode(f"{os.environ['SAP_API_USER']}:{os.environ['SAP_API_PASSWORD']}".encode()).decode()
    req = urllib.request.Request(url, headers={"Authorization": "Basic " + auth, "Accept": "application/json"})
    with urllib.request.urlopen(req, context=CTX, timeout=60) as r:
        return json.load(r)["d"]


def login(page: Page, tcode: str):
    page.goto(f"{SAP}/sap/bc/gui/sap/its/webgui?~transaction={tcode}&sap-client={CLIENT}&sap-language=EN")
    page.locator("input[name='sap-user']").fill(os.environ["SAP_UI_USER"])
    page.locator("input[name='sap-password']").fill(os.environ["SAP_UI_PASSWORD"])
    page.locator("#LOGON_BUTTON").click()
    page.locator("#ToolbarOkCode").wait_for(timeout=60000)
    shot(page, f"logged in, {tcode}")


def test_TC_29_sales_tax_on_invoice(page: Page):
    """Policy C-03: taxable items sold to a taxable ship-to are charged sales tax."""
    doc = os.environ.get("O2C_INVOICE", "90000000")
    login(page, "VF03")
    page.locator(IDS["vf03_doc"]).fill(doc)
    page.keyboard.press("Enter")
    page.locator(IDS["vf03_item1_tax"]).wait_for(timeout=60000)
    shot(page, f"invoice {doc} overview")
    ui_tax = page.locator(IDS["vf03_item1_tax"]).inner_text().strip()
    api = odata(f"API_BILLING_DOCUMENT_SRV/A_BillingDocument('{doc}')")
    rate = float(os.environ.get("O2C_TAX_RATE", "0.0725"))
    print("EVIDENCE", json.dumps({"ui_item_tax": ui_tax, "api_TaxAmount": api["TaxAmount"], "api_TotalNetAmount": api["TotalNetAmount"]}))
    assert float(api["TaxAmount"]) > 0, (
        f"No sales tax on invoice {doc}: API TaxAmount {api['TaxAmount']} on net {api['TotalNetAmount']} "
        f"(screen item tax {ui_tax}); policy C-03 expects about {float(api['TotalNetAmount']) * rate:.2f}")


def test_TC_11_invoice_posted_to_accounting(page: Page):
    """Policy C-05: every saved invoice is posted to accounting (balanced journal entry)."""
    login(page, "VF01")
    page.locator(IDS["vf01_delivery"]).fill(os.environ["O2C_DELIVERY"])
    page.keyboard.press("Enter")
    page.wait_for_timeout(8000)
    shot(page, "VF01 billing proposal")
    page.locator(IDS["save"]).click()
    page.wait_for_timeout(15000)
    shot(page, "after save")
    m = re.search(r"Document (\d{8,10})[^\n]{0,20}saved", page.locator("body").inner_text())
    assert m, "UI: no 'Document ... has been saved' message after VF01 save"          # layer 1: screen
    doc = m.group(1).zfill(8)
    api = odata(f"API_BILLING_DOCUMENT_SRV/A_BillingDocument('{doc}')")              # layer 2: API
    print("EVIDENCE", json.dumps({"ui_message": m.group(0), "billing_document": doc,
                                  "api_AccountingPostingStatus": api["AccountingPostingStatus"]}))
    assert api["AccountingPostingStatus"] == "C", (
        f"Invoice {doc} saved on screen but not posted to accounting: AccountingPostingStatus="
        f"{api['AccountingPostingStatus']} (C = posted). Policy C-05 expects a balanced journal entry")
