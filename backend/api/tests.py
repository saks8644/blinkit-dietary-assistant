# backend/api/tests.py
from django.test import TestCase
from api.views import parse_natural_language_list
from api.services.dietary_scanner import generate_rules_from_condition, scan_product
from api.services.optimizer import calculate_unit_price, calculate_quality_score, rank_products

class BlinkitAgentTestCase(TestCase):
    
    def test_list_parsing(self):
        """Tests that natural language list parser splits items correctly."""
        input_str = "1L whole milk, Pintola peanut butter and organic rolled oats; gluten-free cookies\nbrown bread"
        parsed = parse_natural_language_list(input_str)
        
        self.assertIn("1L whole milk", parsed)
        self.assertIn("Pintola peanut butter", parsed)
        self.assertIn("organic rolled oats", parsed)
        self.assertIn("gluten-free cookies", parsed)
        self.assertIn("brown bread", parsed)
        self.assertEqual(len(parsed), 5)

    def test_dietary_rules_generator(self):
        """Tests that health conditions translate to correct avoid-lists."""
        diabetic_rules = generate_rules_from_condition("Diabetes")
        self.assertIn("sugar", diabetic_rules["avoid_ingredients"])
        self.assertIn("maltodextrin", diabetic_rules["avoid_ingredients"])
        
        celiac_rules = generate_rules_from_condition("Celiac Disease")
        self.assertIn("wheat", celiac_rules["avoid_ingredients"])
        self.assertIn("gluten", celiac_rules["avoid_ingredients"])

    def test_two_tier_scan_classification(self):
        """Tests Tier A, B, and C safety classifications on ingredients."""
        celiac_rules = generate_rules_from_condition("Celiac Disease")
        
        # Test Tier A: Clean product
        clean_product = {
            "name": "Gluten Free Bread",
            "ingredients_str": "Rice flour, tapioca starch, water, yeast, salt",
            "front_of_pack_badges": ["Certified Gluten-Free"],
            "nutritional_info": {"sugar_g_per_100g": 0, "sodium_mg_per_100g": 200}
        }
        scan_a = scan_product(clean_product, celiac_rules)
        self.assertEqual(scan_a["safety_tier"], "A")
        
        # Test Tier C: Severe direct violation (wheat flour)
        unsafe_product = {
            "name": "Standard Wheat Bread",
            "ingredients_str": "Refined wheat flour (maida), sugar, yeast, salt",
            "front_of_pack_badges": [],
            "nutritional_info": {"sugar_g_per_100g": 5, "sodium_mg_per_100g": 400}
        }
        scan_c = scan_product(unsafe_product, celiac_rules)
        self.assertEqual(scan_c["safety_tier"], "C")
        self.assertIn("wheat", scan_c["violations"])
        
        # Test Tier B: Trace warning compromise
        trace_product = {
            "name": "Rolled Oats",
            "ingredients_str": "100% Rolled Oats (Processed in a facility that also processes wheat)",
            "front_of_pack_badges": [],
            "nutritional_info": {"sugar_g_per_100g": 0, "sodium_mg_per_100g": 10}
        }
        scan_b = scan_product(trace_product, celiac_rules)
        self.assertEqual(scan_b["safety_tier"], "B")
        self.assertIn("wheat", scan_b["violations"])
        self.assertTrue(scan_b["is_trace_only"])

    def test_price_normalization_math(self):
        """Tests that unit prices are computed correctly per gram/ml."""
        # 1L = 1000ml at ₹68 -> ₹0.068 per ml
        price, label = calculate_unit_price(68.0, 1.0, "L")
        self.assertEqual(price, 0.068)
        self.assertEqual(label, "₹/ml")
        
        # 500g at ₹175 -> ₹0.35 per gram
        price_g, label_g = calculate_unit_price(175.0, 500.0, "g")
        self.assertEqual(price_g, 0.35)
        self.assertEqual(label_g, "₹/g")

    def test_quality_score_math(self):
        """Tests that the 0-100 quality score handles parameters correctly."""
        # Max score: 5.0 rating, 0 mins (10 mins capped), bestseller -> 5*15 + (50/60)*15 + 10 = 97.5
        score_perfect = calculate_quality_score(5.0, 10, True)
        self.assertEqual(score_perfect, 97.5)
        
        # Lower score: 4.0 rating, 60+ mins, not bestseller -> 4*15 + 0 + 0 = 60
        score_slow = calculate_quality_score(4.0, 70, False)
        self.assertEqual(score_slow, 60.0)

    def test_optimizer_ranking(self):
        """Tests that ranker prioritizes Safe (A) > Compromise (B) > Unsafe (C) and applies value index."""
        products = [
            {
                "product": {
                    "id": "item-1", "name": "Brand A", "brand": "A", "price": 100.0, "size_val": 100.0, "size_unit": "g",
                    "rating": 4.5, "delivery_speed_mins": 10, "is_bestseller": False, "in_stock": True, "front_of_pack_badges": []
                },
                "scan": {"safety_tier": "B", "violations": ["minor-warning"], "reason": "Tier B"}
            },
            {
                "product": {
                    "id": "item-2", "name": "Brand B", "brand": "B", "price": 120.0, "size_val": 100.0, "size_unit": "g",
                    "rating": 4.8, "delivery_speed_mins": 10, "is_bestseller": True, "in_stock": True, "front_of_pack_badges": []
                },
                "scan": {"safety_tier": "A", "violations": [], "reason": "Tier A"}
            }
        ]
        
        # Brand B is Tier A (Safe), Brand A is Tier B (Compromise). Brand B should rank first despite being slightly more expensive.
        ranked = rank_products(products, smart_optimize=True)
        self.assertEqual(ranked[0]["product"]["id"], "item-2")
        self.assertEqual(ranked[1]["product"]["id"], "item-1")

    def test_rheumatoid_arthritis_scan(self):
        """Tests that a patient with Rheumatoid Arthritis gets inflammatory cookies flagged."""
        ra_rules = generate_rules_from_condition("Rheumatoid Arthritis")
        
        # Britannia Good Day has sugar, maida, and hydrogenated vegetable oil -> should be flagged as Tier C (Unsafe)
        good_day_cookies = {
            "name": "Good Day Butter Cookies",
            "ingredients_str": "Refined Wheat Flour (Maida), Sugar, Butter, Hydrogenated Vegetable Oil (Palm, Sesame), Milk Solids, Starch, Salt, Emulsifiers",
            "front_of_pack_badges": ["Vegetarian"],
            "nutritional_info": {"sugar_g_per_100g": 22.0, "sodium_mg_per_100g": 350.0}
        }
        
        scan = scan_product(good_day_cookies, ra_rules)
        self.assertEqual(scan["safety_tier"], "C")
        self.assertIn("sugar", scan["violations"])
        self.assertIn("maida", scan["violations"])
        self.assertIn("hydrogenated vegetable oil", scan["violations"])

    def test_diabetes_scam_items_blocked(self):
        """Tests that a diabetic patient gets Good Day cookies and Diet Coke flagged."""
        diabetes_rules = generate_rules_from_condition("Diabetes")
        
        # Good Day cookies must be Tier C (Unsafe) due to sugar, maida, and hydrogenated oil
        good_day = {
            "name": "Good Day Butter Cookies",
            "ingredients_str": "Refined Wheat Flour (Maida), Sugar, Butter, Hydrogenated Vegetable Oil (Palm, Sesame), Milk Solids, Starch, Salt, Emulsifiers",
            "front_of_pack_badges": ["Vegetarian"],
            "nutritional_info": {"sugar_g_per_100g": 22.0, "sodium_mg_per_100g": 350.0}
        }
        scan_cookies = scan_product(good_day, diabetes_rules)
        self.assertEqual(scan_cookies["safety_tier"], "C")
        self.assertIn("sugar", scan_cookies["violations"])
        self.assertIn("maida", scan_cookies["violations"])
        
        # Diet Coke must be flagged (Tier C) due to artificial sweeteners like aspartame
        diet_coke = {
            "name": "Diet Coke (Sugar Free)",
            "ingredients_str": "Carbonated Water, Caramel Color, Aspartame (Sweetener), Phosphoric Acid, Sodium Benzoate, Caffeine, Acesulfame Potassium",
            "front_of_pack_badges": ["Vegetarian"],
            "nutritional_info": {"sugar_g_per_100g": 0.0, "sodium_mg_per_100g": 20.0}
        }
        scan_coke = scan_product(diet_coke, diabetes_rules)
        self.assertEqual(scan_coke["safety_tier"], "C")
        self.assertIn("aspartame", scan_coke["violations"])
        self.assertIn("acesulfame potassium", scan_coke["violations"])
