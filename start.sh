#!/bin/bash
# ============================================================================
# OSIPTEL SCRAPER v6.0 - INSTALACIÓN Y EJECUCIÓN AUTOMÁTICA (Linux/Mac)
# ============================================================================
# Este script:
#   1. Crea el entorno virtual (si no existe)
#   2. Instala todas las dependencias
#   3. Descarga Camoufox browser
#   4. Ejecuta el scraper automáticamente
#
# Uso:
#   ./start.sh rucs/RUCS_a_scrapear.csv
#   ./start.sh rucs/RUCS_a_scrapear.csv 5000
# ============================================================================

echo ""
echo "============================================================================"
echo "       OSIPTEL SCRAPER v6.0 - INSTALACION Y EJECUCION AUTOMATICA"
echo "============================================================================"
echo ""

# Verificar que se pasó el archivo
if [ -z "$1" ]; then
    echo "[ERROR] Debes especificar el archivo CSV con los RUCs"
    echo ""
    echo "Uso:"
    echo "  ./start.sh rucs/RUCS_a_scrapear.csv"
    echo "  ./start.sh rucs/RUCS_a_scrapear.csv 5000"
    echo ""
    exit 1
fi

CSV_FILE="$1"
BANDWIDTH="${2:-10000}"

# Verificar que el archivo existe
if [ ! -f "$CSV_FILE" ]; then
    echo "[ERROR] Archivo no encontrado: $CSV_FILE"
    exit 1
fi

echo "[INFO] Archivo CSV: $CSV_FILE"
echo "[INFO] Bandwidth: $BANDWIDTH MB"
echo ""

# Crear entorno virtual si no existe
if [ ! -d "venv" ]; then
    echo "[PASO 1/4] Creando entorno virtual..."
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "[ERROR] No se pudo crear el entorno virtual"
        echo "        Asegurate de tener Python 3.10+ instalado"
        exit 1
    fi
    echo "[OK] Entorno virtual creado"
else
    echo "[PASO 1/4] Entorno virtual ya existe"
fi

# Activar entorno virtual
echo "[PASO 2/4] Activando entorno virtual..."
source venv/bin/activate

# Instalar dependencias
echo "[PASO 3/4] Instalando dependencias..."
pip install -r requirements.txt --quiet
if [ $? -ne 0 ]; then
    echo "[ERROR] Error instalando dependencias"
    exit 1
fi
echo "[OK] Dependencias instaladas"

# Descargar Camoufox browser si es necesario
echo "[PASO 4/4] Verificando Camoufox browser..."
python -m camoufox fetch
echo "[OK] Camoufox listo"

echo ""
echo "============================================================================"
echo "                   INICIANDO SCRAPER AUTOMATICO"
echo "============================================================================"
echo ""

# Ejecutar el scraper automático
python run_auto.py "$CSV_FILE" --bandwidth "$BANDWIDTH"

echo ""
echo "============================================================================"
echo "                        SCRAPING FINALIZADO"
echo "============================================================================"
