@echo off
REM ============================================================================
REM OSIPTEL SCRAPER v6.0 - INSTALACIÓN Y EJECUCIÓN AUTOMÁTICA
REM ============================================================================
REM Este script:
REM   1. Crea el entorno virtual (si no existe)
REM   2. Instala todas las dependencias
REM   3. Descarga Camoufox browser
REM   4. Ejecuta el scraper automáticamente
REM
REM Uso:
REM   start.bat rucs/RUCS_a_scrapear.csv
REM   start.bat rucs/RUCS_a_scrapear.csv 5000
REM ============================================================================

echo.
echo ============================================================================
echo        OSIPTEL SCRAPER v6.0 - INSTALACION Y EJECUCION AUTOMATICA
echo ============================================================================
echo.

REM Verificar que se pasó el archivo
if "%~1"=="" (
    echo [ERROR] Debes especificar el archivo CSV con los RUCs
    echo.
    echo Uso:
    echo   start.bat rucs/RUCS_a_scrapear.csv
    echo   start.bat rucs/RUCS_a_scrapear.csv 5000
    echo.
    pause
    exit /b 1
)

set CSV_FILE=%~1
set BANDWIDTH=10000
if not "%~2"=="" set BANDWIDTH=%~2

REM Verificar que el archivo existe
if not exist "%CSV_FILE%" (
    echo [ERROR] Archivo no encontrado: %CSV_FILE%
    pause
    exit /b 1
)

echo [INFO] Archivo CSV: %CSV_FILE%
echo [INFO] Bandwidth: %BANDWIDTH% MB
echo.

REM Crear entorno virtual si no existe
if not exist "venv" (
    echo [PASO 1/4] Creando entorno virtual...
    python -m venv venv
    if errorlevel 1 (
        echo [ERROR] No se pudo crear el entorno virtual
        echo         Asegurate de tener Python 3.10+ instalado
        pause
        exit /b 1
    )
    echo [OK] Entorno virtual creado
) else (
    echo [PASO 1/4] Entorno virtual ya existe
)

REM Activar entorno virtual
echo [PASO 2/4] Activando entorno virtual...
call venv\Scripts\activate.bat

REM Instalar dependencias
echo [PASO 3/4] Instalando dependencias...
pip install -r requirements.txt --quiet
if errorlevel 1 (
    echo [ERROR] Error instalando dependencias
    pause
    exit /b 1
)
echo [OK] Dependencias instaladas

REM Descargar Camoufox browser si es necesario
echo [PASO 4/4] Verificando Camoufox browser...
python -m camoufox fetch
echo [OK] Camoufox listo

echo.
echo ============================================================================
echo                    INICIANDO SCRAPER AUTOMATICO
echo ============================================================================
echo.

REM Ejecutar el scraper automático
python run_auto.py "%CSV_FILE%" --bandwidth %BANDWIDTH%

echo.
echo ============================================================================
echo                         SCRAPING FINALIZADO
echo ============================================================================
pause
