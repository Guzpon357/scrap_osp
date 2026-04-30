#!/usr/bin/env python3
"""
RESUMEN COMPLETO DE TESTS - OSIPTEL SCRAPER
"""

import subprocess
import sys
import os

def run_test(test_name, test_file):
    """Run a single test file and return if passed"""
    print(f"\n{'='*80}")
    print(f"Ejecutando: {test_name}")
    print(f"{'='*80}")
    
    try:
        result = subprocess.run(
            [sys.executable, test_file],
            cwd=".",
            capture_output=False,
            timeout=60
        )
        return result.returncode == 0
    except subprocess.TimeoutExpired:
        print(f"✗ Test {test_name} se agotó el tiempo")
        return False
    except Exception as e:
        print(f"✗ Error ejecutando {test_name}: {e}")
        return False

def main():
    # Set encoding
    os.environ['PYTHONIOENCODING'] = 'utf-8'
    
    print("""
╔══════════════════════════════════════════════════════════════════════════════╗
║                    OSIPTEL SCRAPER - SUITE DE TESTS                          ║
║                     Verificación completa del proyecto                        ║
╚══════════════════════════════════════════════════════════════════════════════╝
""")
    
    tests = [
        ("Test 1: Importación de módulos", "test_classes.py"),
        ("Test 2: Lectura de datos CSV", "test_data.py"),
        ("Test 3: Configuración del sistema", "test_config.py"),
    ]
    
    results = {}
    for test_name, test_file in tests:
        if os.path.exists(test_file):
            results[test_name] = run_test(test_name, test_file)
        else:
            print(f"✗ Archivo de test no encontrado: {test_file}")
            results[test_name] = False
    
    # Print summary
    print(f"\n{'='*80}")
    print("RESUMEN DE RESULTADOS")
    print(f"{'='*80}\n")
    
    passed = 0
    failed = 0
    
    for test_name, result in results.items():
        status = "✓ PASÓ" if result else "✗ FALLÓ"
        symbol = "✓" if result else "✗"
        print(f"{symbol} {test_name}: {status}")
        if result:
            passed += 1
        else:
            failed += 1
    
    total = len(results)
    print(f"\n{'='*80}")
    print(f"TOTAL: {passed}/{total} tests pasaron")
    print(f"{'='*80}\n")
    
    if failed == 0:
        print("""
╔══════════════════════════════════════════════════════════════════════════════╗
║                         ✓ TODOS LOS TESTS PASARON                            ║
║                                                                              ║
║  El proyecto está listo para usar. Próximos pasos:                          ║
║                                                                              ║
║  1. Verificar credenciales de proxy en config.py                            ║
║  2. Ejecutar: python run_auto.py <archivo_csv>                              ║
║  3. Monitorear osiptel_output/ para resultados                              ║
╚══════════════════════════════════════════════════════════════════════════════╝
""")
        return 0
    else:
        print(f"""
╔══════════════════════════════════════════════════════════════════════════════╗
║                   ✗ ALGUNOS TESTS FALLARON ({failed} fallos)                  ║
║                                                                              ║
║  Revisa los errores arriba y corrígelos antes de ejecutar el scraper        ║
╚══════════════════════════════════════════════════════════════════════════════╝
""")
        return 1

if __name__ == "__main__":
    sys.exit(main())
