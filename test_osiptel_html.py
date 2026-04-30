#!/usr/bin/env python3
"""
Test para ver el HTML de OSIPTEL y encontrar los selectores reales
"""

import asyncio
from playwright.async_api import async_playwright


async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False, args=['--disable-gpu', '--no-sandbox'])
        page = await browser.new_page()
        
        print("Navegando a OSIPTEL...")
        await page.goto("https://checatuslineas.osiptel.gob.pe/", timeout=180000, wait_until='networkidle')
        
        print("Esperando 5 segundos para que cargue completamente...")
        await page.wait_for_timeout(5000)
        
        print("\nBuscando elementos del formulario...")
        
        # Try different selectors
        selectors = [
            '#IdTipoDoc',
            '[name="IdTipoDoc"]',
            'select',
            'input[type="text"]',
            'button',
            '[id*="Tipo"]',
            '[id*="Documento"]',
            '[id*="tipo"]',
        ]
        
        for selector in selectors:
            try:
                elements = await page.locator(selector).all()
                if elements:
                    print(f"\n✓ {selector} encontrado ({len(elements)} elementos)")
                    for i, el in enumerate(elements[:3]):  # Show first 3
                        html = await el.evaluate("el => el.outerHTML")
                        print(f"  [{i}]: {html[:100]}...")
            except:
                pass
        
        print("\n\nHTML de la página:")
        html = await page.content()
        
        # Look for form-related content
        if 'form' in html.lower():
            print("✓ Página contiene <form>")
        if 'IdTipoDoc' in html:
            print("✓ Página contiene 'IdTipoDoc'")
        if 'NumeroDocumento' in html:
            print("✓ Página contiene 'NumeroDocumento'")
        if 'btnBuscar' in html:
            print("✓ Página contiene 'btnBuscar'")
            
        # Save HTML for inspection
        with open('osiptel_page.html', 'w', encoding='utf-8') as f:
            f.write(html)
        print("\n✓ HTML guardado en osiptel_page.html")
        
        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
