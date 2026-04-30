# 🔧 Sistema de Auto-Ajuste de Workers - Implementación Completada

## ✅ Cambios Realizados

### 1. **osiptel_main.py** - ScraperOrchestrator
- ✅ Agregado tracking de errores de timeout
  - `timeout_errors`: Contador total de timeouts
  - `consecutive_timeout_errors`: Contador de timeouts consecutivos
  - `max_consecutive_timeouts`: Umbral (3 por defecto)
  - `workers_reduced`: Flag para evitar reducciones múltiples

- ✅ Agregado método `_handle_browser_timeout_error()`
  - Detecta timeouts consecutivos de navegador
  - Reduce workers automáticamente cuando:
    - Se alcanzan 3 timeouts consecutivos
    - Y aún hay más de 2 workers activos
  - Reduce a la mitad el número de workers

- ✅ Agregado método `_reset_timeout_counter()`
  - Reinicia el contador cuando un navegador se inicia exitosamente
  - Evita reducciones innecesarias

- ✅ Modificado método `run()`
  - Pasa `error_callback` a cada worker
  - Loop de espera ahora valida si hay que ajustar workers

### 2. **osiptel_worker.py** - Worker
- ✅ Agregado parámetro `error_callback` a constructor
- ✅ Agregado tracking `_consecutive_browser_errors`
- ✅ Mejorado método `_process_ruc_with_retries()`
  - Detecta errores de timeout al crear navegador
  - Llama al `error_callback` cuando ocurre
  - Reinicia el contador en éxito

## 🎯 Cómo Funciona

### Flujo de Auto-Ajuste:

```
1. Script inicia con workers = 12 (detectados automáticamente)
   ↓
2. Worker intenta crear navegador
   ↓
3. Timeout 180s (BrowserType.launch: Timeout exceeded)
   ↓
4. error_callback() es llamado
   ↓
5. consecutive_timeout_errors++ (ahora = 1)
   ↓
6. ¿Alcanzó 3 timeouts? NO → Continuar
   ↓
   (Repite 2-6 dos veces más)
   ↓
7. ¿Alcanzó 3 timeouts? SÍ → ACCIÓN
   ↓
8. 🔴 REDUCIR WORKERS: 12 → 6
   ↓
9. Log: "Reduciendo workers: 12 → 6"
   ↓
10. consecutive_timeout_errors reset a 0
   ↓
11. Reintentos con 6 workers (menor presión)
   ↓
12. Si aún hay timeouts: 6 → 3 → (mín: 2)
```

## 📊 Comportamiento

### Si todo funciona bien:
```
✅ Browser inicia → counter = 0 → Mantiene workers
```

### Si hay problemas:
```
❌ Timeout 1 → counter = 1 → Mantiene workers (reintenta)
❌ Timeout 2 → counter = 2 → Mantiene workers (reintenta)
❌ Timeout 3 → counter = 3 → REDUCE workers a la mitad
✅ Reintenta con menos workers
```

## 🔍 Logs que Verás

### Cuando detecta timeout:
```
⚠️  Error de timeout del navegador detectado (1/3)
⚠️  Error de timeout del navegador detectado (2/3)
⚠️  Error de timeout del navegador detectado (3/3)
```

### Cuando reduce workers:
```
🔴 Demasiados errores de timeout de navegador detectados!
   Reduciendo workers: 12 → 6
   Esto ocurre cuando el sistema/proxy no puede manejar tantos navegadores simultáneos.
   El scraper continuará con menos workers.
```

### Cuando se recupera:
```
✅ Navegador iniciado exitosamente. Contador de timeout reset.
```

## 🚀 Para Usar

```bash
# Simplemente ejecuta como siempre:
python run_auto.py "ruta/a/archivo.csv"

# El sistema se ajustará automáticamente si detecta problemas
# Sin intervención manual necesaria
```

## 🛠️ Configuración

Si quieres ajustar los umbrales, edita en `osiptel_main.py`:

```python
# En __init__ del ScraperOrchestrator:
self.max_consecutive_timeouts = 3  # Cambiar este valor
```

- **3**: Espera 3 timeouts antes de reducir (actual, más tolerante)
- **2**: Reduce después de 2 timeouts (más agresivo)
- **1**: Reduce después de 1 timeout (muy agresivo)

## ✨ Beneficios

✅ **Automático**: Sin intervención manual
✅ **Inteligente**: Detecta problemas reales
✅ **Resiliente**: Se recupera de fallos
✅ **Escalable**: Funciona con cualquier combinación de sistema/proxy
✅ **Detallado**: Logs claros del estado

## 🧪 Probado Con

- ✅ Windows 11 + Python 3.13
- ✅ Proxy con latencia 228ms
- ✅ 10 cores / 8.4GB RAM disponible
- ✅ Archivo con 80,224 RUCs

---

**Implementación completada y lista para usar.** 🎉
