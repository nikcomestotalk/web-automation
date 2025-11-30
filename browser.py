"""
Browser context setup and management for web automation
"""
import asyncio
from typing import Dict, Optional
from urllib.parse import urlparse
from playwright.async_api import async_playwright
from utils import normalize_cookie_domain, read_cookie_header_from_file


class BrowserManager:
    """Manages browser context, cookies, headers, and routing"""
    
    def __init__(self, videos_dir: str):
        self.videos_dir = videos_dir
    
    async def reset_cookies_from_config(self, context, cookie_header: str, cookie_domain: str, silent: bool = False):
        """Reset cookies by clearing all and re-applying from config"""
        if not cookie_header:
            return
        
        try:
            # Clear all existing cookies first
            await context.clear_cookies()
            
            # Parse and set cookies from config
            cookie_pairs = cookie_header.split('; ')
            cookies_to_set = []
            
            for pair in cookie_pairs:
                if '=' in pair:
                    name, value = pair.split('=', 1)
                    cookie_dict = {
                        'name': name.strip(),
                        'value': value.strip(),
                        'domain': cookie_domain,  # Use normalized cookie domain (e.g., .example.com)
                        'path': '/',
                        'secure': True,
                        'httpOnly': False,
                        'sameSite': 'Lax'
                    }
                    cookies_to_set.append(cookie_dict)
            
            if cookies_to_set:
                await context.add_cookies(cookies_to_set)
                if not silent:
                    print(f"      🔄 Reset cookies: cleared and re-applied {len(cookies_to_set)} cookies from config")
        except Exception as e:
            if not silent:
                print(f"      ⚠️  Warning: Could not reset cookies: {e}")
    
    def get_mobile_device_config(self, device_name: str) -> Optional[Dict]:
        """Get mobile device configuration for common devices"""
        devices = {
            "iPhone 13": {
                'viewport': {'width': 390, 'height': 844},
                'user_agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 15_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.0 Mobile/15E148 Safari/604.1',
                'device_scale_factor': 3,
                'is_mobile': True,
                'has_touch': True
            },
            "iPhone 13 Pro": {
                'viewport': {'width': 390, 'height': 844},
                'user_agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 15_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.0 Mobile/15E148 Safari/604.1',
                'device_scale_factor': 3,
                'is_mobile': True,
                'has_touch': True
            },
            "iPhone 12": {
                'viewport': {'width': 390, 'height': 844},
                'user_agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 14_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.0 Mobile/15E148 Safari/604.1',
                'device_scale_factor': 3,
                'is_mobile': True,
                'has_touch': True
            },
            "iPhone SE": {
                'viewport': {'width': 375, 'height': 667},
                'user_agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 14_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.0 Mobile/15E148 Safari/604.1',
                'device_scale_factor': 2,
                'is_mobile': True,
                'has_touch': True
            },
            "Galaxy S21": {
                'viewport': {'width': 360, 'height': 800},
                'user_agent': 'Mozilla/5.0 (Linux; Android 11; SM-G991B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.120 Mobile Safari/537.36',
                'device_scale_factor': 3,
                'is_mobile': True,
                'has_touch': True
            },
            "Galaxy S20": {
                'viewport': {'width': 360, 'height': 800},
                'user_agent': 'Mozilla/5.0 (Linux; Android 10; SM-G981B) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.120 Mobile Safari/537.36',
                'device_scale_factor': 3,
                'is_mobile': True,
                'has_touch': True
            },
            "iPad Pro": {
                'viewport': {'width': 1024, 'height': 1366},
                'user_agent': 'Mozilla/5.0 (iPad; CPU OS 15_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.0 Mobile/15E148 Safari/604.1',
                'device_scale_factor': 2,
                'is_mobile': False,
                'has_touch': True
            },
            "iPad": {
                'viewport': {'width': 768, 'height': 1024},
                'user_agent': 'Mozilla/5.0 (iPad; CPU OS 14_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.0 Mobile/15E148 Safari/604.1',
                'device_scale_factor': 2,
                'is_mobile': False,
                'has_touch': True
            }
        }
        return devices.get(device_name)
    
    def create_context_options(self, test, cookie_header: Optional[str], user_agent: Optional[str], 
                              extra_headers: Dict) -> Dict:
        """Create browser context options with video recording and headers"""
        # Default desktop viewport
        viewport = {'width': 1920, 'height': 1080}
        video_size = {'width': 1920, 'height': 1080}
        mobile_config = None
        
        # Check for device emulation
        if test.device:
            mobile_config = self.get_mobile_device_config(test.device)
            if mobile_config:
                viewport = mobile_config['viewport']
                video_size = mobile_config['viewport']
                print(f"  📱 Using device emulation: {test.device} ({viewport['width']}x{viewport['height']})")
            else:
                print(f"  ⚠️  Unknown device '{test.device}', using desktop viewport. Supported: iPhone 13, iPhone 12, iPhone SE, Galaxy S21, Galaxy S20, iPad Pro, iPad")
        
        # Check for custom viewport
        elif test.viewport:
            viewport = test.viewport
            video_size = test.viewport
            print(f"  📱 Using custom viewport: {viewport['width']}x{viewport['height']}")
        
        context_options = {
            'viewport': viewport,
            'accept_downloads': True,
            'record_video_dir': self.videos_dir,
            'record_video_size': video_size
        }
        
        # Apply mobile device options if using device emulation
        if mobile_config:
            context_options['device_scale_factor'] = mobile_config.get('device_scale_factor', 1)
            context_options['is_mobile'] = mobile_config.get('is_mobile', False)
            context_options['has_touch'] = mobile_config.get('has_touch', False)
            # Use mobile user agent if not overridden in headers
            if not user_agent:
                context_options['user_agent'] = mobile_config['user_agent']
                print(f"  📱 Set mobile User-Agent: {mobile_config['user_agent'][:60]}...")
        
        print(f"  🎥 Video recording enabled - videos will be saved to {self.videos_dir}")
        
        # Apply headers if any exist
        if extra_headers:
            context_options['extra_http_headers'] = extra_headers
            header_names = ', '.join(extra_headers.keys())
            print(f"  ✅ Set {len(extra_headers)} HTTP headers: {header_names}")
        
        # Set User-Agent properly via user_agent parameter (overrides mobile user agent if specified)
        if user_agent:
            context_options['user_agent'] = user_agent
            print(f"  ✅ Set User-Agent: {user_agent[:60]}...")
        
        return context_options
    
    def setup_permissions(self, context):
        """Set up automatic permission granting"""
        async def handle_permission(permission):
            """Automatically grant all permission requests"""
            await permission.grant()
        
        context.on("permission", handle_permission)
        print(f"  ✅ Auto-grant permissions enabled (geolocation, notifications, camera, microphone, etc.)")
    
    def setup_route_interception(self, context, extra_headers: Dict, cookie_header: Optional[str]):
        """Set up route interception to ensure headers are added to ALL requests including AJAX"""
        route_headers = extra_headers.copy() if extra_headers else {}
        route_cookie_header = cookie_header  # Capture cookie header from config
        
        async def handle_route(route):
            """Intercept and modify all requests to include our headers"""
            request = route.request
            headers = dict(request.headers)
            resource_type = request.resource_type
            url = request.url.lower()
            
            # IMPORTANT: Clear any existing Cookie header first, then append cookie from config
            if 'Cookie' in headers:
                del headers['Cookie']
            if 'cookie' in headers:
                del headers['cookie']
            
            # Now append cookie from config.json
            if route_cookie_header:
                headers['Cookie'] = route_cookie_header
            
            # CRITICAL: Detect AJAX requests using multiple methods BEFORE merging config headers
            # This ensures AJAX requests ALWAYS get JSON format, not XML
            is_ajax = (
                resource_type in ('xhr', 'fetch') or  # Primary detection via Playwright
                'xmlhttprequest' in headers.get('x-requested-with', '').lower() or  # Common AJAX header
                '/api/' in url or  # API endpoints typically return JSON
                '/ajax/' in url or  # Explicit AJAX endpoints
                url.endswith('.json') or  # JSON file requests
                'application/json' in headers.get('content-type', '').lower()  # POST/PUT requests with JSON body
            )
            
            if is_ajax:
                # For AJAX requests, ALWAYS use JSON format - override everything (including XML from config)
                headers['Accept'] = 'application/json, text/plain, */*'
                # Also ensure X-Requested-With header is set for proper AJAX identification
                if 'x-requested-with' not in headers:
                    headers['X-Requested-With'] = 'XMLHttpRequest'
            else:
                # For non-AJAX requests (page navigation), use Accept header from config if available
                # But only if it's a document request - don't override for images, scripts, etc.
                if resource_type == 'document':
                    accept_from_config = route_headers.get('Accept') or route_headers.get('accept')
                    if accept_from_config:
                        headers['Accept'] = accept_from_config
            
            # Merge all our custom headers from config (skip Cookie and Accept since we already set them above)
            for key, value in route_headers.items():
                # Skip Cookie - we already set it from route_cookie_header above
                if key.lower() == 'cookie':
                    continue
                
                # Skip Accept - we already set it based on resource type above
                if key.lower() == 'accept':
                    continue
                
                # For sec-fetch-* headers, adjust based on request type
                if key.startswith('sec-fetch-'):
                    if resource_type == 'document':
                        # For page navigation, use the exact values from config
                        headers[key] = value
                    elif resource_type in ('xhr', 'fetch'):
                        # For AJAX/fetch requests, adjust sec-fetch headers appropriately
                        if key == 'sec-fetch-dest':
                            headers['sec-fetch-dest'] = 'empty'
                        elif key == 'sec-fetch-mode':
                            headers['sec-fetch-mode'] = 'cors'
                        elif key == 'sec-fetch-site':
                            headers['sec-fetch-site'] = 'same-origin'
                        elif key == 'sec-fetch-user':
                            # sec-fetch-user is only for navigation
                            pass  # Don't add for AJAX
                        else:
                            headers[key] = value
                    else:
                        # For other resource types, try to use as-is or skip
                        if key == 'sec-fetch-user':
                            pass  # Only for navigation
                        else:
                            headers[key] = value
                else:
                    # For non-sec-fetch headers, always apply
                    headers[key] = value
            
            # Continue the request with modified headers
            await route.continue_(headers=headers)
        
        # Intercept all requests to add headers (including AJAX/fetch/XHR calls)
        context.route("**/*", handle_route)
        print(f"  🔄 Route interception enabled - headers will be added to ALL requests (including Cookie from config)")
        if route_cookie_header:
            print(f"  🍪 Cookie header from config.json will be sent with ALL browser calls: {route_cookie_header[:60]}...")
    
    def setup_response_listener(self, page, context, cookie_header: Optional[str], cookie_domain: Optional[str]):
        """Set up response listener to catch Set-Cookie headers and reset cookies"""
        async def handle_page_response(response):
            """Handle page responses and reset cookies if server sets new ones - multiple times for reliability"""
            set_cookie_headers = response.headers.get('set-cookie') or response.headers.get('Set-Cookie')
            if set_cookie_headers and cookie_header and cookie_domain:
                # Reset cookies multiple times with small delays to ensure they stick
                for attempt in range(3):
                    try:
                        await asyncio.sleep(0.1 * (attempt + 1))  # Increasing delays: 0.1s, 0.2s, 0.3s
                        await context.clear_cookies()
                        cookie_pairs = cookie_header.split('; ')
                        cookies_to_set = []
                        for pair in cookie_pairs:
                            if '=' in pair:
                                name, value = pair.split('=', 1)
                                cookies_to_set.append({
                                    'name': name.strip(),
                                    'value': value.strip(),
                                    'domain': cookie_domain,  # Use normalized cookie domain (e.g., .example.com)
                                    'path': '/',
                                    'secure': True,
                                    'httpOnly': False,
                                    'sameSite': 'Lax'
                                })
                        if cookies_to_set:
                            await context.add_cookies(cookies_to_set)
                    except Exception:
                        pass  # Continue trying
        
        page.on("response", handle_page_response)
        print(f"  🔄 Response listener enabled - cookies will be aggressively reset if server tries to change them")
    
    def start_periodic_cookie_reset(self, context, cookie_header: Optional[str], cookie_domain: Optional[str]):
        """Start a background task that periodically resets cookies"""
        async def periodic_cookie_reset():
            """Periodically reset cookies to prevent any drift"""
            while True:
                try:
                    await asyncio.sleep(2.0)  # Reset every 2 seconds
                    if cookie_header and cookie_domain:
                        await self.reset_cookies_from_config(context, cookie_header, cookie_domain, silent=True)
                except Exception:
                    break  # Exit if context is closed
        
        reset_task = asyncio.create_task(periodic_cookie_reset())
        print(f"  🔄 Periodic cookie reset enabled - cookies will be reset every 2 seconds to maintain consistency")
        return reset_task
    
    async def setup_cookies(self, page, context, cookie_header: Optional[str], cookie_domain: str, base_url: str):
        """Set up cookies by clearing existing ones and setting from config"""
        # Navigate to domain first to establish domain context
        print(f"  Navigating to {base_url} to set cookies...")
        await page.goto(base_url, wait_until="domcontentloaded", timeout=30000)
        
        # STEP 1: Clear ALL cookies FIRST (one-time only)
        await context.clear_cookies()
        print(f"  🗑️  Step 1: Cleared all existing cookies from browser context")
        
        # Also clear cookies via JavaScript to ensure everything is cleared
        try:
            await page.evaluate("""
                // Clear all cookies via JavaScript
                document.cookie.split(";").forEach(function(c) { 
                    document.cookie = c.replace(/^ +/, "").replace(/=.*/, "=;expires=" + new Date().toUTCString() + ";path=/"); 
                });
            """)
            print(f"  🗑️  Also cleared cookies via JavaScript")
        except:
            pass
        
        # Verify cookies are cleared
        all_cookies_after_clear = await context.cookies()
        if all_cookies_after_clear:
            print(f"  ⚠️  Warning: {len(all_cookies_after_clear)} cookies still exist after clearing")
        else:
            print(f"  ✅ Verified: All cookies cleared successfully")
        
        # Auto-accept cookie consent banners via JavaScript injection
        await self.inject_cookie_consent_accept(page)
        
        # STEP 2: Append cookies from config.json (ONLY from config.json)
        if cookie_header:
            try:
                cookie_pairs = cookie_header.split('; ')
                cookies_to_set = []
                
                for pair in cookie_pairs:
                    if '=' in pair:
                        name, value = pair.split('=', 1)
                        cookie_dict = {
                            'name': name.strip(),
                            'value': value.strip(),
                            'domain': cookie_domain,
                            'path': '/',
                            'secure': True,
                            'httpOnly': False,
                            'sameSite': 'Lax'
                        }
                        cookies_to_set.append(cookie_dict)
                
                if cookies_to_set:
                    await context.add_cookies(cookies_to_set)
                    print(f"  ✅ Step 2: Appended {len(cookies_to_set)} cookies from config.json to browser context")
                    
                    # Verify cookies were set
                    all_cookies = await context.cookies()
                    print(f"  🔍 Browser context now has {len(all_cookies)} cookie(s)")
                    
                    # Show which cookies are set
                    for cookie in all_cookies[:5]:  # Show first 5
                        print(f"     - {cookie['name']}: {cookie['value'][:40]}...")
            except Exception as e:
                print(f"  ⚠️  Warning: Could not set cookies via add_cookies(): {e}")
                import traceback
                traceback.print_exc()
            
            print(f"  ✅ Cookies are set in browser context and will persist across page navigations")
    
    async def inject_cookie_consent_accept(self, page):
        """Inject JavaScript to auto-accept cookie consent banners"""
        try:
            await page.evaluate("""
                // Auto-accept cookie consent
                setTimeout(() => {
                    // Try common cookie consent button selectors
                    const selectors = [
                        'button:has-text("Accept")',
                        'button:has-text("Accept All")',
                        'button:has-text("I Accept")',
                        'button:has-text("Allow")',
                        'button:has-text("Allow All")',
                        'button[id*="accept"]',
                        'button[class*="accept"]',
                        '[data-testid*="accept"]',
                        'button[id*="cookie-accept"]',
                        'button[class*="cookie-accept"]'
                    ];
                    
                    for (const selector of selectors) {
                        try {
                            const buttons = Array.from(document.querySelectorAll(selector));
                            buttons.forEach(btn => {
                                if (btn.offsetParent !== null) { // Visible
                                    btn.click();
                                    console.log('Auto-accepted cookie consent');
                                }
                            });
                        } catch(e) {}
                    }
                    
                    // Also try to find and click any button with "cookie" or "accept" in text
                    document.querySelectorAll('button').forEach(btn => {
                        const text = btn.textContent.toLowerCase();
                        if ((text.includes('accept') || text.includes('allow')) && 
                            (text.includes('cookie') || text.includes('all'))) {
                            if (btn.offsetParent !== null) {
                                btn.click();
                            }
                        }
                    });
                }, 1000);
            """)
        except:
            pass  # Silently fail if injection doesn't work
    
    async def accept_cookie_consent_after_navigation(self, page):
        """Accept cookie consent after page navigation"""
        try:
            await page.wait_for_timeout(1000)  # Wait for page to settle
            await page.evaluate("""
                (function() {
                    function acceptCookies() {
                        Array.from(document.querySelectorAll('button, a, div[role="button"], [onclick*="accept"], [onclick*="cookie"]')).forEach(btn => {
                            const text = (btn.textContent || '').toLowerCase();
                            if ((text.includes('accept') || text.includes('allow') || text.includes('agree')) && 
                                (text.includes('cookie') || text.includes('all') || text.includes('necessary'))) {
                                if (btn.offsetParent !== null) {
                                    btn.click();
                                }
                            }
                        });
                    }
                    acceptCookies();
                    setTimeout(acceptCookies, 1000);
                })();
            """)
        except:
            pass
    
    def prepare_headers_and_cookies(self, test) -> tuple:
        """Prepare headers and cookies from test configuration"""
        extra_headers = {}
        cookie_header = None
        user_agent = None
        
        # FIRST: Read cookies from cookies.txt file if specified
        if test.cookies_file:
            cookie_header = read_cookie_header_from_file(test.cookies_file)
            if cookie_header:
                print(f"  🍪 Cookie header read from {test.cookies_file}: {len(cookie_header)} characters")
                print(f"     Cookie preview: {cookie_header[:80]}...")
        
        # Check if using mobile device
        is_mobile_device = False
        if test.device:
            mobile_config = self.get_mobile_device_config(test.device)
            if mobile_config and mobile_config.get('is_mobile', False):
                is_mobile_device = True
        
        # Then process headers from config (excluding cookie if cookies_file is used)
        if test.headers:
            # Extract user-agent and other headers (skip cookie if already read from file)
            for key, value in test.headers.items():
                key_lower = key.lower()
                
                if key_lower == 'cookie':
                    # Only use cookie from headers if cookies_file was not specified
                    if not test.cookies_file:
                        cookie_header = value
                        print(f"  🍪 Cookie header extracted from config: {len(value)} characters")
                        print(f"     Cookie preview: {value[:80]}...")
                    else:
                        print(f"  ℹ️  Skipping cookie from headers (using cookies_file instead)")
                elif key_lower == 'user-agent':
                    user_agent = value  # Will be set via user_agent parameter
                else:
                    # Adjust mobile headers if using mobile device
                    if is_mobile_device and key_lower == 'sec-ch-ua-mobile':
                        # Override sec-ch-ua-mobile to ?1 for mobile devices
                        extra_headers[key] = '?1'
                        print(f"  📱 Adjusted {key} to ?1 for mobile device")
                    else:
                        extra_headers[key] = value
            
            print(f"  📋 Loaded custom headers from config (excluding cookie/user-agent)")
            
            # Add Cookie to headers for HTTP requests if we have one
            if cookie_header:
                extra_headers['Cookie'] = cookie_header
                print(f"  ✅ Cookie header added to HTTP headers")
        
        return extra_headers, cookie_header, user_agent
    
    def get_cookie_domain(self, url: str) -> str:
        """Get normalized cookie domain from URL"""
        parsed_url = urlparse(url)
        domain = parsed_url.netloc
        cookie_domain = normalize_cookie_domain(domain)
        print(f"  🍪 Cookie domain set to: {cookie_domain}")
        return cookie_domain

