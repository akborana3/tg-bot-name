import asyncio
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()

        # Listen for console logs
        page.on("console", lambda msg: print(f"Console {msg.type}: {msg.text}"))
        page.on("pageerror", lambda err: print(f"Page Error: {err}"))

        await page.goto("http://localhost:8000/index.html")
        await page.wait_for_timeout(2000) # Wait for animations to finish

        await page.screenshot(path="screenshot.png")
        await browser.close()
        print("Done")

asyncio.run(main())
