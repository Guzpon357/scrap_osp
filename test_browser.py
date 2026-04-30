#!/usr/bin/env python3
"""
Test script to verify browser launch without Camoufox
"""

import asyncio
from playwright.async_api import async_playwright


async def test_chromium():
    """Test Chromium browser"""
    print("Testing Chromium browser...")
    try:
        async with async_playwright() as p:
            browser = await p.chromium.launch(
                headless=False,
                args=['--disable-gpu', '--no-sandbox'],
            )
            print("✓ Chromium launched successfully!")
            page = await browser.new_page()
            print("✓ Page created successfully!")
            await browser.close()
            print("✓ Browser closed successfully!")
            return True
    except Exception as e:
        print(f"✗ Chromium failed: {e}")
        return False


async def test_firefox():
    """Test Firefox browser"""
    print("\nTesting Firefox browser...")
    try:
        async with async_playwright() as p:
            browser = await p.firefox.launch(
                headless=False,
                args=['--disable-gpu', '--no-sandbox'],
            )
            print("✓ Firefox launched successfully!")
            page = await browser.new_page()
            print("✓ Page created successfully!")
            await browser.close()
            print("✓ Browser closed successfully!")
            return True
    except Exception as e:
        print(f"✗ Firefox failed: {e}")
        return False


async def test_camoufox():
    """Test Camoufox browser"""
    print("\nTesting Camoufox browser (without proxy)...")
    try:
        from camoufox.async_api import AsyncCamoufox
        
        context = AsyncCamoufox(
            headless=False,
            args=['--disable-blink-features=AutomationControlled', '--disable-gpu', '--no-sandbox'],
            timeout=60000,
        )
        browser = await context.__aenter__()
        print("✓ Camoufox launched successfully!")
        page = await browser.new_page()
        print("✓ Page created successfully!")
        await context.__aexit__(None, None, None)
        print("✓ Browser closed successfully!")
        return True
    except Exception as e:
        print(f"✗ Camoufox failed: {e}")
        return False


async def main():
    print("=" * 80)
    print("BROWSER COMPATIBILITY TEST")
    print("=" * 80)
    
    chromium_ok = await test_chromium()
    firefox_ok = await test_firefox()
    camoufox_ok = await test_camoufox()
    
    print("\n" + "=" * 80)
    print("RESULTS:")
    print(f"  Chromium:  {'✓ OK' if chromium_ok else '✗ FAILED'}")
    print(f"  Firefox:   {'✓ OK' if firefox_ok else '✗ FAILED'}")
    print(f"  Camoufox:  {'✓ OK' if camoufox_ok else '✗ FAILED'}")
    print("=" * 80)


if __name__ == "__main__":
    asyncio.run(main())
