import asyncio
from playwright.async_api import async_playwright
import time

async def test_themes():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)

        # Test original theme functionality works + verify our two new themes
        themes_to_test = ['matrix', 'cyberpunk', 'hacker', 'rich']

        for theme_id in themes_to_test:
            print(f"Testing theme: {theme_id}")
            context = await browser.new_context()
            page = await context.new_page()

            # The app picks a random theme on load. Let's mock Math.random to pick the exact theme.
            await page.add_init_script(f"""
                window.Math.random = () => {{
                    // Wait until themes is defined (it's globally scoped in index.html, not in a module)
                    // But we actually need to evaluate just before onload happens.
                }};
            """)

            # Navigate to the page
            await page.goto('http://localhost:8000/index.html', wait_until='networkidle')

            # Overwrite the theme right after load to bypass random selection
            await page.evaluate(f"""
                const themeIndex = themes.findIndex(t => t.id === '{theme_id}');
                if (themeIndex !== -1) {{
                    currentTheme = themes[themeIndex];
                    const styleEl = document.getElementById('dynamic-style');
                    const fontImports = currentTheme.fonts.map(f => `@import url('${{f}}');`).join('\\n');
                    styleEl.innerHTML = `${{fontImports}}\\n${{currentTheme.css}}`;
                    document.getElementById('app-root').innerHTML = getLayout(currentTheme);
                    if(currentTheme.initExtra) {{
                        currentTheme.initExtra();
                    }}
                }}
            """)

            # Check basic rendering
            assert await page.locator('#btn-name').is_visible()
            assert await page.locator('#btn-photo').is_visible()
            assert await page.locator('#mainInput').is_visible()

            # Test photo functionality
            await page.click('#btn-photo')

            # Ensure main input is hidden and image file is shown
            main_input_visible = await page.locator('#mainInput').is_visible()
            image_file_visible = await page.locator('#imageFile').is_visible()

            if main_input_visible or not image_file_visible:
                print(f"Failed photo mode visibility on theme {theme_id}")

            assert not main_input_visible
            assert image_file_visible

            await context.close()
            print(f"Theme {theme_id} passed!")

        await browser.close()
        print("All tests passed!")

if __name__ == '__main__':
    asyncio.run(test_themes())
