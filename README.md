# OSIPTEL Scraper v6.0 - Máxima Velocidad Auto-Optimizado

Scraper para extraer líneas telefónicas de OSIPTEL por RUC con **auto-detección de recursos** y **configuración automática**.

## 🚀 Inicio Rápido (Una sola línea)

### Windows:
```batch
start.bat rucs/RUCS_a_scrapear_1_228k.csv
```

### Linux/Mac:
```bash
chmod +x start.sh
./start.sh rucs/RUCS_a_scrapear_1_228k.csv
```

**¡Eso es todo!** El script automáticamente:
1. ✅ Crea el entorno virtual
2. ✅ Instala todas las dependencias
3. ✅ Descarga el browser Camoufox
4. ✅ Detecta los recursos de tu PC (CPU, RAM, red)
5. ✅ Calcula la cantidad óptima de workers
6. ✅ Inicia el scraping sin pedir confirmación
7. ✅ Elimina los RUCs procesados del archivo original
8. ✅ Genera reportes detallados

---

## 📋 Requisitos

- **Python 3.10+** (recomendado 3.12)
- **Windows 10/11** o **Linux/Mac**

---

## 🔧 Instalación Manual (Alternativa)

```bash
# 1. Crear entorno virtual
python -m venv venv

# 2. Activar entorno
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Descargar browser Camoufox
python -m camoufox fetch

# 5. Ejecutar (100% automático)
python run_auto.py rucs/RUCS_a_scrapear_1_228k.csv
```

---

## 📊 Opciones de Ejecución

### Modo 100% Automático (Recomendado)
```bash
python run_auto.py rucs/RUCS_a_scrapear.csv
```

### Con bandwidth personalizado (en MB)
```bash
python run_auto.py rucs/RUCS_a_scrapear.csv --bandwidth 5000
```

### Modo interactivo (pide confirmación)
```bash
python run_fast.py rucs/RUCS_a_scrapear.csv
```

---

## ⚡ Auto-Optimización

El scraper detecta automáticamente:

| Recurso | Uso |
|---------|-----|
| **CPU** | Núcleos físicos → calcula workers óptimos |
| **RAM** | Memoria disponible → limita workers |
| **Red** | Latencia al proxy → ajusta delays |

Ejemplo:
```
⚡ CONFIGURACIÓN ÓPTIMA:
   Workers paralelos:  12
   Delay min-max:      1.0s - 2.0s
   Páginas/browser:    200
```

---

## 📁 Archivos de Salida

En `osiptel_output/`:
- `resultados.csv` - Líneas encontradas
- `save/*.csv` - Archivos parciales
- `performance_report.json` - Reporte detallado

---

## 🔄 Reanudación Automática

Si se interrumpe, los RUCs procesados se eliminan del CSV.
Al volver a ejecutar, continúa donde quedó.

---

## 📊 Número de RUCs para 10 GB

### 2. Configurar Credenciales

Edita `config.py`:

```python
PROXY_USERNAME = "tu_usuario_smartproxy"  # ej: "spXXXXXXXX"
PROXY_PASSWORD = "tu_contraseña_smartproxy"
USE_PERU_IPS = False  # True si tienes acceso a IPs de Perú
```

### 3. Probar Conexión

```bash
python test_proxy.py
```

### 4. Ejecutar Scraper

```bash
python run_scraper.py mi_archivo_rucs.csv
```

---

## 📁 Estructura del Proyecto

```
osiptel_production/
├── config.py              # ⚙️ Configuración (EDITAR PRIMERO)
├── run_scraper.py         # 🚀 Script principal de ejecución
├── test_proxy.py          # 🔧 Test de conexión proxy
├── osiptel_core.py        # 📦 Clases y utilidades base
├── osiptel_worker.py      # 👷 Workers y proxy manager
├── osiptel_main.py        # 🎯 Orquestador principal
├── requirements.txt       # 📋 Dependencias
└── README.md              # 📖 Este archivo
```

---

## 📂 Formato del Archivo de RUCs

El archivo debe ser Excel (.xlsx, .xls) o CSV con los RUCs en la **primera columna**:

```csv
RUC
20100047218
20100130204
20293847560
```

Los RUCs deben tener exactamente **11 dígitos**.

---

## 📤 Archivos de Salida

Todos los archivos se guardan en `osiptel_output/`:

| Archivo | Descripción |
|---------|-------------|
| `resultados.csv` | Datos extraídos (RUC, líneas telefónicas) |
| `progress.json` | Progreso para reanudar |
| `failed_rucs.csv` | RUCs que fallaron |
| `statistics.json` | Estadísticas detalladas |
| `scraper.log` | Log completo de ejecución |

### Formato de Resultados

```csv
RUC,Modalidad_1,Numero_Telefonico_1,Empresa_Operadora_1,Modalidad_2,...
20100047218,MOVIL,987654321,MOVISTAR,FIJO,014567890,CLARO
20100130204,MOVIL,912345678,ENTEL,,,,
```

---

## ⚙️ Configuración Avanzada

### Ajustes en `config.py`:

```python
# Número de workers paralelos (10-15 recomendado)
MAX_WORKERS = 12

# Límite de bandwidth (MB)
MAX_BANDWIDTH_MB = 9700  # Dejar 300MB de buffer para 10GB

# Delays entre requests (segundos)
MIN_DELAY = 1.5
MAX_DELAY = 4.0

# Reintentos por RUC
MAX_RETRIES = 3

# Bloquear imágenes (IMPORTANTE: ahorra ~40% bandwidth)
BLOCK_IMAGES = True
```

### Impacto de Workers:

| Workers | Velocidad | RAM | Riesgo de Ban |
|---------|-----------|-----|---------------|
| 8 | ~400/hora | ~1.6 GB | Muy bajo |
| 12 | ~600/hora | ~2.4 GB | Bajo |
| 15 | ~750/hora | ~3 GB | Moderado |
| 20 | ~900/hora | ~4 GB | Alto |

---

## 🔄 Reanudar Scraping Interrumpido

El scraper guarda progreso automáticamente cada 25 RUCs.

Si se interrumpe (CTRL+C, error, etc.):

1. Ejecuta el mismo comando de nuevo
2. El scraper detectará el progreso y continuará automáticamente

```bash
# Primera ejecución (interrumpida)
python run_scraper.py rucs.csv
# ^C interrumpido en RUC 5000

# Reanudar
python run_scraper.py rucs.csv
# Continúa desde RUC 5001
```

---

## 🔧 Solución de Problemas

### "camoufox not installed"
```bash
pip install camoufox
python -m camoufox fetch
```

### "Proxy connection failed"
1. Verifica credenciales en `config.py`
2. Ejecuta `python test_proxy.py`
3. Verifica tu plan en dashboard.smartproxy.com

### "Timeout errors"
Aumenta los timeouts en `osiptel_core.py`:
```python
page_timeout: int = 60000  # 60 segundos
selector_timeout: int = 30000  # 30 segundos
```

### Muchos RUCs fallan
1. Reduce workers a 8
2. Aumenta delays:
   ```python
   MIN_DELAY = 3.0
   MAX_DELAY = 6.0
   ```
3. Verifica que los RUCs sean válidos (11 dígitos)

### El scraper se detiene sin terminar
- Verifica el log en `osiptel_output/scraper.log`
- Probablemente alcanzaste el límite de bandwidth
- Ejecuta de nuevo para reanudar

---

## 📊 Estimación de Tiempo

Con 12 workers y configuración por defecto:

| RUCs | Tiempo estimado |
|------|-----------------|
| 1,000 | ~1.5 horas |
| 5,000 | ~8 horas |
| 10,000 | ~16 horas |
| 15,000 | ~24 horas |

---

## 🛡️ Buenas Prácticas

1. **Siempre prueba primero** con `test_proxy.py`
2. **Empieza con pocos RUCs** (100-500) para verificar
3. **Monitorea el bandwidth** en el dashboard de SmartProxy
4. **No excedas 15 workers** para evitar baneos
5. **Mantén `BLOCK_IMAGES = True`** para ahorrar bandwidth
6. **Guarda backups** de `progress.json` periódicamente

---

## 📈 Escalamiento Futuro

Para procesar más de 15,000 RUCs:

| Plan SmartProxy | GB | RUCs aproximados |
|-----------------|-----|------------------|
| Starter (10GB) | 10 | 15,000 |
| Regular (25GB) | 25 | 40,000 |
| Advanced (50GB) | 50 | 80,000 |
| Premium (100GB) | 100 | 160,000 |

Para 500,000 RUCs necesitarías aproximadamente 300-350 GB.

---

## 📞 Credenciales SmartProxy

Dónde encontrar tus credenciales:

1. Ve a [dashboard.smartproxy.com](https://dashboard.smartproxy.com)
2. Menu: `Residential Proxies` → `Proxy Setup`
3. Sección `Authentication`:
   - **Username**: `spXXXXXXXX` o similar
   - **Password**: Contraseña alfanumérica

### Puertos disponibles:

| Puerto | Descripción |
|--------|-------------|
| 10001 | Rotativo global (recomendado) |
| 10000 | Sticky session (misma IP) |
| 40001 | Rotativo IPs de Perú |

---

*Versión 3.0 - Production Ready*
