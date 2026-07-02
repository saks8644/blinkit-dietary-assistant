# backend/api/services/mock_db.py

PRODUCTS = [
    # ==================== MILK ====================
    {
        "id": "milk-amul-gold-1l",
        "name": "Amul Gold Full Cream Milk",
        "brand": "Amul",
        "category": "Milk",
        "price": 68.0,
        "size_str": "1 L",
        "size_val": 1000.0,
        "size_unit": "ml",
        "rating": 4.7,
        "in_stock": True,
        "delivery_speed_mins": 10,
        "is_bestseller": True,
        "front_of_pack_badges": ["Vegetarian"],
        "ingredients_str": "Pasteurized Full Cream Milk, Vitamin A, Vitamin D",
        "nutritional_info": {
            "sugar_g_per_100g": 0.0,  # Lactose present, but no added sugar
            "sodium_mg_per_100g": 50.0,
            "carbs_g_per_100g": 4.8
        }
    },
    {
        "id": "milk-mother-cow-500ml",
        "name": "Mother Dairy Cow Milk",
        "brand": "Mother Dairy",
        "category": "Milk",
        "price": 28.0,
        "size_str": "500 ml",
        "size_val": 500.0,
        "size_unit": "ml",
        "rating": 4.5,
        "in_stock": True,
        "delivery_speed_mins": 12,
        "is_bestseller": False,
        "front_of_pack_badges": ["Vegetarian"],
        "ingredients_str": "Pasteurized Cow Milk",
        "nutritional_info": {
            "sugar_g_per_100g": 0.0,
            "sodium_mg_per_100g": 45.0,
            "carbs_g_per_100g": 4.7
        }
    },
    {
        "id": "milk-organic-india-a2-1l",
        "name": "Organic India A2 Cow Milk (Glass Bottle)",
        "brand": "Organic India",
        "category": "Milk",
        "price": 110.0,
        "size_str": "1 L",
        "size_val": 1000.0,
        "size_unit": "ml",
        "rating": 4.8,
        "in_stock": False,  # Simulated Out of Stock to test fallback registry!
        "delivery_speed_mins": 25,
        "is_bestseller": False,
        "front_of_pack_badges": ["Vegetarian", "Organic"],
        "ingredients_str": "100% Organic A2 Cow Milk",
        "nutritional_info": {
            "sugar_g_per_100g": 0.0,
            "sodium_mg_per_100g": 40.0,
            "carbs_g_per_100g": 4.6
        }
    },
    {
        "id": "milk-rawpressery-soy-1l",
        "name": "Raw Pressery Organic Soy Milk (Unsweetened)",
        "brand": "Raw Pressery",
        "category": "Milk",
        "price": 140.0,
        "size_str": "1 L",
        "size_val": 1000.0,
        "size_unit": "ml",
        "rating": 4.4,
        "in_stock": True,
        "delivery_speed_mins": 15,
        "is_bestseller": False,
        "front_of_pack_badges": ["Vegetarian", "Certified Vegan", "Certified Gluten-Free"],
        "ingredients_str": "Organic Soy Milk (Water, Organic Soybeans)",
        "nutritional_info": {
            "sugar_g_per_100g": 0.0,
            "sodium_mg_per_100g": 35.0,
            "carbs_g_per_100g": 1.5
        }
    },
    {
        "id": "milk-amul-gold-500ml",
        "name": "Amul Gold Full Cream Milk",
        "brand": "Amul",
        "category": "Milk",
        "price": 35.0,
        "size_str": "500 ml",
        "size_val": 500.0,
        "size_unit": "ml",
        "rating": 4.6,
        "in_stock": True,
        "delivery_speed_mins": 10,
        "is_bestseller": True,
        "front_of_pack_badges": ["Vegetarian"],
        "ingredients_str": "Pasteurized Full Cream Milk, Vitamin A, Vitamin D",
        "nutritional_info": {
            "sugar_g_per_100g": 0.0,
            "sodium_mg_per_100g": 50.0,
            "carbs_g_per_100g": 4.8
        }
    },

    # ==================== PEANUT BUTTER ====================
    {
        "id": "pb-pintola-natural-500g",
        "name": "Pintola All Natural Peanut Butter (Crunchy)",
        "brand": "Pintola",
        "category": "Peanut Butter",
        "price": 175.0,
        "size_str": "500 g",
        "size_val": 500.0,
        "size_unit": "g",
        "rating": 4.8,
        "in_stock": True,
        "delivery_speed_mins": 10,
        "is_bestseller": True,
        "front_of_pack_badges": ["Vegetarian", "Certified Vegan", "Certified Gluten-Free"],
        "ingredients_str": "100% Roasted Peanuts",
        "nutritional_info": {
            "sugar_g_per_100g": 0.0,
            "sodium_mg_per_100g": 5.0,
            "carbs_g_per_100g": 15.0
        }
    },
    {
        "id": "pb-pintola-chocolate-500g",
        "name": "Pintola Chocolate Peanut Butter (Creamy)",
        "brand": "Pintola",
        "category": "Peanut Butter",
        "price": 220.0,
        "size_str": "500 g",
        "size_val": 500.0,
        "size_unit": "g",
        "rating": 4.5,
        "in_stock": True,
        "delivery_speed_mins": 12,
        "is_bestseller": False,
        "front_of_pack_badges": ["Vegetarian"],
        "ingredients_str": "Roasted Peanuts, Sugar, Hydrogenated Vegetable Oil (Palm), Cocoa Powder, Salt, Emulsifier (Soy Lecithin)",
        "nutritional_info": {
            "sugar_g_per_100g": 18.0,  # Fails Sugar-Free and Hydrogenated Oils checks
            "sodium_mg_per_100g": 150.0,
            "carbs_g_per_100g": 22.0
        }
    },
    {
        "id": "pb-hersheys-creamy-340g",
        "name": "Hershey's Creamy Peanut Butter",
        "brand": "Hershey's",
        "category": "Peanut Butter",
        "price": 190.0,
        "size_str": "340 g",
        "size_val": 340.0,
        "size_unit": "g",
        "rating": 4.3,
        "in_stock": True,
        "delivery_speed_mins": 15,
        "is_bestseller": False,
        "front_of_pack_badges": ["Vegetarian"],
        "ingredients_str": "Roasted Peanuts, Sugar, Hydrogenated Vegetable Oil (Soybean, Rapeseed, Cottonseed), Invert Sugar, Salt",
        "nutritional_info": {
            "sugar_g_per_100g": 12.0,  # Fails Sugar-Free, Hydrogenated Oils, and soy allergen checks
            "sodium_mg_per_100g": 280.0,
            "carbs_g_per_100g": 18.0
        }
    },
    {
        "id": "pb-organicindia-unsweetened-350g",
        "name": "Organic India Unsweetened Peanut Butter",
        "brand": "Organic India",
        "category": "Peanut Butter",
        "price": 210.0,
        "size_str": "350 g",
        "size_val": 350.0,
        "size_unit": "g",
        "rating": 4.6,
        "in_stock": True,
        "delivery_speed_mins": 20,
        "is_bestseller": False,
        "front_of_pack_badges": ["Vegetarian", "Organic", "Certified Gluten-Free"],
        "ingredients_str": "100% Organic Roasted Peanuts",
        "nutritional_info": {
            "sugar_g_per_100g": 0.0,
            "sodium_mg_per_100g": 2.0,
            "carbs_g_per_100g": 14.0
        }
    },

    # ==================== OATS / CEREALS ====================
    {
        "id": "oats-quaker-1kg",
        "name": "Quaker Oats",
        "brand": "Quaker",
        "category": "Oats",
        "price": 190.0,
        "size_str": "1 kg",
        "size_val": 1000.0,
        "size_unit": "g",
        "rating": 4.6,
        "in_stock": True,
        "delivery_speed_mins": 10,
        "is_bestseller": True,
        "front_of_pack_badges": ["Vegetarian"],
        "ingredients_str": "100% Whole Grain Rolled Oats (Contains Oats. May contain traces of wheat/gluten due to shared processing facility)",
        "nutritional_info": {
            "sugar_g_per_100g": 0.0,
            "sodium_mg_per_100g": 4.0,
            "carbs_g_per_100g": 67.0
        }
    },
    {
        "id": "oats-organicindia-gf-500g",
        "name": "Organic India Certified Gluten-Free Rolled Oats",
        "brand": "Organic India",
        "category": "Oats",
        "price": 160.0,
        "size_str": "500 g",
        "size_val": 500.0,
        "size_unit": "g",
        "rating": 4.8,
        "in_stock": True,
        "delivery_speed_mins": 18,
        "is_bestseller": False,
        "front_of_pack_badges": ["Vegetarian", "Organic", "Certified Gluten-Free"],
        "ingredients_str": "100% Organic Gluten-Free Rolled Oats",
        "nutritional_info": {
            "sugar_g_per_100g": 0.0,
            "sodium_mg_per_100g": 0.0,
            "carbs_g_per_100g": 66.0
        }
    },
    {
        "id": "cereal-kelloggs-choco-375g",
        "name": "Kellogg's Chocos Cereal",
        "brand": "Kellogg's",
        "category": "Oats",  # Mapped to oats/cereal search
        "price": 195.0,
        "size_str": "375 g",
        "size_val": 375.0,
        "size_unit": "g",
        "rating": 4.5,
        "in_stock": True,
        "delivery_speed_mins": 10,
        "is_bestseller": True,
        "front_of_pack_badges": ["Vegetarian"],
        "ingredients_str": "Wheat Flour (Maida), Sugar, Cocoa Solids, Malt Extract, Iodized Salt, Vitamins, Minerals, Antioxidant (INS 320)",
        "nutritional_info": {
            "sugar_g_per_100g": 30.0,  # High Sugar & Gluten
            "sodium_mg_per_100g": 320.0,
            "carbs_g_per_100g": 83.0
        }
    },

    # ==================== BREAD ====================
    {
        "id": "bread-britannia-white-400g",
        "name": "Britannia Premium White Bread",
        "brand": "Britannia",
        "category": "Bread",
        "price": 30.0,
        "size_str": "400 g",
        "size_val": 400.0,
        "size_unit": "g",
        "rating": 4.4,
        "in_stock": True,
        "delivery_speed_mins": 10,
        "is_bestseller": True,
        "front_of_pack_badges": ["Vegetarian"],
        "ingredients_str": "Refined Wheat Flour (Maida), Sugar, Yeast, Edible Vegetable Oil (Palm), Salt, Preservative (282), Improvers (300)",
        "nutritional_info": {
            "sugar_g_per_100g": 6.0,  # Fails Celiac (Gluten) and Diabetes (Sugar & Refined Flour Maida)
            "sodium_mg_per_100g": 480.0,  # Fails Low-Sodium
            "carbs_g_per_100g": 52.0
        }
    },
    {
        "id": "bread-amul-brown-400g",
        "name": "Amul Atta Brown Bread",
        "brand": "Amul",
        "category": "Bread",
        "price": 45.0,
        "size_str": "400 g",
        "size_val": 400.0,
        "size_unit": "g",
        "rating": 4.5,
        "in_stock": True,
        "delivery_speed_mins": 10,
        "is_bestseller": True,
        "front_of_pack_badges": ["Vegetarian"],
        "ingredients_str": "Whole Wheat Flour (Atta), Refined Wheat Flour (Maida), Sugar, Yeast, Invert Sugar Syrup, Gluten, Salt, Preservatives",
        "nutritional_info": {
            "sugar_g_per_100g": 4.5,  # Has invert sugar syrup (fails sugar-free/diabetes)
            "sodium_mg_per_100g": 420.0,
            "carbs_g_per_100g": 49.0
        }
    },
    {
        "id": "bread-organicindia-sourdough-400g",
        "name": "Organic India Gluten-Free Quinoa Sourdough",
        "brand": "Organic India",
        "category": "Bread",
        "price": 150.0,
        "size_str": "400 g",
        "size_val": 400.0,
        "size_unit": "g",
        "rating": 4.6,
        "in_stock": True,
        "delivery_speed_mins": 25,
        "is_bestseller": False,
        "front_of_pack_badges": ["Vegetarian", "Organic", "Certified Gluten-Free", "Certified Vegan"],
        "ingredients_str": "Quinoa Flour, Brown Rice Flour, Tapioca Starch, Water, Psyllium Husk, Olive Oil, Salt, Wild Yeast Starter",
        "nutritional_info": {
            "sugar_g_per_100g": 0.0,  # 100% Sugar-Free, Gluten-Free, Vegan, Organic
            "sodium_mg_per_100g": 290.0,  # Moderate sodium
            "carbs_g_per_100g": 40.0
        }
    },

    # ==================== COOKIES ====================
    {
        "id": "cookies-britannia-goodday-200g",
        "name": "Britannia Good Day Butter Cookies",
        "brand": "Britannia",
        "category": "Cookies",
        "price": 35.0,
        "size_str": "200 g",
        "size_val": 200.0,
        "size_unit": "g",
        "rating": 4.5,
        "in_stock": True,
        "delivery_speed_mins": 10,
        "is_bestseller": True,
        "front_of_pack_badges": ["Vegetarian"],
        "ingredients_str": "Refined Wheat Flour (Maida), Sugar, Butter, Hydrogenated Vegetable Oil (Palm, Sesame), Milk Solids, Starch, Salt, Emulsifiers",
        "nutritional_info": {
            "sugar_g_per_100g": 22.0,  # Sugar-Free violation, Gluten violation, Hydrogenated Oils violation
            "sodium_mg_per_100g": 350.0,
            "carbs_g_per_100g": 68.0
        }
    },
    {
        "id": "cookies-sunfeast-darkfantasy-100g",
        "name": "Sunfeast Dark Fantasy Choco Fills",
        "brand": "Sunfeast",
        "category": "Cookies",
        "price": 40.0,
        "size_str": "100 g",
        "size_val": 100.0,
        "size_unit": "g",
        "rating": 4.6,
        "in_stock": True,
        "delivery_speed_mins": 12,
        "is_bestseller": True,
        "front_of_pack_badges": ["Vegetarian"],
        "ingredients_str": "Refined Wheat Flour (Maida), Choco Cream (Sugar, Hydrogenated Oils, Cocoa Powder, Milk Solids, Soy Lecithin), Cocoa Solids, Butter, Salt",
        "nutritional_info": {
            "sugar_g_per_100g": 36.0,
            "sodium_mg_per_100g": 310.0,
            "carbs_g_per_100g": 62.0
        }
    },
    {
        "id": "cookies-organicindia-healthy-150g",
        "name": "Organic India Sugar-Free Gluten-Free Quinoa Cookies",
        "brand": "Organic India",
        "category": "Cookies",
        "price": 120.0,
        "size_str": "150 g",
        "size_val": 150.0,
        "size_unit": "g",
        "rating": 4.7,
        "in_stock": True,
        "delivery_speed_mins": 20,
        "is_bestseller": False,
        "front_of_pack_badges": ["Vegetarian", "Organic", "Certified Gluten-Free", "Certified Vegan"],
        "ingredients_str": "Quinoa Flour, Amaranth Flour, Stevia Extract (Sweetener), Cold Pressed Coconut Oil, Cocoa Powder, Almonds, Vanilla Extract",
        "nutritional_info": {
            "sugar_g_per_100g": 0.0,  # Stevia sweetened, Gluten-Free, No Hydrogenated Oils!
            "sodium_mg_per_100g": 10.0,
            "carbs_g_per_100g": 45.0
        }
    },

    # ==================== BEVERAGES ====================
    {
        "id": "beverage-coke-classic-330ml",
        "name": "Coca-Cola Classic",
        "brand": "Coca-Cola",
        "category": "Beverages",
        "price": 40.0,
        "size_str": "330 ml",
        "size_val": 330.0,
        "size_unit": "ml",
        "rating": 4.6,
        "in_stock": True,
        "delivery_speed_mins": 10,
        "is_bestseller": True,
        "front_of_pack_badges": ["Vegetarian", "Certified Vegan"],
        "ingredients_str": "Carbonated Water, Sugar, High Fructose Corn Syrup, Caramel Color (INS 150d), Phosphoric Acid, Caffeine, Natural Flavors",
        "nutritional_info": {
            "sugar_g_per_100g": 10.6,  # Has High Fructose Corn Syrup and cane sugar
            "sodium_mg_per_100g": 10.0,
            "carbs_g_per_100g": 10.6
        }
    },
    {
        "id": "beverage-diet-coke-330ml",
        "name": "Diet Coke (Sugar Free)",
        "brand": "Coca-Cola",
        "category": "Beverages",
        "price": 45.0,
        "size_str": "330 ml",
        "size_val": 330.0,
        "size_unit": "ml",
        "rating": 4.5,
        "in_stock": True,
        "delivery_speed_mins": 10,
        "is_bestseller": True,
        "front_of_pack_badges": ["Vegetarian", "Certified Vegan"],
        "ingredients_str": "Carbonated Water, Caramel Color, Aspartame (Sweetener), Phosphoric Acid, Sodium Benzoate (Preservative), Caffeine, Acesulfame Potassium",
        "nutritional_info": {
            "sugar_g_per_100g": 0.0,
            "sodium_mg_per_100g": 20.0,  # Fails clean label checks due to Aspartame, Sodium Benzoate
            "carbs_g_per_100g": 0.0
        }
    },
    {
        "id": "beverage-rawpressery-orange-250ml",
        "name": "Raw Pressery Cold Pressed Orange Juice",
        "brand": "Raw Pressery",
        "category": "Beverages",
        "price": 80.0,
        "size_str": "250 ml",
        "size_val": 250.0,
        "size_unit": "ml",
        "rating": 4.7,
        "in_stock": True,
        "delivery_speed_mins": 15,
        "is_bestseller": True,
        "front_of_pack_badges": ["Vegetarian", "Certified Vegan", "Organic"],
        "ingredients_str": "100% Orange Juice (No added sugar, No preservatives)",
        "nutritional_info": {
            "sugar_g_per_100g": 8.0,  # Natural fruit sugars only, no added sugar
            "sodium_mg_per_100g": 1.0,
            "carbs_g_per_100g": 9.0
        }
    },
    {
        "id": "beverage-amul-buttermilk-200ml",
        "name": "Amul Masti Spiced Buttermilk",
        "brand": "Amul",
        "category": "Beverages",
        "price": 15.0,
        "size_str": "200 ml",
        "size_val": 200.0,
        "size_unit": "ml",
        "rating": 4.7,
        "in_stock": True,
        "delivery_speed_mins": 10,
        "is_bestseller": True,
        "front_of_pack_badges": ["Vegetarian"],
        "ingredients_str": "Milk Solids (Curd), Water, Common Salt, Spices (Ginger, Cumin, Coriander), Condiments, Stabilizer (Pectin)",
        "nutritional_info": {
            "sugar_g_per_100g": 0.0,  # Sugar Free but fails dairy free, has moderate sodium
            "sodium_mg_per_100g": 240.0,  # Sodium is moderate
            "carbs_g_per_100g": 2.0
        }
    },
    # ==================== CHIPS ====================
    {
        "id": "chips-lays-classic-50g",
        "name": "Lay's Classic Salted Potato Chips",
        "brand": "Lay's",
        "category": "Chips",
        "price": 20.0,
        "size_str": "50 g",
        "size_val": 50.0,
        "size_unit": "g",
        "rating": 4.6,
        "in_stock": True,
        "delivery_speed_mins": 10,
        "is_bestseller": True,
        "front_of_pack_badges": ["Vegetarian"],
        "ingredients_str": "Potato, Edible Vegetable Oil (Palmolein), Salt",
        "nutritional_info": {
            "sugar_g_per_100g": 0.1,
            "sodium_mg_per_100g": 550.0,  # Fails High Sodium
            "carbs_g_per_100g": 53.0
        }
    },
    {
        "id": "chips-lays-masala-50g",
        "name": "Lay's India's Magic Masala Potato Chips",
        "brand": "Lay's",
        "category": "Chips",
        "price": 20.0,
        "size_str": "50 g",
        "size_val": 50.0,
        "size_unit": "g",
        "rating": 4.7,
        "in_stock": True,
        "delivery_speed_mins": 10,
        "is_bestseller": True,
        "front_of_pack_badges": ["Vegetarian"],
        "ingredients_str": "Potato, Edible Vegetable Oil, Spices & Condiments (Onion Powder, Chili Powder, Dry Mango Powder, Coriander Powder, Ginger Powder, Garlic Powder, Black Pepper), Salt, Sugar",
        "nutritional_info": {
            "sugar_g_per_100g": 3.0,
            "sodium_mg_per_100g": 620.0,  # Fails High Sodium
            "carbs_g_per_100g": 52.0
        }
    },
    {
        "id": "chips-doritos-cheese-150g",
        "name": "Doritos Cheese Nachos",
        "brand": "Doritos",
        "category": "Chips",
        "price": 90.0,
        "size_str": "150 g",
        "size_val": 150.0,
        "size_unit": "g",
        "rating": 4.5,
        "in_stock": True,
        "delivery_speed_mins": 12,
        "is_bestseller": True,
        "front_of_pack_badges": ["Vegetarian"],
        "ingredients_str": "Corn, Edible Vegetable Oil, Cheese Powder, Salt, Monosodium Glutamate (MSG)",
        "nutritional_info": {
            "sugar_g_per_100g": 1.5,
            "sodium_mg_per_100g": 650.0,  # Fails High Sodium & MSG
            "carbs_g_per_100g": 60.0
        }
    },
    {
        "id": "chips-organicindia-baked-100g",
        "name": "Organic India Baked Beetroot & Sweet Potato Chips",
        "brand": "Organic India",
        "category": "Chips",
        "price": 85.0,
        "size_str": "100 g",
        "size_val": 100.0,
        "size_unit": "g",
        "rating": 4.7,
        "in_stock": True,
        "delivery_speed_mins": 18,
        "is_bestseller": False,
        "front_of_pack_badges": ["Vegetarian", "Organic", "Certified Gluten-Free", "Certified Vegan"],
        "ingredients_str": "Organic Beetroot, Sweet Potato, Cold Pressed Sunflower Oil, Rock Salt",
        "nutritional_info": {
            "sugar_g_per_100g": 0.0,
            "sodium_mg_per_100g": 80.0,  # Safe low-sodium alternative
            "carbs_g_per_100g": 42.0
        }
    },
    # ==================== OILS & FLOURS ====================
    {
        "id": "oil-bikaner-groundnut-1l",
        "name": "Bikaner Fresh Groundnut Oil",
        "brand": "Bikaner",
        "category": "Oils",
        "price": 199.0,
        "size_str": "1 L",
        "size_val": 1.0,
        "size_unit": "L",
        "rating": 4.6,
        "in_stock": True,
        "delivery_speed_mins": 10,
        "is_bestseller": True,
        "front_of_pack_badges": ["Vegetarian"],
        "ingredients_str": "Cold Pressed Groundnut Oil",
        "nutritional_info": {
            "sugar_g_per_100g": 0.0,
            "sodium_mg_per_100g": 0.0,
            "carbs_g_per_100g": 0.0
        }
    },
    {
        "id": "oil-fortune-mustard-1l",
        "name": "Fortune Premium Kachi Ghani Pure Mustard Oil",
        "brand": "Fortune",
        "category": "Oils",
        "price": 186.0,
        "size_str": "1 L",
        "size_val": 1.0,
        "size_unit": "L",
        "rating": 4.7,
        "in_stock": True,
        "delivery_speed_mins": 10,
        "is_bestseller": True,
        "front_of_pack_badges": ["Vegetarian"],
        "ingredients_str": "Mustard Oil",
        "nutritional_info": {
            "sugar_g_per_100g": 0.0,
            "sodium_mg_per_100g": 0.0,
            "carbs_g_per_100g": 0.0
        }
    },
    {
        "id": "oil-fortune-soyabean-1l",
        "name": "Fortune Soya Health Refined Soyabean Oil",
        "brand": "Fortune",
        "category": "Oils",
        "price": 149.0,
        "size_str": "1 L",
        "size_val": 1.0,
        "size_unit": "L",
        "rating": 4.5,
        "in_stock": True,
        "delivery_speed_mins": 10,
        "is_bestseller": False,
        "front_of_pack_badges": ["Vegetarian"],
        "ingredients_str": "Refined Soyabean Oil, Permitted Antioxidant (TBHQ)",
        "nutritional_info": {
            "sugar_g_per_100g": 0.0,
            "sodium_mg_per_100g": 0.0,
            "carbs_g_per_100g": 0.0
        }
    },
    {
        "id": "flour-aashirvaad-atta-5kg",
        "name": "Aashirvaad Shudh Chakki Atta (100% Atta, 0% Maida)",
        "brand": "Aashirvaad",
        "category": "Flour",
        "price": 237.0,
        "size_str": "5 kg",
        "size_val": 5.0,
        "size_unit": "kg",
        "rating": 4.8,
        "in_stock": True,
        "delivery_speed_mins": 12,
        "is_bestseller": True,
        "front_of_pack_badges": ["Vegetarian"],
        "ingredients_str": "Whole Wheat",
        "nutritional_info": {
            "sugar_g_per_100g": 2.0,
            "sodium_mg_per_100g": 2.0,
            "carbs_g_per_100g": 72.0
        }
    },
    {
        "id": "flour-organicindia-quinoa-500g",
        "name": "Organic India Gluten-Free Quinoa Flour",
        "brand": "Organic India",
        "category": "Flour",
        "price": 290.0,
        "size_str": "500 g",
        "size_val": 500.0,
        "size_unit": "g",
        "rating": 4.6,
        "in_stock": True,
        "delivery_speed_mins": 15,
        "is_bestseller": False,
        "front_of_pack_badges": ["Vegetarian", "Organic", "Certified Gluten-Free"],
        "ingredients_str": "Organic Quinoa Flour",
        "nutritional_info": {
            "sugar_g_per_100g": 1.5,
            "sodium_mg_per_100g": 5.0,
            "carbs_g_per_100g": 64.0
        }
    },
    # ==================== ICE CREAM ====================
    {
        "id": "icecream-amul-vanilla-1l",
        "name": "Amul Vanilla Magic Ice Cream",
        "brand": "Amul",
        "category": "Ice Cream",
        "price": 120.0,
        "size_str": "1 L",
        "size_val": 1.0,
        "size_unit": "L",
        "rating": 4.7,
        "in_stock": True,
        "delivery_speed_mins": 10,
        "is_bestseller": True,
        "front_of_pack_badges": ["Vegetarian"],
        "ingredients_str": "Milk Solids, Sugar, Permitted Stabilizers, Vanilla Flavoring",
        "nutritional_info": {
            "sugar_g_per_100g": 18.0,  # Fails Diabetes Scan
            "sodium_mg_per_100g": 50.0,
            "carbs_g_per_100g": 22.0
        }
    },
    {
        "id": "icecream-rawpressery-coconut-500ml",
        "name": "Raw Pressery Coconut Milk Sugar-Free Vegan Ice Cream",
        "brand": "Raw Pressery",
        "category": "Ice Cream",
        "price": 250.0,
        "size_str": "500 ml",
        "size_val": 500.0,
        "size_unit": "ml",
        "rating": 4.5,
        "in_stock": True,
        "delivery_speed_mins": 14,
        "is_bestseller": False,
        "front_of_pack_badges": ["Vegetarian", "Certified Vegan", "Certified Gluten-Free"],
        "ingredients_str": "Organic Coconut Milk, Stevia Extract, Vanilla Bean Extract",
        "nutritional_info": {
            "sugar_g_per_100g": 0.0,  # Stevia sweetened, dairy free!
            "sodium_mg_per_100g": 10.0,
            "carbs_g_per_100g": 8.0
        }
    }
]

# Simple Helper to Search Products
def mock_search_products(query: str):
    query = query.lower()
    results = []
    
    # Map simple query synonyms
    mapping = {
        "milk": "milk",
        "cow milk": "milk",
        "soy milk": "milk",
        "peanut butter": "peanut butter",
        "pb": "peanut butter",
        "oats": "oats",
        "cereal": "oats",
        "bread": "bread",
        "white bread": "bread",
        "brown bread": "bread",
        "sourdough": "bread",
        "cookies": "cookies",
        "biscuits": "cookies",
        "coke": "beverages",
        "juice": "beverages",
        "drink": "beverages",
        "beverage": "beverages",
        "buttermilk": "beverages",
        "chips": "chips",
        "potato chips": "chips",
        "lays": "chips",
        "doritos": "chips",
        "oil": "oils",
        "mustard oil": "oils",
        "flour": "flour",
        "atta": "flour",
        "wheat flour": "flour",
        "ice cream": "ice cream",
        "ice creme": "ice cream"
    }
    
    matched_category = None
    for k, v in mapping.items():
        if k in query:
            matched_category = v
            break
            
    for product in PRODUCTS:
        if matched_category and product["category"].lower() == matched_category.lower():
            results.append(product)
        elif query in product["name"].lower() or query in product["brand"].lower():
            if product not in results:
                results.append(product)
                
    return results
