# backend/api/services/blinkit_scraper.py
import urllib.parse
import re
import os
import json
from google import genai
from google.genai import types
from playwright.sync_api import sync_playwright
from api.services.mock_db import PRODUCTS

def get_product_metadata(name: str, brand: str) -> tuple:
    """
    Retrieves or estimates ingredient lists and nutritional tables for scraped live products.
    First matches against mock_db items; if missing, calls Gemini API to estimate the composition;
    falls back to heuristic defaults if offline.
    """
    name_lower = name.lower()
    brand_lower = brand.lower()
    
    # 1. Match local mock database
    for p in PRODUCTS:
        p_name_low = p["name"].lower()
        p_brand_low = p["brand"].lower()
        # Check if brand matches and names have substantial overlaps
        if (brand_lower in p_brand_low or p_brand_low in brand_lower) and \
           (name_lower in p_name_low or p_name_low in name_lower):
            print(f"Scraper Metamap: Cache-hit local metadata for '{brand} {name}'")
            return p["ingredients_str"], p["nutritional_info"]
            
    # 2. Call Gemini API to estimate ingredients of new/unknown brands
    api_key = os.environ.get("GEMINI_API_KEY")
    if api_key:
        try:
            client = genai.Client(api_key=api_key)
            prompt = f"""
            Analyze the following Indian consumer brand grocery product:
            Product Name: "{name}"
            Brand: "{brand}"
            
            Provide the standard ingredients list (as written on packaging) and nutritional values.
            Return the output strictly in the following JSON format:
            {{
                "ingredients_str": "ingredient 1, ingredient 2, ...",
                "nutritional_info": {{
                    "sugar_g_per_100g": 12.0,
                    "sodium_mg_per_100g": 200.0,
                    "carbs_g_per_100g": 18.0
                }}
            }}
            Do not include any code blocks, markdown tags, or explanatory text. Return only the JSON.
            """
            
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json"
                )
            )
            
            text = response.text.strip()
            if text.startswith("```json"):
                text = text[7:]
            if text.endswith("```"):
                text = text[:-3]
            text = text.strip()
            
            data = json.loads(text)
            if "ingredients_str" in data and "nutritional_info" in data:
                print(f"Scraper Metamap: LLM-compiled live metadata for '{brand} {name}'")
                return data["ingredients_str"], data["nutritional_info"]
        except Exception as e:
            print(f"Scraper Metamap warning: LLM generation failed ({e})")
            
    # 3. Heuristic static fallbacks
    print(f"Scraper Metamap: Fallback heuristic metadata for '{brand} {name}'")
    ingredients = "Ingredients info unavailable. Consumable at own discretion."
    nutri = {"sugar_g_per_100g": 0.0, "sodium_mg_per_100g": 100.0, "carbs_g_per_100g": 10.0}
    
    if "milk" in name_lower:
        ingredients = "Pasteurized Milk, Vitamin A, Vitamin D"
        nutri = {"sugar_g_per_100g": 0.0, "sodium_mg_per_100g": 50.0, "carbs_g_per_100g": 4.7}
    elif "bread" in name_lower:
        ingredients = "Refined Wheat Flour (Maida), Sugar, Yeast, Salt, Palm Oil"
        nutri = {"sugar_g_per_100g": 6.0, "sodium_mg_per_100g": 450.0, "carbs_g_per_100g": 50.0}
    elif "cookie" in name_lower or "biscuit" in name_lower:
        ingredients = "Refined Wheat Flour (Maida), Sugar, Butter, Palm Oil, Salt"
        nutri = {"sugar_g_per_100g": 22.0, "sodium_mg_per_100g": 350.0, "carbs_g_per_100g": 65.0}
    elif "peanut" in name_lower or "pb" in name_lower:
        ingredients = "Roasted Peanuts, Salt"
        nutri = {"sugar_g_per_100g": 0.0, "sodium_mg_per_100g": 5.0, "carbs_g_per_100g": 15.0}
    elif "coke" in name_lower or "cola" in name_lower or "pepsi" in name_lower:
        if "diet" in name_lower or "zero" in name_lower or "sugar free" in name_lower:
            ingredients = "Carbonated Water, Caramel Color, Aspartame, Acesulfame Potassium, Caffeine, Phosphoric Acid"
            nutri = {"sugar_g_per_100g": 0.0, "sodium_mg_per_100g": 20.0, "carbs_g_per_100g": 0.0}
        else:
            ingredients = "Carbonated Water, Sugar, High Fructose Corn Syrup, Caffeine, Caramel Color"
            nutri = {"sugar_g_per_100g": 10.6, "sodium_mg_per_100g": 10.0, "carbs_g_per_100g": 10.6}
            
    return ingredients, nutri

def scrape_live_blinkit_products(query: str) -> list:
    """
    Searches Blinkit in headless mode and scrapes live product lists.
    """
    print(f"Scraper: Launching headless browser for query '{query}'...")
    products = []
    
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(
                permissions=["geolocation"],
                geolocation={"latitude": 28.6139, "longitude": 77.2090}, # Delhi Boys Hostel coordinates
                viewport={"width": 1280, "height": 800},
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            )
            page = context.new_page()
            
            encoded_query = urllib.parse.quote(query)
            search_url = f"https://blinkit.com/s/?q={encoded_query}"
            
            page.goto(search_url, timeout=30000)
            page.wait_for_timeout(3000)
            
            # Click geolocation detect if visible
            try:
                detect_btn = page.locator('button:has-text("Detect my location"), :text-is("Detect my location")').first
                if detect_btn.is_visible(timeout=1000):
                    detect_btn.click(force=True)
                    page.wait_for_timeout(3000)
            except Exception:
                pass
                
            # Clear overlays
            try:
                page.evaluate('''() => {
                    document.querySelectorAll('[class*="LocationOverlay"], [class*="LocationDropDown"], [class*="Backdrop"], [class*="backdrop"]').forEach(el => el.remove());
                }''')
            except Exception:
                pass

            # Parse products using a layout-agnostic JS script
            js_script = r"""
            () => {
                let items = [];
                // Find all elements containing exactly "ADD" or "Add"
                let addElements = Array.from(document.querySelectorAll('*')).filter(el => {
                    let children = el.children;
                    let txt = (el.textContent || "").trim().toUpperCase();
                    return (txt === 'ADD') && (!children || children.length === 0);
                });
                
                for (let addEl of addElements) {
                    try {
                        let container = addEl;
                        let found = false;
                        for (let i = 0; i < 5; i++) {
                            if (!container.parentElement) break;
                            container = container.parentElement;
                            let text = container.innerText || container.textContent || "";
                            if (text.includes("₹") && text.length > 15) {
                                found = true;
                                break;
                            }
                        }
                        if (!found) continue;
                        
                        let textRaw = container.innerText || container.textContent || "";
                        let textCleaned = textRaw.replace(/\r/g, "");
                        
                        let name = "";
                        let size_str = "1 Unit";
                        let price = 0.0;
                        let rating = 4.5;
                        let in_stock = true;
                        
                        // Parse using regular expression first
                        let regexMatch = textCleaned.match(/(.*?)\s*([\d\.]+\s*(?:ltr|g|ml|kg|pcs|pack|unit|L|kg|G|ML|KG))\s*(?:.*?)(₹\s*[\d,]+)/i);
                        if (regexMatch) {
                            name = regexMatch[1].trim();
                            size_str = regexMatch[2].trim();
                            let priceStr = regexMatch[3].replace("₹", "").replace(/,/g, "").trim();
                            price = parseFloat(priceStr) || 0.0;
                            
                            // Clean up metadata
                            name = name.replace(/★\s*[\d\.]+/g, "")
                                       .replace(/\d+%\s*OFF/gi, "")
                                       .replace(/\d+\s*mins/gi, "")
                                       .replace(/Bestseller/gi, "")
                                       .replace(/\n+/g, " ")
                                       .trim();
                        } else {
                            // Fallback to text lines
                            let textLines = textCleaned.split("\n").map(s => s.trim()).filter(Boolean);
                            let priceLineIdx = textLines.findIndex(line => line.startsWith("₹"));
                            if (priceLineIdx !== -1) {
                                let priceStr = textLines[priceLineIdx].replace("₹", "").replace(/,/g, "").trim();
                                price = parseFloat(priceStr) || 0.0;
                                
                                if (priceLineIdx > 0) {
                                    size_str = textLines[priceLineIdx - 1];
                                    if (priceLineIdx > 1) {
                                        let nameIdx = priceLineIdx - 2;
                                        while (nameIdx >= 0 && (
                                            textLines[nameIdx].includes("OFF") || 
                                            textLines[nameIdx].includes("mins") || 
                                            textLines[nameIdx].includes("★") || 
                                            textLines[nameIdx].match(/^\d+$/)
                                        )) {
                                            nameIdx--;
                                        }
                                        name = nameIdx >= 0 ? textLines[nameIdx] : textLines[priceLineIdx - 2];
                                    }
                                }
                            }
                        }
                        
                        // Parse rating if present
                        let ratingIdx = textCleaned.indexOf("★");
                        if (ratingIdx !== -1) {
                            let rMatch = textCleaned.substring(Math.max(0, ratingIdx - 5), ratingIdx + 5).match(/([\d\.]+)/);
                            if (rMatch) {
                                rating = parseFloat(rMatch[1]) || 4.5;
                            }
                        }
                        
                        // Check stock status
                        let textLower = textCleaned.toLowerCase();
                        if (textLower.includes("out of stock") || textLower.includes("notify me")) {
                            in_stock = false;
                        }
                        
                        if (!name) {
                            let textLines = textCleaned.split("\n").map(s => s.trim()).filter(Boolean);
                            let candidates = textLines.filter(line => !line.includes("₹") && line !== "ADD" && !line.includes("OFF") && !line.includes("mins"));
                            if (candidates.length > 0) {
                                name = candidates.reduce((a, b) => a.length > b.length ? a : b);
                            }
                        }
                        
                        if (name && price > 0) {
                            items.push({
                                name: name,
                                price: price,
                                size_str: size_str,
                                rating: rating,
                                in_stock: in_stock
                            });
                        }
                    } catch (err) {
                        // ignore
                    }
                }
                return items;
            }
            """
            
            raw_parsed = page.evaluate(js_script)
            print(f"Scraper: JS parsed {len(raw_parsed)} live product items.")
            
            # Post-process and enrich with LLM-generated ingredient information
            for i, p in enumerate(raw_parsed[:6]):
                name_text = p["name"]
                price_val = p["price"]
                size_str = p["size_str"]
                rating_val = p["rating"]
                in_stock = p["in_stock"]
                
                # Determine brand (infer from name)
                brand_val = name_text.split()[0]
                known_brands = ["Amul", "Mother Dairy", "Britannia", "Raw Pressery", "Organic India", "Pintola", "Quaker", "Sunfeast", "Kellogg's", "Lay's", "Doritos", "Coca-Cola", "Diet Coke", "Sprite", "Thums Up", "Pepsi", "Fortune", "Bikaner", "Saffola", "Tata", "Pansari", "Dhara", "Jivo", "Del Monte", "Organic Tattva"]
                for kb in known_brands:
                    if kb.lower() in name_text.lower():
                        brand_val = kb
                        break
                
                # Parse size value and unit
                size_val = 1.0
                size_unit = "unit"
                sizeMatch = re.search(r'([\d\.]+)\s*([a-zA-Z]+)', size_str)
                if sizeMatch:
                    size_val = float(sizeMatch.group(1))
                    size_unit = sizeMatch.group(2)
                    
                # Fetch ingredient metadata from LLM
                ing, nutri = get_product_metadata(name_text, brand_val)
                
                products.append({
                    "id": f"live-{query}-{i}",
                    "name": name_text,
                    "brand": brand_val,
                    "category": query.capitalize(),
                    "price": price_val,
                    "size_str": size_str,
                    "size_val": size_val,
                    "size_unit": size_unit,
                    "rating": rating_val,
                    "in_stock": in_stock,
                    "delivery_speed_mins": 10,
                    "is_bestseller": i == 0,
                    "front_of_pack_badges": ["Vegetarian"],
                    "ingredients_str": ing,
                    "nutritional_info": nutri
                })
            browser.close()
        except Exception as e:
            print(f"Scraper: Critical error during search process: {e}")
            
    print(f"Scraper: Completed. Returning {len(products)} live listings for query '{query}'")
    return products
