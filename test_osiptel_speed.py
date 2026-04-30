#!/usr/bin/env python3
"""
Test para verificar la velocidad de navegación y búsqueda en OSIPTEL
"""

import asyncio
import time
from playwright.async_api import async_playwright


async def test_osiptel_navigation():
    """Test OSIPTEL page navigation and search"""
    
    print("=" * 80)
    print("TEST DE NAVEGACIÓN A OSIPTEL")
    print("=" * 80)
    
    async with async_playwright() as p:
        # Launch browser
        print("\n[1] Lanzando Chromium...")
        start_launch = time.time()
        browser = await p.chromium.launch(
            headless=True,
            args=['--disable-gpu', '--no-sandbox']
        )
        launch_time = time.time() - start_launch
        print(f"    ✓ Tiempo: {launch_time:.1f}s")
        
        # Create page
        print("\n[2] Creando página...")
        start_page = time.time()
        page = await browser.new_page()
        page_time = time.time() - start_page
        print(f"    ✓ Tiempo: {page_time:.1f}s")
        
        # Navigate to OSIPTEL
        print("\n[3] Navegando a OSIPTEL...")
        start_nav = time.time()
        try:
            await page.goto(
                "https://checatuslineas.osiptel.gob.pe/",
                timeout=180000,
                wait_until='networkidle'
            )
            nav_time = time.time() - start_nav
            print(f"    ✓ Tiempo: {nav_time:.1f}s")
        except Exception as e:
            nav_time = time.time() - start_nav
            print(f"    ✗ Error: {e}")
            print(f"    ✗ Tiempo antes del error: {nav_time:.1f}s")
        
        # Wait for form element
        print("\n[4] Esperando form de búsqueda...")
        start_wait = time.time()
        try:
            await page.wait_for_selector('#IdTipoDoc', timeout=60000)
            wait_time = time.time() - start_wait
            print(f"    ✓ Tiempo: {wait_time:.1f}s")
        except Exception as e:
            wait_time = time.time() - start_wait
            print(f"    ✗ Error: {e}")
            print(f"    ✗ Tiempo antes del error: {wait_time:.1f}s")
        
        # Fill form
        print("\n[5] Rellenando formulario...")
        start_fill = time.time()
        try:
            await page.evaluate('document.getElementById("IdTipoDoc").value = "2"')
            await page.wait_for_timeout(500)
            await page.evaluate('document.getElementById("NumeroDocumento").value = "20545165415"')
            await page.wait_for_timeout(500)
            await page.evaluate('document.getElementById("btnBuscar").click()')
            await page.wait_for_timeout(4000)
            fill_time = time.time() - start_fill
            print(f"    ✓ Tiempo: {fill_time:.1f}s")
        except Exception as e:
            fill_time = time.time() - start_fill
            print(f"    ✗ Error: {e}")
            print(f"    ✗ Tiempo antes del error: {fill_time:.1f}s")
        
        # Close
        await browser.close()
        
        print("\n" + "=" * 80)
        print("RESUMEN DE TIEMPOS:")
        print("=" * 80)
        print(f"  Lanzamiento del navegador:  {launch_time:>6.1f}s")
        print(f"  Creación de página:         {page_time:>6.1f}s")
        print(f"  Navegación a OSIPTEL:       {nav_time:>6.1f}s")
        print(f"  Espera de form:             {wait_time:>6.1f}s")
        print(f"  Búsqueda y espera:          {fill_time:>6.1f}s")
        print(f"  {'─' * 80}")
        total_time = launch_time + page_time + nav_time + wait_time + fill_time
        print(f"  TOTAL:                      {total_time:>6.1f}s")
        print("=" * 80)


if __name__ == "__main__":
    asyncio.run(test_osiptel_navigation())
