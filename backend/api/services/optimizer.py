# backend/api/services/optimizer.py

def normalize_unit_size(size_val: float, size_unit: str) -> tuple[float, str]:
    """
    Standardizes units to base 'g' (grams), 'ml' (milliliters), or 'unit' (count).
    Returns (normalized_value, base_unit).
    """
    unit_lower = size_unit.strip().lower()
    
    if unit_lower in ["l", "liter", "liters", "litre", "litres"]:
        return size_val * 1000.0, "ml"
    elif unit_lower in ["kg", "kilogram", "kilograms"]:
        return size_val * 1000.0, "g"
    elif unit_lower in ["ml", "milliliter", "milliliters"]:
        return size_val, "ml"
    elif unit_lower in ["g", "gram", "grams"]:
        return size_val, "g"
    else:
        return size_val, "unit"

def calculate_unit_price(price: float, size_val: float, size_unit: str) -> tuple[float, str]:
    """
    Calculates price per base unit (e.g. ₹/gram, ₹/ml, ₹/unit).
    Returns (unit_price, base_unit_label).
    """
    base_val, base_unit = normalize_unit_size(size_val, size_unit)
    if base_val <= 0:
        return 0.0, f"₹/{base_unit}"
    
    unit_price = price / base_val
    return round(unit_price, 4), f"₹/{base_unit}"

def calculate_quality_score(rating: float, delivery_speed_mins: int, is_bestseller: bool) -> float:
    """
    Calculates a 0-100 Quality Score:
      - Customer Rating: up to 75 points (rating * 15)
      - Delivery Speed: up to 15 points (canned at 60 mins: max(0, (60 - mins)/60) * 15)
      - Bestseller status: 10 points
    """
    rating_score = rating * 15.0  # Capped at 5.0 * 15 = 75
    
    # Speed score: 10 min delivery -> 12.5 pts, 60+ min delivery -> 0 pts
    speed_factor = max(0.0, (60.0 - float(delivery_speed_mins)) / 60.0)
    speed_score = speed_factor * 15.0
    
    bestseller_score = 10.0 if is_bestseller else 0.0
    
    total_score = rating_score + speed_score + bestseller_score
    return round(total_score, 1)

def rank_products(products_with_scans: list[dict], smart_optimize: bool = True, query: str = None) -> list[dict]:
    """
    Ranks products based on safety, query relevance (brand/flavor match), quality, and cost-effectiveness.
    - Tier A (Safe) always outranks Tier B (Compromise).
    - Tier C (Unsafe) is filtered out or ranked last.
    - If a specific brand or flavor keyword is in the user's query, it gets a heavy rank boost.
    - If smart_optimize is enabled, we sort by Value Index: Quality Score / Unit Price.
    - Otherwise, we sort by customer rating.
    """
    ranked = []
    
    for item in products_with_scans:
        prod = item["product"]
        scan = item["scan"]
        
        # Calculate pricing details
        u_price, u_unit = calculate_unit_price(prod["price"], prod["size_val"], prod["size_unit"])
        q_score = calculate_quality_score(prod["rating"], prod["delivery_speed_mins"], prod["is_bestseller"])
        
        # Value index: Quality / Unit Price (higher is better)
        # Avoid division by zero
        value_index = q_score / (u_price * 100.0) if u_price > 0 else 0.0
        
        # Query Match Boost
        match_weight = 0.0
        if query:
            import re
            q_clean = query.lower()
            p_name_clean = prod["name"].lower()
            p_brand_clean = prod["brand"].lower()
            
            # 1. Brand match boost (e.g. user typed "lays" and brand is "Lays")
            if p_brand_clean in q_clean:
                match_weight += 500.0
                
            # 2. Flavor / Variant keyword matches
            q_words = set(re.findall(r'\w+', q_clean))
            stop_words = {"1l", "500g", "250ml", "1kg", "and", "or", "with", "pack", "pcs", "blue", "one", "organic", "fresh", "premium"}
            q_keywords = q_words - stop_words
            
            keyword_matches = sum(1 for kw in q_keywords if kw in p_name_clean)
            match_weight += keyword_matches * 50.0
            
        extended_prod = prod.copy()
        extended_prod.update({
            "unit_price": u_price,
            "unit_label": u_unit,
            "quality_score": q_score,
            "value_index": round(value_index, 2),
            "match_weight": match_weight,
            "safety_tier": scan["safety_tier"],
            "violations": scan["violations"],
            "safety_reason": scan["reason"]
        })
        
        ranked.append({
            "product": extended_prod,
            "scan": scan
        })
        
    # Sorting key:
    # 1. Safety Tier: A > B > C (Tier C is blocked from adding, but sorted last)
    # 2. Stock availability: In stock > Out of stock
    # 3. Query match weight (how well product matches requested brand/variant keywords)
    # 4. If smart_optimize: Value Index. If not: Rating
    def get_sort_key(item):
        p = item["product"]
        
        tier_weight = 3 if p["safety_tier"] == "A" else (2 if p["safety_tier"] == "B" else 1)
        stock_weight = 1 if p["in_stock"] else 0
        m_weight = p.get("match_weight", 0.0)
        optimize_weight = p["value_index"] if smart_optimize else p["rating"]
        
        return (tier_weight, stock_weight, m_weight, optimize_weight)
        
    ranked.sort(key=get_sort_key, reverse=True)
    return ranked
