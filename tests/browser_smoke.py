"""Run against a disposable seeded instance controlled by the test runner."""
import os
import subprocess
import tempfile
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

url = os.environ["VOCALIS_BROWSER_URL"]
password = os.environ["VOCALIS_BROWSER_PASSWORD"]
with tempfile.TemporaryDirectory() as directory, sync_playwright() as playwright:
    wav = Path(directory) / "browser-synthetic.wav"
    subprocess.run([
        "ffmpeg", "-nostdin", "-v", "error", "-f", "lavfi",
        "-i", "flite=text=the customer asked for a refund because the payment was late",
        str(wav),
    ], check=True)
    browser = playwright.chromium.launch(executable_path=os.getenv("VOCALIS_CHROMIUM"))
    page = browser.new_page(viewport={"width": 1440, "height": 1000})
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(url)
    page.locator("#login-form input[name=email]").fill("browser@example.test")
    page.locator("#login-form input[name=password]").fill(password)
    page.locator("#login-form button").click()
    expect(page.get_by_role("heading", name="Operations overview")).to_be_visible()
    expect(page.locator("#metrics .metric").first).to_be_visible()
    page.locator("#upload-form input[type=file]").set_input_files(wav)
    page.locator("#upload-form input[type=checkbox]").check()
    page.get_by_role("button", name="Queue recording").click()
    expect(page.get_by_role("heading", name="Timestamped transcript")).to_be_visible(timeout=25000)
    expect(page.locator("#call-report ol li").first).to_be_visible()
    page.get_by_text("Record human review", exact=True).click()
    page.get_by_label("Reviewed category").select_option("Refunds")
    page.get_by_label("Review note").fill("Verified from the synthetic reference.")
    page.get_by_role("button", name="Save review").click()
    expect(page.get_by_role("heading", name="Human review history")).to_be_visible()
    page.get_by_role("button", name="Close", exact=True).click()
    bad = Path(directory) / "not-a-recording.wav"
    bad.write_text("unrecognized recording")
    page.locator("#upload-form input[type=file]").set_input_files([wav, bad])
    page.locator("#upload-form input[type=checkbox]").check()
    page.get_by_role("button", name="Queue recording").click()
    expect(page.locator("#notice")).to_contain_text("1 previously uploaded")
    expect(page.locator("#notice")).to_contain_text("not-a-recording.wav")

    with page.expect_download() as exported:
        page.get_by_role("link", name="Excel", exact=True).click()
    assert exported.value.suggested_filename == "vocalis-calls.xlsx"
    page.get_by_text("New action", exact=True).click()
    page.locator("#action-form input[name=issue]").fill("Refund messaging")
    page.locator("#action-form input[name=owner]").fill("Finance")
    page.locator("#action-form input[name=due]").fill("2027-01-15")
    page.locator("#action-form input[name=description]").fill("Review clarity of the published process.")
    page.get_by_role("button", name="Create action").click()
    expect(page.get_by_text("Refund messaging · 0%")).to_be_visible()
    page.get_by_text("Compare solutions", exact=True).click()
    for alternative in "ABC":
        page.get_by_label("Alternative " + alternative, exact=True).fill("Option " + alternative)
        for score in page.get_by_label(alternative + " score for", exact=False).all():
            score.fill({"A": "75", "B": "60", "C": "40"}[alternative])
    page.get_by_role("button", name="Rank alternatives").click()
    expect(page.locator("#ranking li").first).to_have_text("Option A · 75.0%")
    page.get_by_text("Compare solutions", exact=True).click()
    screenshot = os.getenv("VOCALIS_SCREENSHOT")
    if screenshot:
        page.evaluate("window.scrollTo(0, 0)")
        page.screenshot(path=screenshot)
    page.set_viewport_size({"width": 390, "height": 844})
    page.get_by_role("button", name="العربية").click()
    assert page.locator("html").get_attribute("dir") == "rtl"
    assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth"), page.evaluate("Array.from(document.querySelectorAll('*')).filter(e => e.getBoundingClientRect().left < -1).slice(0,12).map(e => [e.tagName,e.id,e.getBoundingClientRect().left])")
    assert not errors, errors
    browser.close()
print("Browser smoke passed")
