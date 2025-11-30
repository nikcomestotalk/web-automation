"""
Step execution logic for automation tests
"""
import asyncio
from typing import Dict
from browser import BrowserManager


class StepExecutor:
    """Executes automation steps on a page"""
    
    def __init__(self, browser_manager: BrowserManager, check_runner=None):
        self.browser_manager = browser_manager
        self.check_runner = check_runner  # Function to run checks (passed from runner)
    
    async def try_selectors(self, page, selectors: str, action: str, value: str = None):
        """Try multiple selectors until one works - wait for page to load first"""
        if not selectors:
            raise Exception("No selector provided")
        
        # Split comma-separated selectors
        selector_list = [s.strip() for s in selectors.split(',')] if isinstance(selectors, str) else [selectors]
        
        last_error = None
        for selector in selector_list:
            try:
                if action == "fill":
                    # Wait for element to appear and be visible before filling
                    await page.wait_for_selector(selector, state="visible", timeout=5000)
                    await page.fill(selector, value, timeout=5000)
                    print(f"      ✓ Used selector: {selector[:50]}...")
                    return True
                elif action == "click":
                    # Wait for element to appear and be visible before clicking
                    await page.wait_for_selector(selector, state="visible", timeout=5000)
                    # Get the element to check its type and handle radio buttons specially
                    element = await page.query_selector(selector)
                    if element:
                        # Check if it's a radio button
                        element_type = await element.get_attribute("type")
                        if element_type == "radio":
                            # Scroll into view first
                            await element.scroll_into_view_if_needed()
                            await page.wait_for_timeout(200)  # Small delay after scroll
                            # Wait for element to be actionable (not just visible)
                            try:
                                await element.wait_for_element_state("stable", timeout=2000)
                            except:
                                pass
                            # Try normal click first
                            try:
                                await element.click(timeout=3000)
                            except Exception as e:
                                # If normal click fails (e.g., element covered or already checked), try force click
                                print(f"      ⚠️  Normal click failed, trying force click: {str(e)[:50]}")
                                await element.click(force=True, timeout=3000)
                        else:
                            # For non-radio elements, use standard click
                            await element.scroll_into_view_if_needed()
                            await element.click(timeout=5000)
                    else:
                        # Fallback to page.click if query_selector didn't work
                        await page.click(selector, timeout=5000)
                    print(f"      ✓ Used selector: {selector[:50]}...")
                    return True
                elif action == "wait":
                    await page.wait_for_selector(selector, timeout=5000)
                    return True
            except Exception as e:
                last_error = e
                continue  # Try next selector - don't fail until all are tried
        
        # Only raise error if all selectors failed - this means element was not found
        # Try to provide helpful debug info for radio buttons
        error_msg = f"Element not found: None of the selectors worked: {selector_list}. Last error: {str(last_error)[:200]}"
        
        # If this is a radio button selector, try to list available radio buttons on the page
        if action == "click" and "radio" in str(selector_list).lower():
            try:
                all_radios = await page.query_selector_all("input[type='radio']")
                if all_radios:
                    radio_info = []
                    for radio in all_radios[:10]:  # Limit to first 10
                        try:
                            value = await radio.get_attribute("value") or "no value"
                            name = await radio.get_attribute("name") or "no name"
                            radio_id = await radio.get_attribute("id") or "no id"
                            is_visible = await radio.is_visible()
                            radio_info.append(f"value='{value}', name='{name}', id='{radio_id}', visible={is_visible}")
                        except:
                            pass
                    if radio_info:
                        error_msg += f"\n      💡 Available radio buttons on page: {', '.join(radio_info[:5])}"
            except:
                pass  # Don't fail if debug info collection fails
        
        raise Exception(error_msg)
    
    async def execute_step(self, page, step: Dict, context=None, cookie_header=None, cookie_domain=None):
        """Execute a single automation step"""
        step_type = step.get("type", "")
        step_name = step.get("name", "")
        
        print(f"    → {step_name or step_type}...")
        
        # Wait for page to load first (unless it's already a wait step)
        if step_type not in ["wait", "wait_for_navigation", "wait_for_selector", "goto"]:
            try:
                # Wait for page to be in a stable state before executing the step
                await page.wait_for_load_state("domcontentloaded", timeout=5000)
            except:
                pass  # Continue even if timeout - page might already be loaded
        
        if step_type == "fill":
            selector = step.get("selector")
            value = step.get("value", "")
            
            # Try by text/label first if specified
            if step.get("by_text"):
                try:
                    # Wait for element to appear before filling
                    element = page.get_by_text(step.get("by_text"), exact=False)
                    await element.wait_for(state="visible", timeout=5000)
                    await element.fill(value)
                    return
                except Exception as e:
                    # Only continue if element not found - don't fail yet
                    pass
            
            # Try by placeholder/label if specified
            if step.get("by_placeholder"):
                try:
                    # Wait for element to appear before filling
                    element = page.get_by_placeholder(step.get("by_placeholder"), exact=False)
                    await element.wait_for(state="visible", timeout=5000)
                    await element.fill(value)
                    return
                except Exception as e:
                    # Only continue if element not found - don't fail yet
                    pass
            
            # Try multiple selectors if comma-separated
            await self.try_selectors(page, selector, "fill", value)
        
        elif step_type == "click":
            selector = step.get("selector")
            first_only = step.get("first", False)  # Click first matching element if multiple exist
            
            # Try by text first if specified (includes tabs)
            if step.get("by_text"):
                try:
                    if first_only:
                        element = page.get_by_text(step.get("by_text"), exact=False).first
                    else:
                        element = page.get_by_text(step.get("by_text"), exact=False)
                    # Wait for element to be visible/ready before clicking
                    await element.wait_for(state="visible", timeout=5000)
                    await element.click()
                    return
                except Exception as e:
                    # Only continue if element not found - don't fail yet
                    pass
            
            # Try by role if specified (for tabs, buttons, etc.)
            if step.get("by_role"):
                try:
                    if first_only:
                        element = page.get_by_role(step.get("by_role"), name=step.get("by_role_name", ""), exact=False).first
                    else:
                        element = page.get_by_role(step.get("by_role"), name=step.get("by_role_name", ""), exact=False)
                    # Wait for element to be visible/ready before clicking
                    await element.wait_for(state="visible", timeout=5000)
                    await element.click()
                    return
                except Exception as e:
                    # Only continue if element not found - don't fail yet
                    pass
            
            # Try multiple selectors if comma-separated
            if first_only and selector:
                # For first element, try selector with :first-child or first() approach
                try:
                    # Wait for selector to appear first
                    first_selector = selector.split(',')[0].strip()
                    await page.wait_for_selector(first_selector, state="visible", timeout=5000)
                    elements = await page.query_selector_all(first_selector)
                    if elements:
                        element = elements[0]
                        # Handle radio buttons specially
                        element_type = await element.get_attribute("type")
                        if element_type == "radio":
                            await element.scroll_into_view_if_needed()
                            try:
                                await element.click(timeout=3000)
                            except:
                                await element.click(force=True, timeout=3000)
                        else:
                            await element.click()
                        return
                except Exception as e:
                    # Only continue if element not found - don't fail yet
                    pass
            
            # Try selectors first
            try:
                await self.try_selectors(page, selector, "click")
            except Exception as selector_error:
                # If all selectors failed and step name mentions "radio button" or "Policy Bazaar",
                # try finding radio button by nearby text
                step_name_lower = step_name.lower() if step_name else ""
                if ("radio" in step_name_lower and "policy" in step_name_lower) or "policy bazaar" in step_name_lower:
                    print(f"      ⚠️  Selectors failed, trying to find radio button by text 'Policy Bazaar'...")
                    try:
                        # Try to find radio button near "Policy Bazaar" text
                        # Method 1: Find label containing text, then get its radio button
                        label_locator = page.locator("label").filter(has_text="Policy Bazaar")
                        label_count = await label_locator.count()
                        if label_count > 0:
                            for i in range(label_count):
                                try:
                                    label = label_locator.nth(i)
                                    # Try to get the radio button from the label
                                    radio = label.locator("input[type='radio']").first
                                    if await radio.count() > 0:
                                        await radio.scroll_into_view_if_needed()
                                        await radio.click(timeout=3000)
                                        print(f"      ✓ Found radio button via label with 'Policy Bazaar' text")
                                        return
                                except:
                                    continue
                        
                        # Method 2: Find text "Policy Bazaar", then find nearby radio button
                        text_locator = page.get_by_text("Policy Bazaar", exact=False).first
                        if await text_locator.is_visible(timeout=2000):
                            # Try to find radio button in the same container or nearby
                            parent = text_locator.locator("xpath=ancestor::*[input[@type='radio']]")
                            if await parent.count() > 0:
                                radio = parent.locator("input[type='radio']").first
                                await radio.scroll_into_view_if_needed()
                                await radio.click(timeout=3000)
                                print(f"      ✓ Found radio button near 'Policy Bazaar' text")
                                return
                    except Exception as text_search_error:
                        print(f"      ⚠️  Could not find radio button by text search: {str(text_search_error)[:100]}")
                
                # Re-raise the original selector error if text search also failed
                raise selector_error
        
        elif step_type == "wait":
            milliseconds = step.get("milliseconds", 1000)
            await page.wait_for_timeout(milliseconds)
        
        elif step_type == "wait_for_navigation":
            # Wait for page to load - don't cancel flow if it takes time, just wait patiently
            print(f"      ⏳ Waiting for page to load...")
            try:
                # Try networkidle first (most complete state)
                await page.wait_for_load_state("networkidle", timeout=15000)
                print(f"      ✅ Page loaded (networkidle)")
            except:
                # If networkidle times out, try load state
                try:
                    await page.wait_for_load_state("load", timeout=5000)
                    print(f"      ✅ Page loaded (load state)")
                except:
                    # If load times out, try domcontentloaded (minimum requirement)
                    try:
                        await page.wait_for_load_state("domcontentloaded", timeout=3000)
                        print(f"      ✅ Page loaded (domcontentloaded)")
                    except:
                        # Continue anyway - page might still be usable
                        print(f"      ⚠️  Page load timeout - continuing anyway")
            
            # After navigation, aggressively reset cookies multiple times to ensure they stick
            if context and cookie_header and cookie_domain:
                # Reset cookies multiple times with delays to ensure server-set cookies don't persist
                for reset_attempt in range(3):
                    await asyncio.sleep(0.2 * (reset_attempt + 1))  # 0.2s, 0.4s, 0.6s delays
                    await self.browser_manager.reset_cookies_from_config(context, cookie_header, cookie_domain)
        
        elif step_type == "wait_for_selector":
            selector = step.get("selector")
            timeout = step.get("timeout", 10000)
            try:
                await page.wait_for_selector(selector, timeout=timeout)
            except:
                # Element not found - this is the only case where we should fail
                raise Exception(f"Element not found: Selector '{selector}' did not appear within {timeout}ms")
        
        elif step_type == "goto":
            url = step.get("url", "")
            await page.goto(url, wait_until="load", timeout=30000)
            # After navigation, aggressively reset cookies multiple times to ensure they stick
            if context and cookie_header and cookie_domain:
                # Reset cookies multiple times with delays to ensure server-set cookies don't persist
                for reset_attempt in range(3):
                    await asyncio.sleep(0.2 * (reset_attempt + 1))  # 0.2s, 0.4s, 0.6s delays
                    await self.browser_manager.reset_cookies_from_config(context, cookie_header, cookie_domain)
        
        elif step_type in ("check", "text", "exists", "visible", "url", "number", "numeric"):
            # Support for inline checks - allow check types to be used as steps
            # This allows running checks at specific points during step execution
            if self.check_runner:
                # Run the check using the check runner
                await self.check_runner(page, step)
            else:
                raise Exception(f"Check step (type '{step_type}') requires check_runner to be set. Check steps cannot be executed without a check runner function.")
        
        else:
            # Unknown step type - this is a bug, should fail explicitly instead of silently passing
            raise Exception(f"Unknown step type: '{step_type}'. Step '{step_name}' will not be executed. Valid step types: fill, click, wait, wait_for_navigation, wait_for_selector, goto, check, text, exists, visible, url, number, numeric")

