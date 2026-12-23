from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as driver:
    browser = driver.chromium.launch(channel="chrome")
    page = browser.new_page(offline=True)
    page.set_default_timeout(3000)
    page.on("pageerror", lambda error: print(error))
    page.goto(Path("desk.html").resolve().as_uri())
    page.locator("h1").get_by_text("Untitled").wait_for()
    page.locator("#open").set_input_files("posts/welcome.md")
    page.get_by_text("Opened Markdown.", exact=False).wait_for()
    page.get_by_text("Save locally").click()
    page.reload()
    page.get_by_text("Restored your local draft.").wait_for()
    with page.expect_download() as result:
        page.get_by_text("Download .md").click()
    assert result.value.suggested_filename == "welcome.md"
    assert result.value.path().read_text() == Path("posts/welcome.md").read_text()
    page.locator("#source").fill("## Changed")
    page.get_by_role("heading", name="Changed").wait_for()
    page.get_by_text("New post").click()
    page.get_by_text("Keep editing").click()
    assert page.locator("#source").input_value() == "## Changed"
    page.get_by_text("New post").click()
    page.get_by_text("Discard changes and continue").click()
    page.get_by_text("Opened Markdown.", exact=False).wait_for()
    assert "draft: true" in page.locator("#source").input_value()
    page.goto(Path("usage.html").resolve().as_uri())
    page.get_by_role("link", name="Example post").wait_for()
    page.get_by_role("link", name="Example blog").click()
    assert page.url.endswith("#example")
    browser.close()
