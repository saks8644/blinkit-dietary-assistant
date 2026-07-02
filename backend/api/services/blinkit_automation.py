# backend/api/services/blinkit_automation.py
import urllib.parse
import time
from playwright.sync_api import sync_playwright

def populate_blinkit_cart(cart_items):
    """
    Launches a headed browser, navigates to Blinkit, searches for optimized items, 
    and programmatically adds them to the cart.
    """
    if not cart_items:
        return
        
    print(f"Playwright Automation: Starting cart population for {len(cart_items)} items...")
    
    with sync_playwright() as p:
        browser = None
        # Try launching with the user's local Chrome installation (fast, no download required)
        try:
            browser = p.chromium.launch(headless=False, channel="chrome")
            print("Playwright: Launched headed Google Chrome channel.")
        except Exception as e:
            print(f"Playwright: Failed to launch local Chrome ({e}). Attempting standard Chromium...")
            try:
                browser = p.chromium.launch(headless=False)
                print("Playwright: Launched headed Chromium browser.")
            except Exception as e2:
                print(f"Playwright: Failed to launch browser completely ({e2}).")
                print("Playwright: Please install Playwright browsers by running: backend/venv/Scripts/playwright install chromium")
                return

        context = browser.new_context(
            permissions=["geolocation"],
            geolocation={"latitude": 28.6139, "longitude": 77.2090}, # Delhi NCR coordinates as default store catalog loader
            viewport={"width": 1280, "height": 800},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        
        page = context.new_page()
        
        # Navigate to Blinkit homepage
        print("Playwright: Navigating to Blinkit.com...")
        page.goto("https://blinkit.com/", timeout=60000)
        page.wait_for_timeout(3000)
        
        # Helper to programmatically clean up blocking overlays from the DOM
        def clear_overlays():
            try:
                page.evaluate('''() => {
                    // Remove location dropdown wrappers, overlays, and modal backdrops
                    document.querySelectorAll('[class*="LocationOverlay"], [class*="LocationDropDown"], [class*="Backdrop"], [class*="backdrop"], [class*="modal-backdrop"]').forEach(el => {
                        el.style.display = 'none';
                        el.remove();
                    });
                }''')
            except Exception as e:
                pass

        # Auto-dismiss Location Prompt Overlay
        print("Playwright: Checking for location request modal...")
        try:
            detect_btn = page.locator('button:has-text("Detect my location"), :text-is("Detect my location")').first
            if detect_btn.is_visible(timeout=5000):
                print("Playwright: Location popup detected. Clicking 'Detect my location'...")
                detect_btn.click(force=True)
                page.wait_for_timeout(4000) # Wait for store page to settle
        except Exception as e:
            print(f"Playwright: Geolocation prompt check completed ({e}).")

        clear_overlays()

        for item in cart_items:
            brand = item.get("brand", "")
            name = item.get("name", "")
            search_query = f"{brand} {name}".strip()
            
            print(f"Playwright: Searching for '{search_query}'...")
            encoded_query = urllib.parse.quote(search_query)
            search_url = f"https://blinkit.com/s/?q={encoded_query}"
            
            try:
                page.goto(search_url, timeout=30000)
                page.wait_for_timeout(3000) # Wait for product grid to render
                
                # Check and click location popup if it re-appeared
                try:
                    detect_btn = page.locator('button:has-text("Detect my location"), :text-is("Detect my location")').first
                    if detect_btn.is_visible(timeout=1000):
                        print("Playwright: Location popup appeared during search. Clicking...")
                        detect_btn.click(force=True)
                        page.wait_for_timeout(3000)
                except Exception:
                    pass

                # Programmatically wipe out blocking overlay elements from DOM
                clear_overlays()

                # Try to find and click the ADD button using a selector hierarchy
                add_clicked = False
                selectors = [
                    ':text-is("ADD")',
                    ':text-is("Add")',
                    'div:has-text("ADD")',
                    'button:has-text("ADD")',
                    'div[class*="add"]',
                    'button[class*="add"]',
                    'div[class*="Add"]'
                ]
                
                for sel in selectors:
                    try:
                        btn = page.locator(sel).first
                        if btn.is_visible(timeout=1500):
                            print(f"Playwright: Found button matching '{sel}'. Clicking (forced)...")
                            # Use force=True to bypass pointer interception checks!
                            btn.click(force=True)
                            page.wait_for_timeout(1500) # Wait for animation
                            add_clicked = True
                            break
                    except Exception:
                        continue
                        
                if add_clicked:
                    print(f"Playwright: Successfully added '{search_query}' to cart.")
                else:
                    print(f"Playwright Warning: Could not click ADD button for '{search_query}' (No match found).")
            except Exception as item_err:
                print(f"Playwright: Error adding '{search_query}' to cart: {item_err}")
                
        print("Playwright: Finished populating cart! Browser window left open for user checkout.")
        
        # Keep the browser open for 10 minutes so the user can complete their transaction
        page.wait_for_timeout(600000)
        browser.close()
