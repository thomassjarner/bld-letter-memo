"""Exercise a published English build with real browser history in temporary profiles.

Run: python tools/check_browser_navigation.py http://localhost:8000/bld-letter-memo/
Playwright and a Chromium browser are needed only for this check.
"""
import argparse
import re
from playwright.sync_api import expect, sync_playwright


def enable_controls(page):
    page.locator("flt-semantics-placeholder, flt-semantics[role=button]").first.wait_for(
        state="attached", timeout=60000)
    placeholder = page.locator("flt-semantics-placeholder").first
    if placeholder.count():
        placeholder.dispatch_event("click")


def button(page, name):
    return page.get_by_role("button", name=name, exact=True).first


def at(page, path):
    page.wait_for_function("p => location.hash === '#' + p", arg=path)


def visible(page, text):
    expect(page.get_by_text(text, exact=False).first).to_be_visible(timeout=45000)


def check(browser, base):
    desktop = browser.new_context(viewport={"width": 1450, "height": 865})
    page = desktop.new_page()
    page.goto(base + "#/timer/stats")
    enable_controls(page)
    visible(page, "No solves in this session yet")
    button(page, "Settings").click()
    at(page, "/settings")
    button(page, "Method Library").click()
    at(page, "/methods")
    page.go_back()
    visible(page, "Account & sync")
    page.go_back()
    visible(page, "No solves in this session yet")
    page.go_forward()
    visible(page, "Account & sync")
    page.go_forward()
    button(page, "Open edge cases").click()
    at(page, "/methods/edges/cases/UB/UL")
    choice = page.get_by_role("button", name=re.compile("UB → UR")).first
    choice.click()
    at(page, "/methods/edges/cases/UB/UR")
    visible(page, "UF · UB → UR")
    copied = page.url
    entries = page.evaluate("history.length")
    choice.click()
    expect(page.get_by_text("UF · UB → UR", exact=False).first).to_be_visible()
    assert page.evaluate("history.length") == entries
    button(page, "Trainer").click()
    at(page, "/methods/edges/trainer")
    button(page, "Corners").click()
    at(page, "/methods/corners/trainer")
    page.go_back()
    at(page, "/methods/edges/trainer")
    page.go_back()
    visible(page, "UF · UB → UR")
    page.reload()
    enable_controls(page)
    visible(page, "UF · UB → UR")
    assert page.url == copied

    # A sender's preferences or saved scheme aren't required on another device.
    phone = browser.new_context(viewport={"width": 390, "height": 780})
    other = phone.new_page()
    other.goto(copied)
    enable_controls(other)
    # On a narrow screen Flutter exposes the case header as a named group.
    expect(other.get_by_role("group", name=re.compile("UF · UB → UR")).first).to_be_visible(timeout=45000)
    phone.close()

    button(page, "Practice").click()
    button(page, "Open Progressive Memo").click()
    at(page, "/progressive-memo")
    button(page, "Statistics").click()
    at(page, "/progressive-memo/stats")
    visible(page, "No saved memo rounds")
    page.go_back()
    at(page, "/progressive-memo")
    visible(page, "Constraints")
    desktop.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("--chromium", help="Optional path to a Chromium executable")
    args = parser.parse_args()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=args.chromium,
                                     args=["--enable-unsafe-swiftshader", "--use-angle=swiftshader"])
        try:
            check(browser, args.url.rstrip("/") + "/")
        finally:
            browser.close()
    print("Sharing, refresh, Back and Forward passed.")
