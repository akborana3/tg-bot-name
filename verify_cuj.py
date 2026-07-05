import asyncio
import os
import glob
from playwright.async_api import async_playwright

async def run():
    # clear old videos
    for f in glob.glob('/home/jules/verification/videos/*.webm'):
        os.remove(f)

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(
            record_video_dir="/home/jules/verification/videos",
            record_video_size={"width": 1280, "height": 720}
        )
        page = await context.new_page()

        try:
            print("Navigating to local server...")
            await page.goto('http://localhost:8000/index.html')
            await page.wait_for_load_state('networkidle')
            await page.wait_for_timeout(500)

            # Switch to Matrix theme
            print("Testing Theme Switching (Matrix)...")
            await page.evaluate("changeTheme('matrix')")
            await page.wait_for_timeout(1000)

            # Switch to Cyberpunk theme
            print("Testing Theme Switching (Cyberpunk)...")
            await page.evaluate("changeTheme('cyberpunk')")
            await page.wait_for_timeout(1500)

            # Test Photo Upload UI
            print("Testing Photo Upload UI...")
            await page.click('#btn-photo')
            await page.wait_for_function('document.getElementById("imageFile").style.display === "block"')
            await page.wait_for_timeout(500)

            print("Verifying error notification without token...")
            await page.click('button.btn:first-of-type')
            await page.wait_for_timeout(1000)

            # Toastify elements should be in the DOM
            toast_exists = await page.evaluate('document.querySelector(".toastify") !== null')
            print(f"Toastify notification shown: {toast_exists}")

            await page.screenshot(path="/home/jules/verification/screenshots/verification.png")
            await page.wait_for_timeout(1500)

        finally:
            await context.close()
            await browser.close()

if __name__ == '__main__':
    asyncio.run(run())
