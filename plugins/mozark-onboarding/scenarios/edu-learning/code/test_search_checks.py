"""Hand-added checks for TC-11 / TC-12: what the recording could not capture because the app failed."""
import os
os.makedirs("shots", exist_ok=True)
URL_ENV = os.environ.get("APP_URL", "https://testing.dev.mozark.ai")
import re
from playwright.sync_api import Page, expect

URL = URL_ENV.rstrip("/") + "/courses"

def search(page: Page, text: str):
    box = page.get_by_placeholder(re.compile("Python, valuation", re.I))
    box.fill(text)
    page.wait_for_timeout(1500)

def test_tc11_search_cpp_has_no_server_error(page: Page):
    errors = []
    page.on("response", lambda r: errors.append(f"{r.status} {r.url}") if "/api/courses" in r.url and r.status >= 500 else None)
    page.goto(URL)
    expect(page.get_by_text(re.compile(r"25 on the board", re.I))).to_be_visible()
    page.screenshot(path="shots/tc11-1-courses.png")
    search(page, "C++")
    page.screenshot(path="shots/tc11-2-after-cpp.png")
    assert not errors, f"Search for C++ made the server fail: {errors}"
    expect(page.get_by_text(re.compile(r"results? for|Nothing matches", re.I)).first).to_be_visible()

def test_tc12_trailing_space_returns_same_programs(page: Page):
    page.goto(URL)
    search(page, "python")
    plain = page.get_by_text(re.compile(r"\d+ results? for", re.I)).first.inner_text()
    page.screenshot(path="shots/tc12-1-python.png")
    search(page, "python ")
    page.screenshot(path="shots/tc12-2-python-space.png")
    padded = page.get_by_text(re.compile(r"\d+ results? for|Nothing matches", re.I)).first.inner_text()
    assert re.search(r"\d+", plain).group(0) == (re.search(r"\d+", padded) or [None])[0], f"'python' -> {plain!r} but 'python ' -> {padded!r}"
