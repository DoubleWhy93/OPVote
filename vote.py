"""
Voting script using Playwright with Chrome.
Target: https://onepiecewt100-2026.com/zh-hans/vote/?id=1506
Each attempt: open browser -> vote -> close browser -> wait 10s -> repeat.
"""

from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout
import time

URL = "https://onepiecewt100-2026.com/zh-hans/vote/?id=1506"

SUBMIT_SELECTORS = [
    ".vote-submmit",
    ".vote-submit",
    "button:has-text('投票')",
    "input[type='submit']",
    "button[type='submit']",
]

CHECKBOX_SELECTORS = [
    "input[name='consent']",
    "input[type='checkbox']",
]


def wait_for_page(page):
    page.wait_for_load_state("networkidle", timeout=30000)
    page.wait_for_load_state("domcontentloaded")
    time.sleep(2)


def check_agree_checkbox(page) -> bool:
    for sel in CHECKBOX_SELECTORS:
        try:
            cb = page.locator(sel).first
            cb.wait_for(state="visible", timeout=3000)
            if not cb.is_checked():
                cb.check()
                print(f"Checked agreement checkbox: {sel}")
            else:
                print(f"Checkbox already checked: {sel}")
            return True
        except PWTimeout:
            continue
        except Exception as e:
            print(f"  [checkbox {sel}] error: {e}")
            continue
    return False


def find_and_click_vote(page) -> bool:
    for sel in SUBMIT_SELECTORS:
        try:
            btn = page.locator(sel).first
            btn.wait_for(state="visible", timeout=3000)
            print(f"Found button with selector: {sel}")
            btn.click()
            return True
        except PWTimeout:
            continue
        except Exception as e:
            print(f"  [{sel}] error: {e}")
            continue
    return False


def do_vote(p):
    browser = p.chromium.launch(channel="chrome", headless=False, args=["--start-maximized"])
    context = browser.new_context(no_viewport=True)
    page = context.new_page()

    try:
        print(f"Navigating to {URL}")
        page.goto(URL)
        wait_for_page(page)

        print("Looking for agree checkbox...")
        checked = check_agree_checkbox(page)
        if not checked:
            print("Warning: could not find agree checkbox, trying to vote anyway...")

        time.sleep(0.5)

        print("Searching for vote button...")
        clicked = find_and_click_vote(page)
        if clicked:
            print("Vote submitted!")
            time.sleep(2)
        else:
            print("Could not find vote button — dumping visible elements:")
            els = page.locator("button, input[type='submit'], input[type='checkbox'], [class*='vote'], [class*='submit']").all()
            for el in els:
                try:
                    print(f"  tag={el.evaluate('el => el.tagName')} class={el.get_attribute('class')} text={el.inner_text()[:50]}")
                except Exception:
                    pass
    finally:
        browser.close()
        print("Browser closed.")


def vote_loop():
    attempt = 0
    with sync_playwright() as p:
        while True:
            attempt += 1
            print(f"\n[Attempt {attempt}]")
            do_vote(p)
            print("Waiting 10 seconds...")
            time.sleep(10)


if __name__ == "__main__":
    vote_loop()
