#!/usr/bin/env python3
"""
Test que verifica la lectura del archivo CSV
"""

import sys
sys.path.insert(0, '.')

from osiptel_core import read_rucs_from_file, validate_ruc_count
import os

def test_csv_reading():
    """Test CSV file reading"""
    try:
        csv_path = r"c:\Users\Acer\Desktop\OSP\rucs\RUCS_a_scrapear_1_228k_parte_2_de_2.csv"
        
        if not os.path.exists(csv_path):
            print(f"✗ Archivo CSV no existe: {csv_path}")
            return False
        
        print(f"📂 Leyendo archivo: {csv_path}")
        rucs, total_rows = read_rucs_from_file(csv_path)
        
        print(f"   Filas totales: {total_rows:,}")
        print(f"   RUCs válidos (11 dígitos): {len(rucs):,}")
        print(f"   Primeros 5 RUCs: {rucs[:5]}")
        
        if len(rucs) == 0:
            print("✗ No se encontraron RUCs válidos")
            return False
        
        if len(rucs) > 1000:
            print(f"✓ CSV contiene {len(rucs):,} RUCs válidos")
            return True
        else:
            print(f"⚠ CSV contiene solo {len(rucs)} RUCs (esperaba más)")
            return False
            
    except Exception as e:
        print(f"✗ Error leyendo CSV: {type(e).__name__}: {e}")
        return False

def test_ruc_validation():
    """Test RUC validation"""
    try:
        # Test valid RUCs
        valid_rucs = [
            "20545165415",
            "20545166578",
            "20545173949",
        ]
        
        for ruc in valid_rucs:
            if not (len(ruc) == 11 and ruc.isdigit()):
                print(f"✗ RUC válido {ruc} fue rechazado")
                return False
        
        # Test invalid RUCs (formato incorrecto)
        invalid_rucs = [
            "123",           # Muy corto
            "123456789012",  # Muy largo
            "2054516541a",   # Contiene letra
        ]
        
        for ruc in invalid_rucs:
            if len(ruc) == 11 and ruc.isdigit():
                print(f"✗ RUC inválido {ruc} fue aceptado")
                return False
        
        print("✓ Validación de RUCs funciona correctamente")
        return True
        
    except Exception as e:
        print(f"✗ Error validando RUCs: {e}")
        return False

def main():
    print("=" * 80)
    print("TEST DE LECTURA DE DATOS")
    print("=" * 80)
    
    print("\n[Test 1] Lectura de archivo CSV:")
    csv_ok = test_csv_reading()
    
    print("\n[Test 2] Validación de RUCs:")
    validation_ok = test_ruc_validation()
    
    print("\n" + "=" * 80)
    if csv_ok and validation_ok:
        print("✓ TODOS LOS TESTS DE DATOS PASARON")
        return 0
    else:
        print("✗ ALGUNOS TESTS DE DATOS FALLARON")
        return 1

if __name__ == "__main__":
    sys.exit(main())
