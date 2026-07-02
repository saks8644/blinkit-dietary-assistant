# backend/api/services/run_automation.py
import sys
import json
import urllib.parse
import re
from playwright.sync_api import sync_playwright

# Configure stdout to UTF-8 to prevent Windows UnicodeEncodeErrors
sys.stdout.reconfigure(encoding='utf-8')

def make_search_query(brand: str, name: str) -> str:
    b_low = brand.lower().strip()
    n_low = name.lower().strip()
    # Avoid repeating the brand name in search query if it is already in the name
    if b_low in n_low:
        return name.strip()
    return f"{brand} {name}".strip()

def clear_overlays(page):
    try:
        page.evaluate('''() => {
            document.querySelectorAll('[class*="LocationOverlay"], [class*="LocationDropDown"], [class*="Backdrop"], [class*="backdrop"], [class*="modal-backdrop"]').forEach(el => {
                el.style.display = 'none';
                el.remove();
            });
        }''')
    except Exception:
        pass

def verify_product_match(page, target_name: str, target_brand: str) -> bool:
    """
    Verifies that the first product returned in search results matches key descriptors 
    of the target product (e.g. checking that we aren't adding tea when we searched for cookies).
    """
    selectors = [
        'div[class*="ProductCard__ProductName"]',
        'div[class*="product__name"]',
        'a[class*="product-card"]',
        'div[class*="title"]',
        '.product-name',
        'h3',
        'span'
    ]
    
    product_texts = []
    for sel in selectors:
        try:
            loc = page.locator(sel)
            count = loc.count()
            if count > 0:
                for i in range(min(count, 3)):
                    txt = loc.nth(i).text_content()
                    if txt:
                        product_texts.append(txt.lower().strip())
                if product_texts:
                    break
        except Exception:
            continue
            
    if not product_texts:
        print("Playwright verification: No product titles detected on search page.")
        return False
        
    first_title = product_texts[0]
    
    # Extract keywords from target name, ignoring common promotional or stop words
    stop_words = {"organic", "india", "premium", "free", "certified", "sugar-free", "gluten-free", "safe", "fresh", "classic", "natural", "diet"}
    target_words = [w for w in re.split(r'\W+', target_name.lower()) if w and w not in stop_words]
    
    if not target_words:
        # Fallback to simple matching if all words were filtered out
        target_words = [target_name.lower().split()[0]]
        
    # Check if the page result title contains at least one key product descriptor (e.g. "cookies", "milk", "tea")
    matches_keyword = any(kw in first_title for kw in target_words)
    
    print(f"Playwright verification: Target = '{target_name}'. Top result on page = '{first_title}'. Keyword match = {matches_keyword}")
    return matches_keyword

def search_and_add(page, query: str, target_name: str, target_brand: str) -> bool:
    """
    Performs search on Blinkit, verifies title correctness, and clicks ADD.
    """
    encoded_query = urllib.parse.quote(query)
    search_url = f"https://blinkit.com/s/?q={encoded_query}"
    
    try:
        page.goto(search_url, timeout=30000)
        page.wait_for_timeout(3000)
        
        # Check for location prompts
        try:
            detect_btn = page.locator('button:has-text("Detect my location"), :text-is("Detect my location")').first
            if detect_btn.is_visible(timeout=1000):
                detect_btn.click(force=True)
                page.wait_for_timeout(3000)
        except Exception:
            pass

        clear_overlays(page)
        
        # Verify first result match
        if not verify_product_match(page, target_name, target_brand):
            print(f"Playwright: Result match failed for target '{target_name}'. Skipping ADD.")
            return False

        # Attempt to click ADD button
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
                    btn.click(force=True)
                    page.wait_for_timeout(1500)
                    add_clicked = True
                    break
            except Exception:
                continue
                
        if add_clicked:
            print(f"Playwright: Successfully added '{query}' to cart.")
            return True
            
    except Exception as e:
        print(f"Playwright Error during search/add for '{query}': {e}")
        
    return False

def main():
    if len(sys.argv) < 2:
        print("Playwright Automation Error: No cart items provided.")
        return
        
    try:
        cart_items = json.loads(sys.argv[1])
    except Exception as e:
        print(f"Playwright Automation Error parsing JSON: {e}")
        return
        
    headless_mode = False
    if len(sys.argv) >= 3 and sys.argv[2] == '--headless':
        headless_mode = True
        
    print(f"Playwright Automation: Starting cart population for {len(cart_items)} items (Headless={headless_mode})...")
    
    with sync_playwright() as p:
        browser = None
        try:
            browser = p.chromium.launch(headless=headless_mode, channel="chrome" if not headless_mode else None)
            print(f"Playwright: Launched browser (Headless={headless_mode}).")
        except Exception as e:
            print(f"Playwright: Failed to launch Chrome ({e}). Attempting standard Chromium...")
            try:
                browser = p.chromium.launch(headless=headless_mode)
                print(f"Playwright: Launched standard Chromium (Headless={headless_mode}).")
            except Exception as e2:
                print(f"Playwright: Failed to launch browser completely ({e2}).")
                return

        context = browser.new_context(
            permissions=["geolocation"],
            geolocation={"latitude": 28.6139, "longitude": 77.2090}, # Default Delhi location
            viewport={"width": 1280, "height": 800},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        
        page = context.new_page()
        
        # Navigate to Blinkit homepage
        print("Playwright: Navigating to Blinkit.com...")
        page.goto("https://blinkit.com/", timeout=60000)
        page.wait_for_timeout(3000)

        # Auto-dismiss Location Prompt Overlay
        print("Playwright: Checking for location request modal...")
        try:
            detect_btn = page.locator('button:has-text("Detect my location"), :text-is("Detect my location")').first
            if detect_btn.is_visible(timeout=5000):
                print("Playwright: Location popup detected. Clicking 'Detect my location'...")
                detect_btn.click(force=True)
                page.wait_for_timeout(4000)
        except Exception as e:
            print(f"Playwright: Geolocation prompt check completed ({e}).")

        clear_overlays(page)

        for item in cart_items:
            brand = item.get("brand", "")
            name = item.get("name", "")
            alternatives = item.get("alternatives", [])
            direct_add = item.get("direct_add", False)
            
            success = False
            
            if direct_add:
                # Direct add bypasses keyword verification
                print(f"Playwright: Direct-Add mode enabled for query '{name}'. Skipping title checks.")
                encoded_query = urllib.parse.quote(name)
                search_url = f"https://blinkit.com/s/?q={encoded_query}"
                try:
                    page.goto(search_url, timeout=30000)
                    page.wait_for_timeout(3000)
                    
                    try:
                        detect_btn = page.locator('button:has-text("Detect my location"), :text-is("Detect my location")').first
                        if detect_btn.is_visible(timeout=1000):
                            detect_btn.click(force=True)
                            page.wait_for_timeout(3000)
                    except Exception:
                        pass
                        
                    clear_overlays(page)
                    
                    # Click ADD button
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
                                btn.click(force=True)
                                page.wait_for_timeout(1500)
                                add_clicked = True
                                break
                        except Exception:
                            continue
                    if add_clicked:
                        print(f"Playwright: Successfully direct-added '{name}' to cart.")
                        success = True
                except Exception as e:
                    print(f"Playwright Error during direct-add for '{name}': {e}")
            else:
                # 1. Search for main selected product
                main_query = make_search_query(brand, name)
                print(f"Playwright: Main product search: '{main_query}'...")
                if search_and_add(page, main_query, name, brand):
                    success = True
                    
                # 2. Search alternatives if main product failed or was not found
                if not success and alternatives:
                    print(f"Playwright: Main product '{name}' unavailable or mismatched. Scanning {len(alternatives)} safe alternative(s)...")
                    for alt in alternatives:
                        alt_name = alt.get("name", "")
                        alt_brand = alt.get("brand", "")
                        alt_query = make_search_query(alt_brand, alt_name)
                        print(f"Playwright: Trying alternative brand: '{alt_query}'...")
                        if search_and_add(page, alt_query, alt_name, alt_brand):
                            success = True
                            break
                            
            # 3. Notify user if no variants are available
            if not success:
                print(f"Playwright Warning: '{brand} {name}' and alternatives are not available.")
                suggested_lines = [f"- {a.get('brand')} {a.get('name')}" for a in alternatives]
                suggested_str = "\\n".join(suggested_lines) if suggested_lines else "No alternative safe products available in catalog."
                alert_msg = f"⚠️ Blinkit Assistant Alert:\\n\\nThe product '{brand} {name}' is out of stock or unavailable at your location.\\n\\nSafe alternatives we tried but are also unavailable:\\n{suggested_str}\\n\\nPlease search manually for other options."
                try:
                    page.evaluate(f"alert(\"{alert_msg}\")")
                except Exception:
                    pass
                
        print("Playwright: Finished populating cart! Navigating to checkout page...")
        try:
            page.goto("https://blinkit.com/checkout", timeout=30000)
            page.wait_for_timeout(4000)
        except Exception as e:
            print(f"Playwright: Error going to checkout URL: {e}")
            
        checkout_url = page.url
        print(f"CHECKOUT_PAYMENT_LINK: {checkout_url}")
        
        # Write to a temp file for WhatsApp webhook view to read
        try:
            import os
            temp_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'checkout_link_temp.txt')
            with open(temp_path, 'w', encoding='utf-8') as f:
                f.write(checkout_url)
            print(f"Playwright: Saved checkout link to {temp_path}")
        except Exception as io_err:
            print(f"Playwright: Error saving temp checkout link: {io_err}")
            
        if not headless_mode:
            print("Playwright: Suspended headed browser session. Keeping window open.")
            page.wait_for_timeout(600000)
            
        browser.close()

if __name__ == '__main__':
    main()
