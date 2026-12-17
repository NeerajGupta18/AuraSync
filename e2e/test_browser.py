"""Browser walk-through. Start e2e/fake_ai_server.py first, then: BASE_URL=http://127.0.0.1:8123 python e2e/test_browser.py"""
import os
import time

from playwright.sync_api import expect, sync_playwright

BASE = os.environ.get("BASE_URL", "http://127.0.0.1:8123")
SHOTS = os.environ.get("SHOTS")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"])
    errors: list[str] = []
    page = browser.new_page(viewport={"width": 1280, "height": 860})
    page.on("pageerror", lambda e: errors.append(str(e)))

    def shot(target, name):
        if SHOTS:
            target.screenshot(path=f"{SHOTS}/{name}.png")

    # Landing: 3D demo and flip card
    page.goto(BASE)
    expect(page.get_by_role("img", name="QR code to download the Android app")).to_be_visible()
    page.get_by_role("button", name="We need to talk. Call me when you're free.").click()
    expect(page.get_by_text("Arjun would probably reply")).to_be_visible(timeout=10000)
    page.wait_for_timeout(1200)
    shot(page, "landing")
    card = page.get_by_role("button", name="Persona card. Click to flip.")
    card.evaluate("e => e.scrollIntoView({block: 'center'})")
    card.click(force=True)  # the card keeps gently moving, so it never counts as "stable"
    page.wait_for_timeout(900)
    shot(page, "flip")

    # Guest demo
    page.goto(f"{BASE}/try")
    page.get_by_role("tab", name="Meera Iyer").click()
    page.get_by_label("Your message to Meera").fill("The release might slip, sorry")
    page.get_by_role("button", name="Check message").click()
    expect(page.get_by_role("img", name="Friction score 9 out of 10")).to_be_visible()
    shot(page, "try")

    # Account, upload, compose, history
    page.goto(f"{BASE}/login?new=1")
    page.get_by_label("Your name").fill("Neha")
    page.get_by_label("Email").fill(f"neha{int(time.time())}@example.com")
    page.get_by_label("Password").fill("password123")
    page.get_by_role("button", name="Create account").click()
    expect(page.get_by_text("No personas yet")).to_be_visible()
    shot(page, "app-empty")
    page.get_by_role("link", name="New persona").click()
    page.get_by_label("Chat file").set_input_files(os.path.join(ROOT, "web/public/demo-chats/arjun.txt"))
    page.get_by_label("Your name in the chat").fill("You")
    page.get_by_role("checkbox").check()
    shot(page, "upload")
    page.get_by_role("button", name="Build persona card").click()
    page.wait_for_url("**/app/personas/*")
    persona_url = page.url
    expect(page.get_by_role("heading", name="Arjun Mehta")).to_be_visible()
    page.get_by_label("Your message to Arjun").fill("We need to talk.")
    page.get_by_role("button", name="Check message").click()
    expect(page.get_by_text("Suggested rewrite")).to_be_visible()
    expect(page.get_by_role("heading", name="History")).to_be_visible()
    shot(page, "persona")

    # Another account cannot open it
    other = browser.new_context().new_page()
    other.goto(f"{BASE}/login?new=1")
    other.get_by_label("Your name").fill("Other")
    other.get_by_label("Email").fill(f"other{int(time.time())}@example.com")
    other.get_by_label("Password").fill("password123")
    other.get_by_role("button", name="Create account").click()
    other.wait_for_url("**/app")
    other.goto(persona_url)
    expect(other.get_by_text("Persona not found")).to_be_visible()

    # Export and delete
    page.get_by_role("link", name="Settings").click()
    with page.expect_download() as d:
        page.get_by_role("button", name="Download my data").click()
    exported = open(d.value.path()).read()
    assert "Arjun Mehta" in exported and "password" not in exported.lower()
    page.on("dialog", lambda dlg: dlg.accept())
    page.get_by_label("Password to delete account").fill("password123")
    page.get_by_role("button", name="Delete").click()
    page.wait_for_url(f"{BASE}/")

    mobile = browser.new_page(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    mobile.goto(BASE)
    mobile.wait_for_timeout(2500)
    shot(mobile, "landing-mobile")

    assert not errors, errors
    browser.close()
    print("E2E PASSED")
