#!/usr/bin/env python3
"""
Test que verifica que las clases principales se instancian correctamente
"""

import sys
sys.path.insert(0, '.')

from osiptel_core import ScraperConfig, ProxyConfig, ProgressManager, ResultsWriter
from osiptel_worker import ProxyManager
from osiptel_main import ScraperOrchestrator
from system_optimizer import SystemOptimizer

def test_proxy_config():
    """Test ProxyConfig instantiation"""
    try:
        config = ProxyConfig(
            username="test_user",
            password="test_pass",
            host="proxy.example.com",
            port=3128
        )
        assert config.username == "test_user"
        assert config.is_configured() == True
        print("✓ ProxyConfig funciona correctamente")
        return True
    except Exception as e:
        print(f"✗ ProxyConfig falló: {e}")
        return False

def test_scraper_config():
    """Test ScraperConfig instantiation"""
    try:
        config = ScraperConfig()
        assert config.max_workers > 0
        assert config.max_bandwidth_mb > 0
        assert config.max_retries > 0
        print("✓ ScraperConfig funciona correctamente")
        return True
    except Exception as e:
        print(f"✗ ScraperConfig falló: {e}")
        return False

def test_progress_manager():
    """Test ProgressManager instantiation"""
    try:
        config = ScraperConfig()
        pm = ProgressManager(config)
        assert pm is not None
        print("✓ ProgressManager funciona correctamente")
        return True
    except Exception as e:
        print(f"✗ ProgressManager falló: {e}")
        return False

def test_results_writer():
    """Test ResultsWriter instantiation"""
    try:
        config = ScraperConfig()
        rw = ResultsWriter(config, "test")
        assert rw is not None
        print("✓ ResultsWriter funciona correctamente")
        return True
    except Exception as e:
        print(f"✗ ResultsWriter falló: {e}")
        return False

def test_proxy_manager():
    """Test ProxyManager instantiation"""
    try:
        proxy_config = ProxyConfig(
            username="test",
            password="test",
            host="proxy.example.com",
            port=3128
        )
        pm = ProxyManager(proxy_config)
        assert pm is not None
        print("✓ ProxyManager funciona correctamente")
        return True
    except Exception as e:
        print(f"✗ ProxyManager falló: {e}")
        return False

def test_system_optimizer():
    """Test SystemOptimizer instantiation"""
    try:
        optimizer = SystemOptimizer()
        assert optimizer is not None
        print("✓ SystemOptimizer funciona correctamente")
        return True
    except Exception as e:
        print(f"✗ SystemOptimizer falló: {e}")
        return False

def test_scraper_orchestrator():
    """Test ScraperOrchestrator instantiation"""
    try:
        config = ScraperConfig()
        orchestrator = ScraperOrchestrator(config, "test")
        assert orchestrator is not None
        assert len(orchestrator.workers) == 0  # No workers yet
        print("✓ ScraperOrchestrator funciona correctamente")
        return True
    except Exception as e:
        print(f"✗ ScraperOrchestrator falló: {e}")
        return False

def main():
    print("=" * 80)
    print("TEST DE CLASES PRINCIPALES")
    print("=" * 80)
    
    tests = [
        test_proxy_config,
        test_scraper_config,
        test_progress_manager,
        test_results_writer,
        test_proxy_manager,
        test_system_optimizer,
        test_scraper_orchestrator,
    ]
    
    results = []
    for test in tests:
        try:
            result = test()
            results.append(result)
        except Exception as e:
            print(f"✗ Test {test.__name__} falló con excepción: {e}")
            results.append(False)
    
    print("\n" + "=" * 80)
    passed = sum(results)
    total = len(results)
    print(f"RESULTADOS: {passed}/{total} tests pasaron")
    
    if passed == total:
        print("✓ TODOS LOS TESTS PASARON")
        return 0
    else:
        print(f"✗ {total - passed} tests FALLARON")
        return 1

if __name__ == "__main__":
    sys.exit(main())
