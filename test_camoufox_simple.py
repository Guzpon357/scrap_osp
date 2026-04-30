#!/usr/bin/env python3
"""
Test Camoufox browser without proxy
"""

import asyncio
from camoufox.async_api import AsyncCamoufox


async def main():
    print("Testing Camoufox without proxy...")
    try:
        context = AsyncCamoufox(
            headless=False,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--disable-gpu',
                '--no-sandbox',
            ],
            timeout=60000,
        )
        browser = await context.__aenter__()
        print("✓ Camoufox launched!")
        page = await browser.new_page()
        print("✓ Page created!")
        await page.goto("https://www.google.com", timeout=30000)
        print("✓ Page loaded!")
        await context.__aexit__(None, None, None)
        print("✓ Success!")
        return True
    except Exception as e:
        print(f"✗ Error: {type(e).__name__}: {e}")
        return False


if __name__ == "__main__":
    asyncio.run(main())
