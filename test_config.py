#!/usr/bin/env python3
"""
Test que verifica la detección y configuración del sistema
"""

import sys
sys.path.insert(0, '.')

from system_optimizer import SystemOptimizer, SystemResources
import asyncio

async def test_system_detection():
    """Test system resource detection"""
    try:
        optimizer = SystemOptimizer()
        resources = await optimizer.optimize()
        
        print(f"🖥️  Sistema detectado:")
        print(f"   CPU: {resources.cpu_cores} núcleos físicos")
        print(f"   Threads: {resources.cpu_threads} hilos lógicos")
        print(f"   RAM: {resources.ram_total_gb:.1f} GB total")
        print(f"   RAM disponible: {resources.ram_available_gb:.1f} GB")
        print(f"   Latencia de red: {resources.network_latency_ms:.0f}ms")
        print(f"   Workers óptimos calculados: {resources.optimal_workers}")
        
        # Validate ranges
        if resources.cpu_cores < 1:
            print("✗ CPU cores inválido")
            return False
        
        if resources.cpu_threads < resources.cpu_cores:
            print("✗ CPU threads menor que cores")
            return False
        
        if resources.ram_total_gb < 1:
            print("✗ RAM total inválida")
            return False
        
        if resources.optimal_workers < 1:
            print("✗ Workers óptimos inválido")
            return False
        
        print("✓ Detección de sistema funciona correctamente")
        return True
        
    except Exception as e:
        print(f"✗ Error detectando sistema: {type(e).__name__}: {e}")
        return False

def test_bandwidth_calculation():
    """Test bandwidth and RUC calculation"""
    try:
        from osiptel_core import ScraperConfig
        
        config = ScraperConfig()
        
        # Default values
        print(f"📊 Configuración de Bandwidth:")
        print(f"   MAX_BANDWIDTH_MB: {config.max_bandwidth_mb:,} MB")
        print(f"   Estimated KB per RUC: {config.estimated_kb_per_ruc} KB")
        
        # Calculate how many RUCs can be processed
        max_rucs = int((config.max_bandwidth_mb * 1024) / config.estimated_kb_per_ruc)
        print(f"   RUCs máximos procesables: {max_rucs:,}")
        
        if max_rucs < 1000:
            print("✗ Cálculo de RUCs parece muy bajo")
            return False
        
        print("✓ Cálculo de Bandwidth funciona correctamente")
        return True
        
    except Exception as e:
        print(f"✗ Error calculando bandwidth: {e}")
        return False

def main():
    print("=" * 80)
    print("TEST DE CONFIGURACIÓN DEL SISTEMA")
    print("=" * 80)
    
    print("\n[Test 1] Detección de recursos del sistema:")
    system_ok = asyncio.run(test_system_detection())
    
    print("\n[Test 2] Cálculo de Bandwidth:")
    bandwidth_ok = test_bandwidth_calculation()
    
    print("\n" + "=" * 80)
    if system_ok and bandwidth_ok:
        print("✓ TODOS LOS TESTS DE CONFIGURACIÓN PASARON")
        return 0
    else:
        print("✗ ALGUNOS TESTS DE CONFIGURACIÓN FALLARON")
        return 1

if __name__ == "__main__":
    sys.exit(main())
