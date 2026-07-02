# backend/api/services/dietary_scanner.py
import re
import os
from google import genai
from google.genai import types

# Pre-defined local rules library (Fallback and deterministic match)
DISEASE_RULES = {
    "diabetes": {
        "avoid_ingredients": [
            "sugar", "sucrose", "maltodextrin", "high fructose corn syrup", 
            "high-fructose corn syrup", "hfcs", "invert sugar syrup", "invert sugar", 
            "dextrose", "glucose syrup", "corn syrup", "honey", "maple syrup", 
            "malt extract", "maida", "refined wheat flour", "fructose",
            "aspartame", "acesulfame potassium", "sucralose", "saccharin", "artificial sweetener"
        ],
        "explanation": "For diabetes, you must avoid added sugars, refined flour (maida), high-glycemic sweeteners, and artificial sweeteners (like aspartame) which can negatively impact insulin sensitivity and blood glucose management.",
        "tier_b_rules": "Products containing Stevia, natural fruit juices with under 5g sugar per 100g, or low levels of wheat flour can be accepted as a less-safe fallback (Tier B) if 100% sugar-free options are out of stock.",
        "severe_ingredients": ["sugar", "high fructose corn syrup", "hfcs", "dextrose", "invert sugar syrup", "glucose syrup", "aspartame", "acesulfame potassium"]
    },
    "hypertension": {
        "avoid_ingredients": [
            "salt", "sodium", "monosodium glutamate", "msg", "sodium benzoate", 
            "sodium bicarbonate", "sodium carbonate", "baking powder", "iodized salt"
        ],
        "explanation": "For hypertension, sodium intake must be restricted to manage blood pressure. Added salt, MSG, and sodium-based preservatives are key items to avoid.",
        "tier_b_rules": "Products containing moderate sodium (between 100mg and 300mg per 100g) such as buttermilk, bread, or packaged grains, can be accepted as Tier B fallbacks if sodium-free items are unavailable.",
        "severe_ingredients": ["monosodium glutamate", "msg", "salt", "iodized salt"]
    },
    "celiac disease": {
        "avoid_ingredients": [
            "wheat", "barley", "rye", "gluten", "maida", "refined wheat flour", 
            "semolina", "suji", "spelt", "wheat starch", "wheat flour", "atta", "whole wheat flour"
        ],
        "explanation": "Celiac disease is a severe autoimmune response to gluten. You must strictly avoid wheat, barley, rye, and any gluten derivatives.",
        "tier_b_rules": "Products containing oats that warn 'may contain traces of gluten/wheat' (due to shared facilities) can be a Tier B compromise, but direct wheat-based products remain Tier C (Unsafe).",
        "severe_ingredients": ["wheat", "barley", "rye", "gluten", "maida", "refined wheat flour", "semolina", "wheat flour", "atta"]
    },
    "lactose intolerance": {
        "avoid_ingredients": [
            "milk", "butter", "cheese", "cream", "whey", "lactose", "casein", 
            "ghee", "curd", "yogurt", "milk solids", "buttermilk"
        ],
        "explanation": "Lactose intolerance prevents digestion of lactose (milk sugar). Dairy products and dairy-derived ingredients must be avoided.",
        "tier_b_rules": "Products with trace dairy solids deep down the list or warnings of cross-contamination can be accepted as Tier B compromises if no plant-based alternatives are available.",
        "severe_ingredients": ["milk", "butter", "cheese", "cream", "lactose", "ghee", "curd", "yogurt"]
    },
    "nut allergy": {
        "avoid_ingredients": [
            "peanut", "almond", "cashew", "walnut", "pistachio", "hazelnut", 
            "peanuts", "almonds", "cashews", "walnuts", "nuts"
        ],
        "explanation": "Nut allergies can cause life-threatening anaphylactic reactions. You must avoid peanuts and tree nuts.",
        "tier_b_rules": "Products with a 'may contain traces of nuts' warning due to shared lines can be a Tier B compromise if absolutely necessary, but actual nut ingredients are strictly Tier C.",
        "severe_ingredients": ["peanut", "almond", "cashew", "walnut", "pistachio", "hazelnut", "peanuts", "almonds", "cashews"]
    },
    "rheumatoid arthritis": {
        "avoid_ingredients": [
            "sugar", "sucrose", "maltodextrin", "high fructose corn syrup", 
            "high-fructose corn syrup", "hfcs", "invert sugar syrup", "invert sugar", 
            "dextrose", "glucose syrup", "corn syrup", "maida", "refined wheat flour", 
            "wheat", "barley", "rye", "gluten", "hydrogenated vegetable oil", 
            "partially hydrogenated oil", "palm oil"
        ],
        "explanation": "For Rheumatoid Arthritis, you must avoid added sugars, refined flour (maida), gluten (wheat/barley/rye), and trans fats (hydrogenated oils) because they trigger systemic inflammatory processes and worsen autoimmune symptoms.",
        "tier_b_rules": "Products containing traces of wheat or low sugar may be used as a less-safe fallback if clean brands are out of stock, but direct added sugars and trans fats must be avoided.",
        "severe_ingredients": ["sugar", "high fructose corn syrup", "hfcs", "hydrogenated vegetable oil", "maida"]
    },
    "gout": {
        "avoid_ingredients": [
            "yeast", "yeast extract", "sugar", "sucrose", "high fructose corn syrup", 
            "high-fructose corn syrup", "hfcs", "invert sugar", "fructose", "cocoa", 
            "caffeine", "alcohol"
        ],
        "explanation": "For Gout, you must avoid high-purine and high-fructose elements like yeast, added sugars, high-fructose corn syrup, and caffeine which elevate uric acid levels and trigger painful flares.",
        "tier_b_rules": "If yeast-free products are unavailable, trace amounts of yeast in standard bread are acceptable fallbacks, but high added sugars/fructose are blocked.",
        "severe_ingredients": ["yeast", "high fructose corn syrup", "hfcs", "fructose"]
    },
    "gerd": {
        "avoid_ingredients": [
            "citric acid", "caffeine", "cocoa powder", "chocolate", "peppermint", 
            "mint", "palm oil", "hydrogenated oil"
        ],
        "explanation": "For GERD / Acid Reflux, avoid triggers that relax the lower esophageal sphincter or irritate the esophagus, including caffeine, chocolate (cocoa), citric acid, and high fat trans-fats.",
        "tier_b_rules": "Select low fat alternatives with minor citric acid if reflux-safe options are out of stock.",
        "severe_ingredients": ["citric acid", "caffeine", "chocolate", "cocoa powder"]
    },
    "soy allergy": {
        "avoid_ingredients": ["soy", "soybeans", "soy solids", "soy lecithin", "soybean oil", "edamame"],
        "explanation": "For Soy Allergy, avoid all soybeans and soy-derived ingredients, including soy lecithin and soybean oils, which can trigger allergic reactions.",
        "tier_b_rules": "If soy-free chocolate or cookies are out of stock, products containing very minor trace warnings (may contain soy) can serve as compromises, but direct soy lecithin is blocked.",
        "severe_ingredients": ["soy", "soybeans", "soy lecithin"]
    },
    "egg allergy": {
        "avoid_ingredients": ["egg", "eggs", "albumen", "yolk", "egg solids"],
        "explanation": "For Egg Allergy, avoid all egg proteins and egg-derived ingredients to prevent allergic reactions.",
        "tier_b_rules": "Trace warnings can serve as compromises if egg-free certified brands are out of stock.",
        "severe_ingredients": ["egg", "eggs", "albumen"]
    }
}

# Synonyms for easy matching
SYNONYMS = {
    "celiac": "celiac disease",
    "gluten": "celiac disease",
    "high blood pressure": "hypertension",
    "bp": "hypertension",
    "diabetic": "diabetes",
    "sugar": "diabetes",
    "dairy": "lactose intolerance",
    "milk allergy": "lactose intolerance",
    "nuts": "nut allergy",
    "arthritis": "rheumatoid arthritis",
    "rheumatoid": "rheumatoid arthritis",
    "gout": "gout",
    "acid reflux": "gerd",
    "reflux": "gerd",
    "gerd": "gerd",
    "soy": "soy allergy",
    "egg": "egg allergy"
}

# Category to raw ingredient packaging terms expansion mapping
INGREDIENT_EXPANSION = {
    "added sugars": [
        "sugar", "sucrose", "dextrose", "fructose", "invert sugar syrup", 
        "invert sugar", "glucose syrup", "honey", "corn syrup", "maltodextrin", 
        "high fructose corn syrup", "high-fructose corn syrup", "hfcs", "malt extract", 
        "glucose", "maple syrup"
    ],
    "added sugar": [
        "sugar", "sucrose", "dextrose", "fructose", "invert sugar syrup", 
        "invert sugar", "glucose syrup", "honey", "corn syrup", "maltodextrin", 
        "high fructose corn syrup", "high-fructose corn syrup", "hfcs", "malt extract", 
        "glucose", "maple syrup"
    ],
    "sugar": [
        "sugar", "sucrose", "dextrose", "fructose", "invert sugar syrup", 
        "invert sugar", "glucose syrup", "honey", "corn syrup", "maltodextrin", 
        "high fructose corn syrup", "high-fructose corn syrup", "hfcs", "malt extract", 
        "glucose"
    ],
    "refined grains": [
        "maida", "refined wheat flour", "semolina", "suji", "refined flour", 
        "white flour", "wheat flour"
    ],
    "refined grain": [
        "maida", "refined wheat flour", "semolina", "suji", "refined flour", 
        "white flour", "wheat flour"
    ],
    "refined wheat flour": ["maida", "refined wheat flour", "refined flour", "white flour"],
    "trans fats": [
        "hydrogenated vegetable oil", "partially hydrogenated oil", 
        "hydrogenated oil", "margarine", "shortening"
    ],
    "trans fat": [
        "hydrogenated vegetable oil", "partially hydrogenated oil", 
        "hydrogenated oil", "margarine", "shortening"
    ],
    "hydrogenated oil": ["hydrogenated vegetable oil", "partially hydrogenated oil", "hydrogenated oil"],
    "saturated fats": [
        "palm oil", "butter", "cream", "lard", "hydrogenated vegetable oil", 
        "coconut oil", "palm kernel oil"
    ],
    "saturated fat": [
        "palm oil", "butter", "cream", "lard", "hydrogenated vegetable oil", 
        "coconut oil", "palm kernel oil"
    ],
    "dairy": [
        "milk", "butter", "cheese", "cream", "whey", "lactose", "casein", 
        "ghee", "curd", "yogurt", "milk solids", "buttermilk"
    ],
    "gluten": [
        "wheat", "barley", "rye", "gluten", "maida", "refined wheat flour", 
        "semolina", "suji", "atta", "wheat flour", "whole wheat flour"
    ],
    "sugary drinks": [
        "sugar", "high fructose corn syrup", "hfcs", "sucrose", "sweetener", 
        "aspartame", "acesulfame potassium", "sucralose", "saccharin"
    ],
    "sugary drink": [
        "sugar", "high fructose corn syrup", "hfcs", "sucrose", "sweetener", 
        "aspartame", "acesulfame potassium", "sucralose", "saccharin"
    ],
    "artificial sweeteners": ["aspartame", "acesulfame potassium", "sucralose", "saccharin", "artificial sweetener", "sweetener"],
    "artificial sweetener": ["aspartame", "acesulfame potassium", "sucralose", "saccharin", "artificial sweetener", "sweetener"]
}

def expand_ingredient_list(ingredients_list: list) -> list:
    """
    Expands high level categories (e.g. 'added sugars') into specific raw ingredient packaging synonyms.
    """
    expanded = set()
    for item in ingredients_list:
        expanded.add(item.lower().strip())
        item_lower = item.lower().strip()
        # Direct lookup
        if item_lower in INGREDIENT_EXPANSION:
            expanded.update(INGREDIENT_EXPANSION[item_lower])
        # Phrase search fallback
        for cat, synonyms in INGREDIENT_EXPANSION.items():
            if cat in item_lower:
                expanded.update(synonyms)
    return list(expanded)

def generate_rules_from_condition(condition_str: str, api_key: str = None) -> dict:
    """
    Compiles safety guidelines for the health condition.
    Attempts to call Gemini API if key is present; otherwise uses local medical rules.
    """
    clean_cond = condition_str.strip().lower()
    
    # Check synonyms
    matched_key = clean_cond
    for syn, target in SYNONYMS.items():
        if syn in clean_cond:
            matched_key = target
            break
            
    # Try Gemini API if key is present
    effective_api_key = api_key or os.environ.get("GEMINI_API_KEY")
    rules = {}
    
    if effective_api_key:
        try:
            client = genai.Client(api_key=effective_api_key)
            prompt = f"""
            Analyze the following health issue/disease: "{condition_str}".
            Provide a list of specific food/grocery ingredients that a person with this condition must avoid,
            a short medical explanation of why, and rules for a compromise (less-safe alternative) 
            if a 100% safe product is out of stock.
            
            Return the output strictly in the following JSON format:
            {{
                "condition": "{condition_str}",
                "avoid_ingredients": ["ingredient1", "ingredient2"],
                "severe_ingredients": ["severe_ingredient1", "severe_ingredient2"],
                "explanation": "Brief explanation",
                "tier_b_rules": "Compromise rules explanation"
            }}
            Ensure all ingredients are in lowercase and are single words or short phrases.
            Do not include any other text, markdown formatting, or code blocks except the JSON itself.
            """
            
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json"
                )
            )
            
            # Simple clean up of code block indicators if any
            text = response.text.strip()
            if text.startswith("```json"):
                text = text[7:]
            if text.endswith("```"):
                text = text[:-3]
            text = text.strip()
            
            import json
            data = json.loads(text)
            
            # Ensure keys exist
            if "avoid_ingredients" in data and "explanation" in data:
                # Add default severe ingredients if not generated
                if "severe_ingredients" not in data:
                    data["severe_ingredients"] = data["avoid_ingredients"][:3]
                rules = {
                    "avoid_ingredients": [x.lower() for x in data["avoid_ingredients"]],
                    "severe_ingredients": [x.lower() for x in data.get("severe_ingredients", [])],
                    "explanation": data["explanation"],
                    "tier_b_rules": data.get("tier_b_rules", "If no safe option is available, select a mild alternative rather than skipping."),
                    "api_key_active": True
                }
        except Exception as e:
            # Silently fallback to local database on API error
            pass
            
    # Local fallback
    if not rules:
        if matched_key in DISEASE_RULES:
            rules = DISEASE_RULES[matched_key].copy()
            rules["api_key_active"] = False
        else:
            # Generic rule builder for unrecognized conditions
            rules = {
                "avoid_ingredients": [clean_cond],
                "severe_ingredients": [clean_cond],
                "explanation": f"For {condition_str}, you should avoid items containing {condition_str} or elements that trigger symptoms.",
                "tier_b_rules": "If a certified product is not available, choose items with no direct ingredients of concern, even if they have trace facility warnings.",
                "api_key_active": False
            }
            
    # Apply category synonyms expansion map
    rules["avoid_ingredients"] = expand_ingredient_list(rules.get("avoid_ingredients", []))
    rules["severe_ingredients"] = expand_ingredient_list(rules.get("severe_ingredients", []))
    
    return rules

def scan_product(product: dict, rules: dict) -> dict:
    """
    Scans a product against the compiled rules.
    Returns:
      {
        "safety_tier": "A" (100% Safe) / "B" (Less Safe Compromise) / "C" (Unsafe),
        "violations": ["list of violated ingredients"],
        "is_trace_only": True/False,
        "reason": "Explanation of safety rating"
      }
    """
    ingredients = product.get("ingredients_str", "").lower()
    badges = [b.lower() for b in product.get("front_of_pack_badges", [])]
    avoid_list = rules.get("avoid_ingredients", [])
    severe_list = rules.get("severe_ingredients", [])
    
    # Check Front of Pack Badges first (Tier 1)
    # E.g. If gluten free is required and product has "certified gluten-free" badge, it's highly positive
    # E.g. If vegan is required and has "certified vegan", it's positive.
    
    # Find all matches in ingredients string
    direct_violations = []
    trace_violations = []
    
    # We split ingredients into Core Ingredients and Trace Warnings (May contain...)
    # Look for parenthetical statements about traces or shared facilities
    trace_patterns = [
        r"may contain traces of ([^.)]*)",
        r"may contain ([^.)]*)",
        r"processed in a facility that also processes ([^.)]*)",
        r"shared facility warning:? ([^.)]*)"
    ]
    
    trace_sections = []
    for pattern in trace_patterns:
        matches = re.findall(pattern, ingredients)
        for m in matches:
            trace_sections.append(m)
            
    # Clean core ingredients by removing the trace warning phrases to prevent double matching
    core_ingredients = ingredients
    for pattern in trace_patterns:
        core_ingredients = re.sub(pattern, "", core_ingredients)
        
    # Check each avoid term
    for term in avoid_list:
        # Check in core ingredients with word boundary
        pattern = r'\b' + re.escape(term) + r'\b'
        if re.search(pattern, core_ingredients):
            direct_violations.append(term)
        else:
            # Check in trace warnings
            for section in trace_sections:
                if re.search(r'\b' + re.escape(term) + r'\b', section):
                    trace_violations.append(term)
                    
    # Special Nutritional Scans:
    # E.g. for Diabetes, check sugar levels in nutritional info
    sugar_val = product.get("nutritional_info", {}).get("sugar_g_per_100g", 0)
    sodium_val = product.get("nutritional_info", {}).get("sodium_mg_per_100g", 0)
    
    # Diabetes specific sugar scan
    is_diabetic_scan = any(x in ["sugar", "maltodextrin", "invert sugar syrup"] for x in avoid_list)
    if is_diabetic_scan:
        # If sugar content is high (e.g. > 10g per 100g), it's a severe violation
        if sugar_val >= 10.0:
            if "added sugar" not in direct_violations:
                direct_violations.append(f"high sugar ({sugar_val}g/100g)")
        # If sugar content is moderate (e.g. > 0g and < 10g), it's a trace/moderate violation
        elif sugar_val > 0.0:
            if "moderate sugar" not in trace_violations and "added sugar" not in direct_violations:
                trace_violations.append(f"moderate sugar ({sugar_val}g/100g)")
                
    # Hypertension specific sodium scan
    is_sodium_scan = "salt" in avoid_list or "sodium" in avoid_list
    if is_sodium_scan:
        if sodium_val >= 350.0: # High Sodium
            if "high sodium" not in direct_violations:
                direct_violations.append(f"high sodium ({sodium_val}mg/100g)")
        elif sodium_val >= 100.0: # Moderate Sodium
            if "moderate sodium" not in trace_violations and "high sodium" not in direct_violations:
                trace_violations.append(f"moderate sodium ({sodium_val}mg/100g)")

    # Decide Safety Tier
    # Tier C (Unsafe): Has severe direct violations
    has_severe_direct = any(term in severe_list for term in direct_violations)
    # If it fails basic strict parameters (e.g. wheat in Celiac, peanuts in Nut Allergy) -> Tier C
    if direct_violations and (has_severe_direct or len(direct_violations) > 1):
        return {
            "safety_tier": "C",
            "violations": direct_violations + trace_violations,
            "is_trace_only": False,
            "reason": f"Unsafe (Tier C): Contains direct ingredients of concern: {', '.join(direct_violations)}."
        }
    
    # Tier B (Less Safe / Compromise):
    # Only trace violations, or minor violations (like moderate sugar, low-sodium warnings, or single non-severe avoid list item)
    if direct_violations or trace_violations:
        violations = direct_violations + trace_violations
        reason_list = []
        if direct_violations:
            reason_list.append(f"contains minor ingredients: {', '.join(direct_violations)}")
        if trace_violations:
            reason_list.append(f"has trace warnings: {', '.join(trace_violations)}")
        return {
            "safety_tier": "B",
            "violations": violations,
            "is_trace_only": len(direct_violations) == 0,
            "reason": f"Less Safe (Tier B - Compromise): " + " and ".join(reason_list) + "."
        }
        
    # Tier A (100% Safe): Zero violations, completely clean
    return {
        "safety_tier": "A",
        "violations": [],
        "is_trace_only": False,
        "reason": "100% Safe (Tier A): Passes all ingredient scans and nutritional checks."
    }
