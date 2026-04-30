#!/usr/bin/env python3
"""
Test de navegación con diferentes wait_until estrategias
"""

import asyncio
import time
from playwright.async_api import async_playwright


async def test_with_strategy(strategy):
    """Test OSIPTEL with different wait strategies"""
    
    print(f"\n{'='*80}")
    print(f"TEST CON wait_until='{strategy}'")
    print(f"{'='*80}")
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True, args=['--disable-gpu', '--no-sandbox'])
        page = await browser.new_page()
        
        # Navigate
        print(f"[1] Navegando...")
        start = time.time()
        try:
            await page.goto(
                "https://checatuslineas.osiptel.gob.pe/",
                timeout=180000,
                wait_until=strategy
            )
            nav_time = time.time() - start
            print(f"    ✓ Navegación completada en {nav_time:.1f}s")
        except Exception as e:
            nav_time = time.time() - start
            print(f"    ✗ Error en navegación después de {nav_time:.1f}s: {str(e)[:100]}")
            await browser.close()
            return
        
        # Wait for selector
        print(f"[2] Esperando formulario...")
        start = time.time()
        try:
            await page.wait_for_selector('#IdTipoDoc', timeout=10000)
            wait_time = time.time() - start
            print(f"    ✓ Formulario encontrado en {wait_time:.1f}s")
            result = "✓ FUNCIONA"
        except Exception as e:
            wait_time = time.time() - start
            print(f"    ✗ Formulario NO encontrado después de {wait_time:.1f}s")
            result = "✗ NO FUNCIONA"
        
        await browser.close()
        
        return {
            'strategy': strategy,
            'nav_time': nav_time,
            'wait_time': wait_time,
            'result': result
        }


async def main():
    strategies = ['load', 'domcontentloaded', 'networkidle', 'commit']
    
    print("="*80)
    print("PRUEBAS DE ESTRATEGIAS DE CARGA DE PÁGINA")
    print("="*80)
    
    results = []
    for strategy in strategies:
        result = await test_with_strategy(strategy)
        if result:
            results.append(result)
    
    print(f"\n{'='*80}")
    print("RESUMEN DE RESULTADOS")
    print(f"{'='*80}")
    for r in results:
        print(f"  {r['strategy']:20} | Nav: {r['nav_time']:5.1f}s | Wait: {r['wait_time']:5.1f}s | {r['result']}")
    print("="*80)


if __name__ == "__main__":
    asyncio.run(main())
