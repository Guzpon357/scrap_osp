#!/usr/bin/env python3
"""
OSIPTEL Scraper - Versión Simple sin Proxy
Testear si el scraper funciona sin las complejidades de Camoufox + Proxy
"""

import asyncio
import pandas as pd
from playwright.async_api import async_playwright


async def scrape_ruc(page, ruc: str):
    """Scrape RUC from OSIPTEL"""
    try:
        # Navigate to OSIPTEL
        await page.goto("https://checatuslineas.osiptel.gob.pe/", timeout=30000, wait_until='networkidle')
        
        # Wait for form
        await page.wait_for_selector('#IdTipoDoc', timeout=10000)
        
        # Select RUC (document type 2)
        await page.evaluate('document.getElementById("IdTipoDoc").value = "2"')
        
        # Enter RUC
        await page.evaluate(f'document.getElementById("NumeroDocumento").value = "{ruc}"')
        
        # Click search
        await page.evaluate('document.getElementById("btnBuscar").click()')
        
        # Wait for results
        await asyncio.sleep(4)
        
        # Extract data
        data = await page.evaluate('''() => {
            const table = document.getElementById("GridConsulta");
            if (!table) return [];
            
            const rows = table.rows;
            const data = [];
            
            for (let i = 1; i < rows.length; i++) {
                const row = rows[i];
                if (row.className && row.className.includes('GridPager')) continue;
                
                const cells = row.cells;
                if (!cells || cells.length < 3) continue;
                
                const rowData = [];
                for (let j = 0; j < cells.length; j++) {
                    rowData.push(cells[j].innerText ? cells[j].innerText.trim() : '');
                }
                
                if (rowData.length >= 3 && rowData[0]) {
                    data.push(rowData);
                }
            }
            
            return data;
        }''')
        
        return {
            'ruc': ruc,
            'success': True,
            'lines': len(data),
            'data': data
        }
        
    except Exception as e:
        return {
            'ruc': ruc,
            'success': False,
            'error': str(e)
        }


async def main():
    print("OSIPTEL Scraper - Versión Simple (sin proxy)")
    print("=" * 80)
    
    # Read CSV
    try:
        df = pd.read_csv('rucs/RUCS_a_scrapear_1_228k_parte_2_de_2.csv')
        ruc_col = None
        for col in df.columns:
            if 'ruc' in col.lower():
                ruc_col = col
                break
        if not ruc_col:
            ruc_col = df.columns[0]
        
        rucs = df[ruc_col].astype(str).str.strip().tolist()
        rucs = [r for r in rucs if r and len(r) == 11 and r.isdigit()][:10]  # First 10 only for test
        
        print(f"RUCs a procesar: {len(rucs)}")
        print("=" * 80)
        
    except Exception as e:
        print(f"Error leyendo CSV: {e}")
        return
    
    # Test con Firefox
    async with async_playwright() as p:
        browser = await p.firefox.launch(headless=False)
        context = await browser.new_context()
        page = await context.new_page()
        
        results = []
        for i, ruc in enumerate(rucs):
            print(f"[{i+1}/{len(rucs)}] Procesando RUC: {ruc}...", end=' ')
            result = await scrape_ruc(page, ruc)
            results.append(result)
            
            if result['success']:
                print(f"✓ OK ({result['lines']} líneas)")
            else:
                print(f"✗ Error: {result['error'][:50]}")
            
            await asyncio.sleep(2)
        
        await browser.close()
    
    # Summary
    print("=" * 80)
    successful = sum(1 for r in results if r['success'])
    print(f"Resultados: {successful}/{len(results)} exitosos")
    
    # Save
    with open('test_results.txt', 'w') as f:
        for r in results:
            f.write(str(r) + '\n')
    
    print("Resultados guardados en: test_results.txt")


if __name__ == "__main__":
    asyncio.run(main())
