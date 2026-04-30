"""
================================================================================
OSIPTEL SCRAPER - PRODUCTION VERSION 3.0
Part 2: Proxy Manager and Worker Implementation
================================================================================
"""

import asyncio
import random
import time
from typing import Optional, Dict, Any
from contextlib import asynccontextmanager
import logging

from osiptel_core import (
    ScraperConfig, ProxyConfig, TaskStatus, ErrorType,
    RUCResult, PhoneLine, Statistics
)

# Playwright import
from playwright.async_api import async_playwright


# ============================================================================
# PROXY MANAGER
# ============================================================================

class ProxyManager:
    """
    Manages SmartProxy residential proxy connections.
    
    SmartProxy rotation works by session ID - each unique session gets a new IP.
    We generate unique session IDs for each worker and optionally for each request.
    """
    
    def __init__(self, config: ProxyConfig):
        self.config = config
        self._session_counter = 0
        self._lock = asyncio.Lock()
        self.logger = logging.getLogger('osiptel.proxy')
    
    async def get_session_id(self, worker_id: int) -> str:
        """Generate a unique session ID for proxy rotation"""
        async with self._lock:
            self._session_counter += 1
            timestamp = int(time.time() * 1000) % 100000
            random_part = random.randint(10000, 99999)
            return f"w{worker_id}s{self._session_counter}t{timestamp}r{random_part}"
    
    def get_proxy_config_for_playwright(self, session_id: str) -> Dict[str, str]:
        """
        Get proxy configuration for Playwright browser.
        """
        base_username = self.config.username
        username_with_session = f"{base_username}_session-{session_id}"
        
        return {
            "server": f"http://{self.config.host}:{self.config.port}",
            "username": username_with_session,
            "password": self.config.password
        }
    
    def get_proxy_url(self, session_id: str) -> str:
        """Get full proxy URL for logging/debugging"""
        base_username = self.config.username
        username_with_session = f"{base_username}_session-{session_id}"
        return f"http://{username_with_session}@{self.config.host}:{self.config.port}"


# ============================================================================
# BROWSER MANAGER
# ============================================================================

class BrowserManager:
    """
    Manages browser lifecycle with proper error handling and resource cleanup.
    """
    
    def __init__(
        self,
        worker_id: int,
        config: ScraperConfig,
        proxy_manager: ProxyManager
    ):
        self.worker_id = worker_id
        self.config = config
        self.proxy_manager = proxy_manager
        self.logger = logging.getLogger(f'osiptel.browser.{worker_id}')
        
        self._browser = None
        self._playwright = None
        self._playwright_instance = None
        self._current_session_id: Optional[str] = None
        self._pages_opened = 0
        self._max_pages_per_browser = 150
    
    async def _create_browser(self) -> bool:
        """Create a new browser instance with proxy"""
        try:
            # Get new session ID for IP rotation
            self._current_session_id = await self.proxy_manager.get_session_id(self.worker_id)
            proxy_config = self.proxy_manager.get_proxy_config_for_playwright(self._current_session_id)
            
            self.logger.debug(f"Creating browser with session: {self._current_session_id}")
            
            # Start Playwright
            self._playwright_instance = async_playwright()
            self._playwright = await self._playwright_instance.__aenter__()
            
            # Launch Chromium with proxy
            self._browser = await self._playwright.chromium.launch(
                headless=self.config.headless,
                args=[
                    '--disable-blink-features=AutomationControlled',
                    '--disable-dev-shm-usage',
                    '--no-sandbox',
                    '--disable-gpu',
                    '--disable-extensions',
                    '--disable-plugins',
                    '--disable-images',  # Bloquear imágenes para ahorrar bandwidth
                ],
                proxy=proxy_config,
                timeout=120000,  # 2 minutos para iniciar browser
            )
            
            self._pages_opened = 0
            self.logger.debug("Browser created successfully with Chromium")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to create browser: {e}")
            await self._cleanup()
            return False
    
    async def _cleanup(self):
        """Clean up browser resources"""
        if self._browser:
            try:
                await self._browser.close()
            except Exception as e:
                self.logger.debug(f"Browser close error (ignored): {e}")
            finally:
                self._browser = None
        
        if self._playwright_instance:
            try:
                await self._playwright_instance.__aexit__(None, None, None)
            except Exception as e:
                self.logger.debug(f"Playwright cleanup error (ignored): {e}")
            finally:
                self._playwright = None
                self._playwright_instance = None
    
    async def get_browser(self, force_new: bool = False):
        """Get browser instance, creating new one if needed"""
        needs_restart = (
            force_new or
            self._browser is None or
            self._pages_opened >= self._max_pages_per_browser
        )
        
        if needs_restart:
            await self._cleanup()
            if not await self._create_browser():
                raise RuntimeError("Failed to create browser")
        
        return self._browser
    
    async def new_page(self):
        """Create a new page with the current browser"""
        browser = await self.get_browser()
        
        # Crear contexto con configuración optimizada
        context = await browser.new_context(
            viewport={'width': 1366, 'height': 768},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            java_script_enabled=True,
            ignore_https_errors=True,
        )
        
        # Bloquear recursos innecesarios para ahorrar bandwidth
        await context.route("**/*.{png,jpg,jpeg,gif,webp,svg,ico}", lambda route: route.abort())
        await context.route("**/*.{css}", lambda route: route.abort())
        await context.route("**/google-analytics.com/**", lambda route: route.abort())
        await context.route("**/googletagmanager.com/**", lambda route: route.abort())
        
        page = await context.new_page()
        self._pages_opened += 1
        return page, context
    
    async def rotate_ip(self):
        """Force IP rotation by restarting browser with new session"""
        self.logger.debug("Rotating IP...")
        await self._cleanup()
        await self._create_browser()
    
    async def close(self):
        """Close browser and cleanup"""
        await self._cleanup()
        self.logger.debug("Browser closed")


# ============================================================================
# OSIPTEL PAGE SCRAPER
# ============================================================================

class OSIPTELPageScraper:
    """
    Handles the actual scraping logic for OSIPTEL page.
    """
    
    OSIPTEL_URL = "https://checatuslineas.osiptel.gob.pe/"
    
    def __init__(self, config: ScraperConfig):
        self.config = config
        self.logger = logging.getLogger('osiptel.scraper')
    
    async def scrape_ruc(self, page, ruc: str) -> RUCResult:
        """
        Scrape phone lines for a single RUC.
        """
        start_time = time.time()
        
        try:
            # Configurar timeouts más largos para proxy lento
            page.set_default_timeout(120000)  # 2 minutos default
            page.set_default_navigation_timeout(180000)  # 3 minutos navegación
            
            # Navigate to OSIPTEL
            await page.goto(
                self.OSIPTEL_URL,
                timeout=180000,  # 3 minutos
                wait_until='domcontentloaded'  # Más rápido que networkidle
            )
            
            # Esperar a que la página esté lista
            await page.wait_for_load_state('domcontentloaded')
            
            # Wait for form to be ready con timeout extendido
            try:
                await page.wait_for_selector('#IdTipoDoc', timeout=60000, state='visible')
            except:
                # Intentar esperar más tiempo
                await asyncio.sleep(3)
                await page.wait_for_selector('#IdTipoDoc', timeout=60000, state='attached')
            
            # Random human-like delay
            await asyncio.sleep(random.uniform(1.0, 2.0))
            
            # Select document type (RUC = 2)
            await page.select_option('#IdTipoDoc', '2')
            await asyncio.sleep(random.uniform(0.3, 0.6))
            
            # Enter RUC number
            await page.fill('#NumeroDocumento', ruc)
            await asyncio.sleep(random.uniform(0.3, 0.6))
            
            # Click search button
            await page.click('#btnBuscar')
            
            # Wait for results
            await asyncio.sleep(4)
            
            # Try to change page size to get all results
            await self._set_page_size(page)
            
            # Wait for table update
            await asyncio.sleep(3)
            
            # Extract data
            data = await self._extract_table_data(page)
            
            duration = time.time() - start_time
            
            # Build result - process phone lines from table rows
            lines = []
            for row in data:
                # Each row should have: Modalidad, Numero, Operadora (repeating pattern for up to 100 lines)
                # Process the row in groups of 3 columns
                for i in range(0, len(row), 3):
                    if i + 2 < len(row):  # Need at least 3 columns
                        modalidad = row[i].strip() if row[i] else ""
                        numero = row[i+1].strip() if row[i+1] else ""
                        operadora = row[i+2].strip() if row[i+2] else ""
                        
                        # Only add if at least numero is present
                        if numero:
                            lines.append(PhoneLine(
                                modalidad=modalidad,
                                numero=numero,
                                operadora=operadora
                            ))
            
            return RUCResult(
                ruc=ruc,
                status=TaskStatus.SUCCESS,
                lines=lines,
                duration_seconds=duration
            )
            
        except asyncio.TimeoutError:
            return RUCResult(
                ruc=ruc,
                status=TaskStatus.FAILED,
                error_type=ErrorType.TIMEOUT,
                error_message="Timeout waiting for page/selector",
                duration_seconds=time.time() - start_time
            )
            
        except Exception as e:
            error_type = self._classify_error(str(e))
            return RUCResult(
                ruc=ruc,
                status=TaskStatus.FAILED,
                error_type=error_type,
                error_message=str(e)[:500],
                duration_seconds=time.time() - start_time
            )
    
    async def _set_page_size(self, page):
        """Set page size to 100 to get all records"""
        try:
            # Wait for the page size selector to be ready
            await page.wait_for_selector('select[name="GridConsulta_length"]', timeout=10000)
            
            self.logger.debug("Found page size selector, setting to 100...")
            
            # Select 100 records from the dropdown
            await page.select_option('select[name="GridConsulta_length"]', "100")
            
            # Wait for table to reload with new page size
            self.logger.debug("Waiting for table to reload with 100 records...")
            await page.wait_for_timeout(5000)
            
            # Verify that 100 records are now displayed
            count = await page.evaluate('''() => {
                const table = document.getElementById("GridConsulta");
                if (!table) return 0;
                let count = 0;
                for (let i = 1; i < table.rows.length; i++) {
                    const row = table.rows[i];
                    if (row.className && row.className.includes('GridPager')) continue;
                    count++;
                }
                return count;
            }''')
            
            self.logger.debug(f"Table now shows {count} records")
            
        except Exception as e:
            self.logger.debug(f"Could not set page size to 100: {e}")
            pass  # Non-critical, continue with default page size
    
    async def _extract_table_data(self, page) -> list:
        """Extract data from results table - gets all 100 phone lines with modalidad, numero, operadora"""
        return await page.evaluate('''() => {
            const table = document.getElementById("GridConsulta");
            if (!table) return [];
            
            const rows = table.rows;
            const data = [];
            
            // Skip header row (row 0)
            for (let i = 1; i < rows.length; i++) {
                const row = rows[i];
                
                // Skip pager row
                if (row.className && row.className.includes('GridPager')) {
                    continue;
                }
                
                const cells = row.cells;
                if (!cells || cells.length < 3) continue;
                
                // Extract all cells from this row
                const rowData = [];
                for (let j = 0; j < cells.length; j++) {
                    const cellText = cells[j].innerText ? cells[j].innerText.trim() : '';
                    rowData.push(cellText);
                }
                
                // Only add if first column has data (Modalidad)
                if (rowData.length >= 1 && rowData[0] && rowData[0] !== '') {
                    data.push(rowData);
                }
            }
            
            return data;
        }''')

    
    def _classify_error(self, error_message: str) -> ErrorType:
        """Classify error based on message"""
        error_lower = error_message.lower()
        
        if 'timeout' in error_lower:
            return ErrorType.TIMEOUT
        elif 'proxy' in error_lower or 'connect' in error_lower or 'econnrefused' in error_lower:
            return ErrorType.PROXY_ERROR
        elif 'selector' in error_lower or 'element' in error_lower or 'waiting for' in error_lower:
            return ErrorType.SELECTOR_NOT_FOUND
        elif 'navigation' in error_lower or 'net::' in error_lower or 'err_' in error_lower:
            return ErrorType.PAGE_LOAD_ERROR
        elif 'crash' in error_lower or 'target closed' in error_lower:
            return ErrorType.BROWSER_CRASH
        elif '429' in error_lower or 'rate' in error_lower or 'banned' in error_lower:
            return ErrorType.RATE_LIMITED
        else:
            return ErrorType.UNKNOWN


# ============================================================================
# WORKER
# ============================================================================

class Worker:
    """
    Individual worker that processes RUCs from a queue.
    """
    
    def __init__(
        self,
        worker_id: int,
        config: ScraperConfig,
        proxy_manager: ProxyManager,
        ruc_queue: asyncio.Queue,
        result_callback,
        error_callback=None
    ):
        self.worker_id = worker_id
        self.config = config
        self.proxy_manager = proxy_manager
        self.ruc_queue = ruc_queue
        self.result_callback = result_callback
        self.error_callback = error_callback
        
        self.logger = logging.getLogger(f'osiptel.worker.{worker_id}')
        self.browser_manager = BrowserManager(worker_id, config, proxy_manager)
        self.page_scraper = OSIPTELPageScraper(config)
        
        self._running = True
        self._processed_count = 0
        self._consecutive_errors = 0
    
    async def stop(self):
        """Signal worker to stop"""
        self._running = False
    
    async def run(self):
        """Main worker loop"""
        self.logger.info(f"Worker {self.worker_id} started")
        
        try:
            while self._running:
                try:
                    ruc = await asyncio.wait_for(
                        self.ruc_queue.get(),
                        timeout=30.0
                    )
                except asyncio.TimeoutError:
                    if self.ruc_queue.empty():
                        break
                    continue
                
                if ruc is None:
                    self.ruc_queue.task_done()
                    break
                
                result = await self._process_ruc_with_retries(ruc)
                
                await self.result_callback(result)
                
                self._processed_count += 1
                self.ruc_queue.task_done()
                
                # Delay entre requests
                delay = random.uniform(
                    self.config.min_delay_between_requests,
                    self.config.max_delay_between_requests
                )
                await asyncio.sleep(delay)
                
        except asyncio.CancelledError:
            self.logger.info(f"Worker {self.worker_id} cancelled")
        except Exception as e:
            self.logger.error(f"Worker {self.worker_id} crashed: {e}")
        finally:
            await self.browser_manager.close()
            self.logger.info(f"Worker {self.worker_id} stopped. Processed: {self._processed_count}")
    
    async def _process_ruc_with_retries(self, ruc: str) -> RUCResult:
        """Process a RUC with retry logic"""
        last_result = None
        
        for attempt in range(1, self.config.max_retries + 1):
            page = None
            context = None
            
            try:
                # Get page
                page, context = await self.browser_manager.new_page()
                self._consecutive_errors = 0
                
                # Scrape
                result = await self.page_scraper.scrape_ruc(page, ruc)
                result.attempts = attempt
                
                if result.success:
                    if result.line_count > 0:
                        self.logger.info(f"✓ RUC {ruc}: {result.line_count} líneas")
                    else:
                        self.logger.info(f"✓ RUC {ruc}: Sin líneas registradas")
                    return result
                
                last_result = result
                
            except Exception as e:
                self._consecutive_errors += 1
                error_msg = str(e)
                
                if 'closed' in error_msg.lower() or 'target' in error_msg.lower():
                    error_type = ErrorType.BROWSER_CRASH
                elif 'timeout' in error_msg.lower():
                    error_type = ErrorType.TIMEOUT
                else:
                    error_type = ErrorType.UNKNOWN
                    
                last_result = RUCResult(
                    ruc=ruc,
                    status=TaskStatus.FAILED,
                    error_type=error_type,
                    error_message=error_msg[:500],
                    attempts=attempt
                )
            finally:
                # Cerrar página y contexto
                if page:
                    try:
                        await page.close()
                    except:
                        pass
                if context:
                    try:
                        await context.close()
                    except:
                        pass
            
            # Prepare for retry
            if attempt < self.config.max_retries:
                delay = min(
                    self.config.retry_base_delay * (self.config.retry_multiplier ** (attempt - 1)),
                    self.config.retry_max_delay
                )
                delay += random.uniform(0, delay * 0.3)
                
                self.logger.warning(
                    f"⟳ RUC {ruc}: Reintento {attempt + 1}/{self.config.max_retries} "
                    f"en {delay:.1f}s - {last_result.error_type.value if last_result.error_type else 'error'}"
                )
                
                await asyncio.sleep(delay)
                
                # Rotate IP for retry
                await self.browser_manager.rotate_ip()
        
        self.logger.error(f"✗ RUC {ruc}: Falló después de {self.config.max_retries} intentos")
        last_result.attempts = self.config.max_retries
        return last_result