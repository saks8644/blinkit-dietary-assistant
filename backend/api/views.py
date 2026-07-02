# backend/api/views.py
import re
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from api.services.mock_db import mock_search_products, PRODUCTS
from api.services.dietary_scanner import generate_rules_from_condition, scan_product
from api.services.optimizer import rank_products, calculate_unit_price

from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from rest_framework.authtoken.models import Token
from api.models import UserProfile

def parse_natural_language_list(input_str: str) -> list[str]:
    """
    Parses a natural language shopping list string into list of clean item queries.
    E.g. "1L milk, pintola peanut butter and gluten-free cookies" -> ["1L milk", "pintola peanut butter", "gluten-free cookies"]
    """
    if not input_str:
        return []
    
    # Replace common separators like 'and', '\n', ';' with commas
    temp_str = re.sub(r'\band\b', ',', input_str, flags=re.IGNORECASE)
    temp_str = temp_str.replace('\n', ',').replace(';', ',')
    
    # Split by commas and strip whitespace
    items = [item.strip() for item in temp_str.split(',') if item.strip()]
    return items

@api_view(['GET'])
def product_search_view(request):
    """
    Endpoint: GET /api/search/?q=milk&health_condition=Diabetes&smart_optimize=true
    Performs a standard product search and runs the safety scanner/optimizer.
    """
    query = request.query_params.get('q', '')
    condition = request.query_params.get('health_condition', '')
    smart_optimize = request.query_params.get('smart_optimize', 'true').lower() == 'true'
    
    if not query:
        return Response({"error": "Query parameter 'q' is required"}, status=status.HTTP_400_BAD_REQUEST)
        
    raw_products = mock_search_products(query)
    
    # Compile health rules if condition is specified
    rules = {}
    if condition:
        rules = generate_rules_from_condition(condition)
        
    scanned_products = []
    for prod in raw_products:
        scan = {"safety_tier": "A", "violations": [], "reason": "No health condition specified."}
        if rules:
            scan = scan_product(prod, rules)
        scanned_products.append({
            "product": prod,
            "scan": scan
        })
        
    ranked = rank_products(scanned_products, smart_optimize=smart_optimize, query=query)
    
    # Unwrap ranked results for API response
    result_list = [item["product"] for item in ranked]
    
    return Response({
        "query": query,
        "health_rules": rules,
        "results": result_list
    })

@api_view(['POST'])
def optimize_cart_view(request):
    """
    Endpoint: POST /api/optimize-cart/
    Body:
    {
      "shopping_list": "1L milk, peanut butter, organic oats", // or array
      "health_conditions": "Diabetes",
      "smart_optimize": true,
      "fallback_policy": "substitute" // or "skip"
    }
    """
    raw_list = request.data.get("shopping_list", "")
    conditions_str = request.data.get("health_conditions", "")
    smart_optimize = request.data.get("smart_optimize", True)
    fallback_policy = request.data.get("fallback_policy", "substitute") # 'substitute' or 'skip'
    gemini_api_key = request.data.get("gemini_api_key", None)
    dietary_checks = request.data.get("dietary_checks", True)
    
    # Convert shopping list to array of clean queries
    if isinstance(raw_list, list):
        item_queries = [x.strip() for x in raw_list if x.strip()]
    else:
        item_queries = parse_natural_language_list(raw_list)
        
    if not item_queries:
        return Response({"error": "Shopping list is empty"}, status=status.HTTP_400_BAD_REQUEST)
        
    # Try token authentication manually to support both guests and logged-in users
    from rest_framework.authentication import TokenAuthentication
    user = None
    try:
        auth = TokenAuthentication()
        user_auth = auth.authenticate(request)
        if user_auth:
            user = user_auth[0]
    except Exception:
        pass

    # Compile the dynamic health safety rules
    rules = {}
    if dietary_checks:
        if user and hasattr(user, 'profile') and user.profile.questionnaire_answers:
            profile = user.profile
            rules = {
                "avoid_ingredients": profile.avoid_ingredients,
                "severe_ingredients": profile.severe_ingredients,
                "explanation": profile.medical_history_book,
                "tier_b_rules": "",
                "api_key_active": False
            }
        elif conditions_str:
            rules = generate_rules_from_condition(conditions_str, api_key=gemini_api_key)
        else:
            rules = {"avoid_ingredients": [], "severe_ingredients": [], "explanation": "No specific restrictions.", "tier_b_rules": "", "api_key_active": False}
    else:
        rules = {
            "avoid_ingredients": [], 
            "severe_ingredients": [], 
            "explanation": "Dietary safety checks disabled by user.", 
            "tier_b_rules": "", 
            "api_key_active": False
        }
        
    # Process each item in list
    cart = []
    skipped_items = []
    agent_trace = []
    
    agent_trace.append(f"🤖 Initializing Blinkit Assistant Agent.")
    if conditions_str:
        agent_trace.append(f"📋 User entered health condition: '{conditions_str}'. Compiled avoid-list rules.")
        agent_trace.append(f"💡 LLM Rulebook: {rules.get('explanation')}")
    else:
        agent_trace.append(f"📋 No dietary constraints specified. Default settings loaded.")
        
    agent_trace.append(f"⚙️ Settings: Smart Optimization = {smart_optimize}, Out-of-Stock Fallback = {fallback_policy.capitalize()}.")
    agent_trace.append(f"🔍 Parsing shopping list: Found {len(item_queries)} items.")

    for raw_query in item_queries:
        agent_trace.append(f"--- Processing item request: '{raw_query}' ---")
        
        # Clean query (remove quantity terms like "1L", "500g" for better product lookup, but keep it in logs)
        search_query = re.sub(r'^\d+\s*(l|ml|g|kg|pcs|pc|units|unit|pack)\b', '', raw_query, flags=re.IGNORECASE).strip()
        
        agent_trace.append(f"🔎 Searching Blinkit catalog for '{search_query}'...")
        # Check if we should scrape live listings or fallback to mock
        try:
            from api.services.blinkit_scraper import scrape_live_blinkit_products
            results = scrape_live_blinkit_products(search_query)
        except Exception as scrap_err:
            print(f"Live scraper failed: {scrap_err}. Falling back to mock database.")
            results = []
            
        if not results:
            results = mock_search_products(search_query)
            
        if not results:
            agent_trace.append(f"❌ No product matches found in Blinkit catalog for '{search_query}'. Skipping.")
            skipped_items.append({
                "item": raw_query,
                "reason": "Product category unavailable in current inventory"
            })
            continue
            
        agent_trace.append(f"📦 Found {len(results)} brand variants. Running Two-Tier safety scan and price normalization...")
        
        scanned_results = []
        for prod in results:
            scan = scan_product(prod, rules)
            scanned_results.append({
                "product": prod,
                "scan": scan
            })
            
        # Rank the products (Safety Tier first, then Stock status, then User Query Match, then Value Index/Rating)
        ranked = rank_products(scanned_results, smart_optimize=smart_optimize, query=raw_query)
        
        # Find the best match
        best_match = None
        alternative_options = []
        
        for item in ranked:
            p = item["product"]
            if p["safety_tier"] in ["A", "B"]:
                alternative_options.append(p)
                
        if not alternative_options:
            agent_trace.append(f"❌ All {len(results)} available variants failed Tier C safety checks (severe allergen or ingredient violation). Blocked.")
            # Let's list the failed ones in the trace
            for r in ranked:
                agent_trace.append(f"   ↳ [Blocked] {r['product']['brand']} {r['product']['name']} - Violates rule: {r['product']['safety_reason']}")
                
            skipped_items.append({
                "item": raw_query,
                "reason": "All options violate health restrictions (Tier C Unsafe)"
            })
            continue
            
        # Select the top candidate (ranked highest based on safety and quality math)
        top_candidate = ranked[0]["product"]
        
        agent_trace.append(f"⚖️ Normalization and Quality Math results:")
        for r in ranked:
            p = r["product"]
            stock_str = "In Stock" if p["in_stock"] else "OUT OF STOCK"
            agent_trace.append(
                f"   ↳ {p['brand']} {p['name']} ({p['size_str']}) - ₹{p['price']} | "
                f"Unit: {p['unit_price']}/base | Score: {p['quality_score']}/100 | "
                f"Safety: Tier {p['safety_tier']} ({stock_str})"
            )
            
        # Stock Evaluation
        if top_candidate["in_stock"]:
            # If the best ranked candidate is in stock, add it!
            best_match = top_candidate
            if best_match["safety_tier"] == "A":
                agent_trace.append(f"✅ Selected {best_match['brand']} {best_match['name']} ({best_match['size_str']}) as 100% Safe (Tier A) and best value.")
            else:
                agent_trace.append(
                    f"⚠️ Selected {best_match['brand']} {best_match['name']} ({best_match['size_str']}) as Tier B compromise alternative. "
                    f"Warning: {best_match['safety_reason']}"
                )
        else:
            # The top ranked candidate is out of stock! Run Fallback logic.
            agent_trace.append(f"⏳ Preferred selection '{top_candidate['brand']} {top_candidate['name']}' is out of stock.")
            
            if fallback_policy == "skip":
                # Look for other brands in stock. If we skip, we only skip if no alternative is available or we reject compromises.
                # Wait, if preferred brand is out of stock, should we grab the next available brand?
                # The user setting "fallback_policy" specifies:
                # - "substitute": grab next available in-stock safe brand
                # - "skip": skip it entirely if preferred is out of stock
                agent_trace.append(f"🚫 Fallback policy is 'Skip'. Skipping '{raw_query}' due to out-of-stock preferred item.")
                skipped_items.append({
                    "item": raw_query,
                    "reason": f"Preferred item ({top_candidate['brand']} {top_candidate['name']}) is out of stock and policy is set to Skip"
                })
                continue
            else:
                # Try to find the next best in-stock brand that is Tier A or Tier B
                in_stock_alternatives = [p for p in alternative_options if p["in_stock"]]
                
                if in_stock_alternatives:
                    best_match = in_stock_alternatives[0]
                    # Log the substitution
                    agent_trace.append(
                        f"🔄 Substitution Triggered! Swapped out-of-stock '{top_candidate['brand']} {top_candidate['name']}' "
                        f"for in-stock alternative '{best_match['brand']} {best_match['name']}' ({best_match['size_str']})."
                    )
                    if best_match["safety_tier"] == "B":
                        agent_trace.append(
                            f"   ⚠️ Note: Alternate item is a Tier B Compromise. "
                            f"Warning: {best_match['safety_reason']}"
                        )
                else:
                    agent_trace.append(f"❌ All safe alternative variants are also out of stock.")
                    skipped_items.append({
                        "item": raw_query,
                        "reason": "All safe variants are out of stock"
                    })
                    continue
                    
        # Add to cart
        if best_match:
            # Gather other safe alternatives (Tier A or Tier B)
            alts = []
            for alt in alternative_options:
                if alt["id"] != best_match["id"]:
                    alts.append({
                        "name": alt["name"],
                        "brand": alt["brand"],
                        "price": alt["price"]
                    })
                    
            cart.append({
                "original_request": raw_query,
                "product_id": best_match["id"],
                "name": best_match["name"],
                "brand": best_match["brand"],
                "price": best_match["price"],
                "size_str": best_match["size_str"],
                "safety_tier": best_match["safety_tier"],
                "safety_reason": best_match["safety_reason"],
                "unit_price_info": f"{best_match['unit_price']} per {best_match['unit_label'].split('/')[-1]}",
                "quality_score": best_match["quality_score"],
                "quantity": 1,
                "alternatives": alts,
                "direct_add": not dietary_checks
            })
            
    # Calculate cart stats
    total_cost = sum(item["price"] * item["quantity"] for item in cart)
    
    # Calculate savings:
    # Compare selected items against the most expensive alternative in the same category
    # to show savings generated by smart optimization!
    savings = 0.0
    for cart_item in cart:
        # Find matches in raw products
        matching_prods = mock_search_products(cart_item["name"])
        if matching_prods:
            max_price = max(p["price"] for p in matching_prods)
            item_saving = max_price - cart_item["price"]
            if item_saving > 0:
                savings += item_saving
                
    agent_trace.append(f"🛒 Cart compiled successfully! Total items: {len(cart)}. Skipped: {len(skipped_items)}.")
    agent_trace.append(f"💰 Total Estimated Cost: ₹{total_cost}. Calculated savings: ₹{round(savings, 2)}.")
    agent_trace.append(f"🤖 Ready for user review.")
    
    return Response({
        "cart": cart,
        "skipped_items": skipped_items,
        "total_cost": round(total_cost, 2),
        "savings": round(savings, 2),
        "health_rules": rules,
        "agent_trace": agent_trace,
        "api_key_active": rules.get("api_key_active", False)
    }, status=status.HTTP_200_OK)

import subprocess
import json
import sys
import os

@api_view(['POST'])
def checkout_view(request):
    """
    Endpoint: POST /api/checkout/
    Confirms the cart transaction. Launches background browser automation.
    """
    cart = request.data.get("cart", [])
    if not cart:
        return Response({"error": "Cart is empty"}, status=status.HTTP_400_BAD_REQUEST)
        
    total = sum(item.get("price", 0) * item.get("quantity", 1) for item in cart)
    
    # Spawn a background subprocess to populate the actual Blinkit cart
    try:
        python_exe = sys.executable
        # Get path to run_automation.py relative to this views.py file
        script_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'services', 'run_automation.py')
        cart_json = json.dumps(cart)
        
        # Start subprocess without blocking the view execution
        subprocess.Popen([python_exe, script_path, cart_json])
    except Exception as e:
        print(f"Error spawning Playwright subprocess: {e}")
    
    return Response({
        "success": True,
        "message": "Cart approved and locked! Spawning browser assistant to build your Blinkit cart in real time.",
        "transaction_summary": {
            "total_items": len(cart),
            "final_amount": round(total, 2)
        }
    }, status=status.HTTP_200_OK)

@api_view(['POST'])
def register_view(request):
    username = request.data.get("username", "").strip()
    password = request.data.get("password", "").strip()
    email = request.data.get("email", "").strip()
    
    if not username or not password:
        return Response({"error": "Username and password are required"}, status=status.HTTP_400_BAD_REQUEST)
        
    if User.objects.filter(username=username).exists():
        return Response({"error": "Username already exists"}, status=status.HTTP_400_BAD_REQUEST)
        
    user = User.objects.create_user(username=username, password=password, email=email)
    profile = UserProfile.objects.create(user=user)
    token, _ = Token.objects.get_or_create(user=user)
    
    return Response({
        "token": token.key,
        "username": user.username,
        "whatsapp_connected": False,
        "message": "Registration successful!"
    }, status=status.HTTP_201_CREATED)

@api_view(['POST'])
def login_view(request):
    username = request.data.get("username", "").strip()
    password = request.data.get("password", "").strip()
    
    if not username or not password:
        return Response({"error": "Username and password are required"}, status=status.HTTP_400_BAD_REQUEST)
        
    user = authenticate(username=username, password=password)
    if not user:
        return Response({"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)
        
    token, _ = Token.objects.get_or_create(user=user)
    
    # Retrieve profile details if questionnaire is complete
    profile = getattr(user, 'profile', None)
    questionnaire_complete = False
    medical_history = ""
    whatsapp_connected = False
    if profile and profile.questionnaire_answers:
        questionnaire_complete = True
        medical_history = profile.medical_history_book
        whatsapp_connected = profile.whatsapp_connected
        
    return Response({
        "token": token.key,
        "username": user.username,
        "questionnaire_complete": questionnaire_complete,
        "medical_history": medical_history,
        "whatsapp_connected": whatsapp_connected,
        "message": "Login successful!"
    }, status=status.HTTP_200_OK)

@api_view(['GET', 'POST'])
def profile_view(request):
    # Retrieve user from token authentication
    from rest_framework.authentication import TokenAuthentication
    try:
        auth = TokenAuthentication()
        user_auth = auth.authenticate(request)
        if not user_auth:
            return Response({"error": "Authentication required"}, status=status.HTTP_401_UNAUTHORIZED)
        user = user_auth[0]
    except Exception as e:
        return Response({"error": f"Authentication failed: {str(e)}"}, status=status.HTTP_401_UNAUTHORIZED)
        
    profile, _ = UserProfile.objects.get_or_create(user=user)
    
    if request.method == 'GET':
        return Response({
            "username": user.username,
            "questionnaire_answers": profile.questionnaire_answers,
            "medical_history_book": profile.medical_history_book,
            "avoid_ingredients": profile.avoid_ingredients,
            "severe_ingredients": profile.severe_ingredients
        })
        
    elif request.method == 'POST':
        answers = request.data.get("questionnaire_answers", {})
        gemini_api_key = request.data.get("gemini_api_key", None)
        
        # Compile health string
        conditions_list = []
        # 1. Absolute Exclusions
        allergies = answers.get("allergies", [])
        for alg in allergies:
            conditions_list.append(f"{alg} Allergy")
        if answers.get("celiac"):
            conditions_list.append("Celiac Disease")
        if answers.get("lactose_intolerant"):
            conditions_list.append("Lactose Intolerance")
        # 2. Chronic Metabolic
        if answers.get("diabetes"):
            conditions_list.append("Diabetes")
        if answers.get("hypertension"):
            conditions_list.append("Hypertension")
        if answers.get("hyperlipidemia"):
            conditions_list.append("Hyperlipidemia")
        # 3. Advanced Internal
        if answers.get("kidney_disease"):
            conditions_list.append("Chronic Kidney Disease")
        if answers.get("gi_disorder"):
            conditions_list.append("Gastrointestinal Disorder (IBS/Reflux)")
        if answers.get("gout"):
            conditions_list.append("Gout")
        # 4. Critical Interactions
        if answers.get("blood_thinners"):
            conditions_list.append("taking blood thinners (Warfarin)")
        if answers.get("statins"):
            conditions_list.append("taking cholesterol statins")
        if answers.get("ace_inhibitors"):
            conditions_list.append("taking blood pressure ACE Inhibitors")
            
        conditions_str = ", ".join(conditions_list)
        
        # Generate rules
        rules = {}
        if conditions_str:
            rules = generate_rules_from_condition(conditions_str, api_key=gemini_api_key)
        else:
            rules = {
                "avoid_ingredients": [],
                "severe_ingredients": [],
                "explanation": "No medical constraints or history defined.",
                "tier_b_rules": "",
                "api_key_active": False
            }
            
        # Save to profile
        profile.questionnaire_answers = answers
        profile.medical_history_book = rules.get("explanation", "Compiled health profile.")
        profile.avoid_ingredients = rules.get("avoid_ingredients", [])
        profile.severe_ingredients = rules.get("severe_ingredients", [])
        profile.save()
        
        return Response({
            "message": "Medical Profile / History Book compiled successfully!",
            "questionnaire_answers": profile.questionnaire_answers,
            "medical_history_book": profile.medical_history_book,
            "avoid_ingredients": profile.avoid_ingredients,
            "severe_ingredients": profile.severe_ingredients
        }, status=status.HTTP_200_OK)

@api_view(['POST'])
def connect_whatsapp_view(request):
    from rest_framework.authentication import TokenAuthentication
    from api.services.whatsapp_service import send_whatsapp_message
    
    try:
        auth = TokenAuthentication()
        user_auth = auth.authenticate(request)
        if not user_auth:
            return Response({"error": "Authentication required"}, status=status.HTTP_401_UNAUTHORIZED)
        user = user_auth[0]
    except Exception as e:
        return Response({"error": f"Authentication failed: {str(e)}"}, status=status.HTTP_401_UNAUTHORIZED)
        
    whatsapp_number = request.data.get("whatsapp_number", "").strip()
    if not whatsapp_number:
        return Response({"error": "WhatsApp number is required"}, status=status.HTTP_400_BAD_REQUEST)
        
    profile, _ = UserProfile.objects.get_or_create(user=user)
    profile.whatsapp_number = whatsapp_number
    profile.whatsapp_connected = True
    profile.save()
    
    # Send confirmation message
    welcome_text = (
        f"🌟 Welcome to Blinkit Guard, {user.username}!\n\n"
        f"Your account is now linked. You can DM me your shopping list anytime "
        f"(e.g., '1L cow milk, good day biscuits, lays blue pack').\n\n"
        f"I will check it against your saved Medical History Book, optimize the brands/pricing, "
        f"build your cart, and send you the direct payment checkout link!"
    )
    send_whatsapp_message(whatsapp_number, welcome_text)
    
    return Response({
        "message": "WhatsApp number connected and verified successfully!",
        "whatsapp_number": whatsapp_number,
        "whatsapp_connected": True
    }, status=status.HTTP_200_OK)

from django.views.decorators.csrf import csrf_exempt

@csrf_exempt
@api_view(['POST'])
def whatsapp_webhook_view(request):
    from api.services.whatsapp_service import send_whatsapp_message
    import json
    import subprocess
    import sys
    import os
    
    # Twilio sends data as URL-encoded form parameters
    from_num = request.data.get("From", "") or request.POST.get("From", "")
    body_text = request.data.get("Body", "") or request.POST.get("Body", "")
    
    if not from_num or not body_text:
        return Response({"error": "Missing From or Body parameter"}, status=status.HTTP_400_BAD_REQUEST)
        
    print(f"Webhook Received: From={from_num}, Msg={body_text}")
    
    # Extract phone digits to match
    clean_digits = "".join(filter(str.isdigit, from_num))
    
    # Find user profile
    # Match the last 10 digits to bypass country code differences (+91 vs 91 vs 0)
    profile = None
    profiles = UserProfile.objects.all()
    for p in profiles:
        p_digits = "".join(filter(str.isdigit, p.whatsapp_number))
        if p_digits and clean_digits.endswith(p_digits[-10:]):
            profile = p
            break
            
    if not profile:
        err_msg = (
            "⚠️ Blinkit Guard: We couldn't find a medical profile linked to this number.\n\n"
            "Please log in to http://localhost:5173 on your computer or phone and connect this WhatsApp number first!"
        )
        send_whatsapp_message(from_num, err_msg)
        return Response({"status": "user_not_found"}, status=status.HTTP_200_OK)
        
    user = profile.user
    send_whatsapp_message(from_num, f"🤖 Processing shopping list for {user.username}... Running dietary safety check.")
    
    # Parse shopping list
    item_queries = parse_natural_language_list(body_text)
    if not item_queries:
        send_whatsapp_message(from_num, "❌ Your shopping list seems empty. Please text a clear list of items.")
        return Response({"status": "empty_list"}, status=status.HTTP_200_OK)
        
    # Get profile's health rules
    rules = {
        "avoid_ingredients": profile.avoid_ingredients,
        "severe_ingredients": profile.severe_ingredients,
        "explanation": profile.medical_history_book,
        "tier_b_rules": "",
        "api_key_active": False
    }
    
    # Run cart optimization
    cart = []
    skipped_items = []
    
    for raw_query in item_queries:
        search_query = re.sub(r'^\d+\s*(l|ml|g|kg|pcs|pc|units|unit|pack)\b', '', raw_query, flags=re.IGNORECASE).strip()
        
        # Scrape or fallback to mock
        try:
            from api.services.blinkit_scraper import scrape_live_blinkit_products
            results = scrape_live_blinkit_products(search_query)
        except Exception:
            results = []
            
        if not results:
            results = mock_search_products(search_query)
            
        if not results:
            continue
            
        # Scan products against user rules
        safe_candidates = []
        for prod in results:
            scan = scan_product(prod, rules)
            tier = scan.get("safety_tier", "A")
            if tier != "C": # Only allow Tier A and Tier B
                safe_candidates.append({
                    "product": prod,
                    "scan": scan
                })
                
        if not safe_candidates:
            skipped_items.append({"original_request": raw_query, "reason": "No safe alternative brands found in inventory."})
            continue
            
        # Rank safe candidates
        ranked = rank_products(safe_candidates, raw_query)
        best_match = ranked[0]["product"]
        
        # Add to cart
        cart.append({
            "product_id": best_match["id"],
            "name": best_match["name"],
            "brand": best_match["brand"],
            "price": best_match["price"],
            "size_str": best_match["size_str"],
            "quantity": 1
        })
        
    if not cart:
        no_items_msg = (
            "❌ Optimization complete: All items on your list violated your safety restrictions, "
            "and no safe in-stock alternatives were found."
        )
        send_whatsapp_message(from_num, no_items_msg)
        return Response({"status": "no_safe_items"}, status=status.HTTP_200_OK)
        
    # Launch Playwright synchronously in headless mode
    send_whatsapp_message(from_num, f"🛒 Populating your Blinkit cart with {len(cart)} safe items... Spawning browser assistant.")
    
    try:
        python_exe = sys.executable
        script_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'services', 'run_automation.py')
        cart_json = json.dumps(cart)
        
        # Execute synchronously
        subprocess.run([python_exe, script_path, cart_json, '--headless'], timeout=90)
        
        # Read the generated URL
        temp_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'services', 'checkout_link_temp.txt')
        checkout_url = "https://blinkit.com/checkout"
        if os.path.exists(temp_path):
            with open(temp_path, 'r', encoding='utf-8') as f:
                checkout_url = f.read().strip()
            try:
                os.remove(temp_path)
            except Exception:
                pass
                
        # Send payment link to WhatsApp
        success_msg = f"✅ Cart compiled successfully for {user.username}!\n\n"
        success_msg += "📦 Items added:\n"
        for idx, item in enumerate(cart):
            success_msg += f"- {item['brand']} {item['name']} (₹{item['price']})\n"
            
        if skipped_items:
            success_msg += "\n⚠️ Skipped due to medical constraints:\n"
            for sk in skipped_items:
                success_msg += f"- {sk['original_request']} ({sk['reason']})\n"
                
        success_msg += f"\n🔗 Tap this payment link to complete order on Blinkit:\n{checkout_url}"
        send_whatsapp_message(from_num, success_msg)
        
    except Exception as run_err:
        print(f"Webhook Playwright launch failed: {run_err}")
        send_whatsapp_message(from_num, f"❌ Playwright cart builder timed out or failed. You can view your cart directly at: https://blinkit.com/checkout")
        
    return Response({"status": "success"}, status=status.HTTP_200_OK)
