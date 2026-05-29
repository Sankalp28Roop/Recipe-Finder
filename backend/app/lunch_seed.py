import asyncio
import logging
import json
import sys
from pathlib import Path
from sqlalchemy.future import select

# Bootstrap Python path so 'app.*' imports resolve
_HERE = Path(__file__).resolve().parent
_BACKEND = _HERE.parent
if str(_BACKEND) not in sys.path:
    sys.path.insert(0, str(_BACKEND))

from app.database import AsyncSessionLocal
from app.models import Recipe, Ingredient, RecipeDifficulty

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s  %(levelname)-8s  %(name)s — %(message)s")
logger = logging.getLogger("rusank.lunch_seeder")

LUNCH_TARGET_TITLES = [
    "Chettinad Chicken", "Litti Chokha", "Dhokla", "Vada Pav", "Goan Fish Curry", "Pork Vindaloo", "Bamboo Shoot Fry",
    "Chilli Chicken", "Chicken Manchurian", "Sweet and Sour Chicken", "Szechwan Shrimp", "Steamed Fish with Ginger", "Salt and Pepper Squid", "Chilli Crab", "Oyster Omelette",
    "Chicken Lasagna", "Chicken Alfredo", "Fish & Chips", "Salmon", "Seafood Penne", "Garlic Butter Prawns", "Lamb Chops", "Beef Wellington",
    "Tandoori Chicken", "Kebabs", "Chicken Tikka", "Rogan Josh", "Nihari", "Keema", "Meen Moilee", "Fish Tawa Fry", "Beef Biryani", "Beef Stew", "Assam Pork", "Pork Puliinji"
]

NEW_FUSION_LUNCHES = [
    {
        "title": "Ramen Burger",
        "cooking_time": 25,
        "servings": 2,
        "difficulty": RecipeDifficulty.MEDIUM,
        "category_badges": ["Lunch", "Fusion", "Burger", "Japanese-American"],
        "image_url": "https://images.unsplash.com/photo-1550547660-d9450f859349?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Boil ramen noodles, drain well, and mix with a beaten egg.",
            "Form noodles into buns using a ramekin and refrigerate for 15 mins.",
            "Pan-fry the ramen buns in sesame oil until crispy and golden.",
            "Grill the beef patties to your preferred doneness.",
            "Assemble the burger with arugula, shoyu glaze, and spicy mayo."
        ],
        "calories": 650, "protein": 35.0, "carbs": 55.0, "fat": 30.0, "cost_per_serving": 4.50,
        "ingredients": [
            {"quantity": 200.0, "unit": "grams", "item_name": "ramen noodles"},
            {"quantity": 300.0, "unit": "grams", "item_name": "ground beef"},
            {"quantity": 2.0, "unit": "eggs", "item_name": "eggs"},
            {"quantity": 2.0, "unit": "tbsp", "item_name": "shoyu glaze"}
        ]
    },
    {
        "title": "Donut Burger",
        "cooking_time": 20,
        "servings": 2,
        "difficulty": RecipeDifficulty.EASY,
        "category_badges": ["Lunch", "Fusion", "Burger", "Sweet & Savory"],
        "image_url": "https://images.unsplash.com/photo-1586190848861-99aa4a171e90?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Slice glazed donuts in half horizontally to act as buns.",
            "Form ground beef into patties and season with salt and pepper.",
            "Grill the patties, topping with cheddar cheese in the last minute to melt.",
            "Fry bacon strips until crispy.",
            "Assemble the burger inside the donut halves and serve immediately."
        ],
        "calories": 850, "protein": 30.0, "carbs": 60.0, "fat": 50.0, "cost_per_serving": 5.00,
        "ingredients": [
            {"quantity": 2.0, "unit": "pieces", "item_name": "glazed donuts"},
            {"quantity": 300.0, "unit": "grams", "item_name": "ground beef"},
            {"quantity": 2.0, "unit": "slices", "item_name": "cheddar cheese"},
            {"quantity": 4.0, "unit": "slices", "item_name": "bacon"}
        ]
    },
    {
        "title": "Sushi Burrito",
        "cooking_time": 30,
        "servings": 2,
        "difficulty": RecipeDifficulty.MEDIUM,
        "category_badges": ["Lunch", "Fusion", "Japanese-Mexican", "Seafood"],
        "image_url": "https://images.unsplash.com/photo-1553621042-f6e147245754?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Cook sushi rice and season with rice vinegar, sugar, and salt.",
            "Lay a large sheet of nori on a bamboo mat and spread rice evenly.",
            "Layer fresh tuna, avocado slices, cucumber, and spicy mayo.",
            "Roll tightly like a burrito and seal the edges with a bit of water.",
            "Cut in half and serve wrapped in parchment paper."
        ],
        "calories": 500, "protein": 28.0, "carbs": 65.0, "fat": 15.0, "cost_per_serving": 8.00,
        "ingredients": [
            {"quantity": 2.0, "unit": "sheets", "item_name": "nori seaweed"},
            {"quantity": 200.0, "unit": "grams", "item_name": "sushi rice"},
            {"quantity": 150.0, "unit": "grams", "item_name": "sushi-grade tuna"},
            {"quantity": 1.0, "unit": "piece", "item_name": "avocado"}
        ]
    },
    {
        "title": "Banh Mi Burger",
        "cooking_time": 30,
        "servings": 4,
        "difficulty": RecipeDifficulty.MEDIUM,
        "category_badges": ["Lunch", "Fusion", "Burger", "Vietnamese"],
        "image_url": "https://images.unsplash.com/photo-1568901346375-23c9450c58cd?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Pickle shredded carrots and daikon radish in vinegar, sugar, and salt.",
            "Mix ground pork with lemongrass, garlic, and fish sauce.",
            "Form into patties and grill until cooked through.",
            "Spread sriracha mayo on toasted brioche buns.",
            "Top the patties with pickled vegetables, fresh jalapeños, and cilantro."
        ],
        "calories": 600, "protein": 32.0, "carbs": 40.0, "fat": 35.0, "cost_per_serving": 4.00,
        "ingredients": [
            {"quantity": 400.0, "unit": "grams", "item_name": "ground pork"},
            {"quantity": 4.0, "unit": "pieces", "item_name": "brioche buns"},
            {"quantity": 100.0, "unit": "grams", "item_name": "pickled carrots and daikon"},
            {"quantity": 2.0, "unit": "tbsp", "item_name": "sriracha mayo"}
        ]
    },
    {
        "title": "Falafel Taco",
        "cooking_time": 25,
        "servings": 3,
        "difficulty": RecipeDifficulty.EASY,
        "category_badges": ["Lunch", "Fusion", "Middle Eastern-Mexican", "Vegetarian"],
        "image_url": "https://images.unsplash.com/photo-1541532713592-79a0317b6b77?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Prepare falafel mixture from chickpeas, herbs, and spices.",
            "Form into small patties and shallow fry until crispy.",
            "Warm up small flour or corn tortillas.",
            "Spread hummus on the tortilla and add the falafel.",
            "Top with pico de gallo, tahini drizzle, and fresh cilantro."
        ],
        "calories": 450, "protein": 15.0, "carbs": 55.0, "fat": 20.0, "cost_per_serving": 3.00,
        "ingredients": [
            {"quantity": 6.0, "unit": "pieces", "item_name": "small tortillas"},
            {"quantity": 250.0, "unit": "grams", "item_name": "falafel mixture"},
            {"quantity": 100.0, "unit": "grams", "item_name": "pico de gallo"},
            {"quantity": 3.0, "unit": "tbsp", "item_name": "tahini sauce"}
        ]
    },
    {
        "title": "Grilled Cheese Dumpling",
        "cooking_time": 20,
        "servings": 2,
        "difficulty": RecipeDifficulty.MEDIUM,
        "category_badges": ["Lunch", "Fusion", "Asian-American", "Vegetarian"],
        "image_url": "https://images.unsplash.com/photo-1496116218417-1a781b1c416c?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Mix shredded cheddar, mozzarella, and a pinch of garlic powder.",
            "Place a spoonful of the cheese mixture into the center of a dumpling wrapper.",
            "Seal the edges tightly with water to form dumplings.",
            "Pan-fry the dumplings until the bottoms are golden crisp.",
            "Add a splash of water, cover, and steam until the cheese melts."
        ],
        "calories": 380, "protein": 18.0, "carbs": 30.0, "fat": 22.0, "cost_per_serving": 2.50,
        "ingredients": [
            {"quantity": 20.0, "unit": "pieces", "item_name": "dumpling wrappers"},
            {"quantity": 150.0, "unit": "grams", "item_name": "mixed shredded cheese"},
            {"quantity": 1.0, "unit": "tbsp", "item_name": "cooking oil"},
            {"quantity": 0.5, "unit": "tsp", "item_name": "garlic powder"}
        ]
    },
    {
        "title": "Taco Pizza",
        "cooking_time": 35,
        "servings": 4,
        "difficulty": RecipeDifficulty.EASY,
        "category_badges": ["Lunch", "Fusion", "Mexican-Italian", "Non-Veg"],
        "image_url": "https://images.unsplash.com/photo-1513104890138-7c749659a591?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Brown ground beef with taco seasoning.",
            "Spread refried beans and salsa over a pre-baked pizza crust.",
            "Add the seasoned beef and top generously with Mexican cheese blend.",
            "Bake at 200°C for 10-12 minutes until cheese is bubbly.",
            "Top with shredded lettuce, diced tomatoes, and a drizzle of sour cream."
        ],
        "calories": 700, "protein": 35.0, "carbs": 60.0, "fat": 32.0, "cost_per_serving": 5.00,
        "ingredients": [
            {"quantity": 1.0, "unit": "piece", "item_name": "pizza crust"},
            {"quantity": 250.0, "unit": "grams", "item_name": "ground beef"},
            {"quantity": 100.0, "unit": "grams", "item_name": "refried beans"},
            {"quantity": 150.0, "unit": "grams", "item_name": "Mexican cheese blend"}
        ]
    },
    {
        "title": "Butter Chicken Pizza",
        "cooking_time": 35,
        "servings": 4,
        "difficulty": RecipeDifficulty.MEDIUM,
        "category_badges": ["Lunch", "Fusion", "Indian-Italian", "Non-Veg"],
        "image_url": "https://images.unsplash.com/photo-1565299624946-b28f40a0ae38?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Spread a layer of thick butter chicken sauce over pizza dough.",
            "Add pieces of pre-cooked tandoori chicken.",
            "Sprinkle generously with mozzarella and a touch of paneer.",
            "Bake at 220°C until crust is golden and cheese is bubbling.",
            "Garnish with fresh cilantro and a drizzle of cream."
        ],
        "calories": 750, "protein": 38.0, "carbs": 65.0, "fat": 35.0, "cost_per_serving": 6.50,
        "ingredients": [
            {"quantity": 1.0, "unit": "piece", "item_name": "pizza dough"},
            {"quantity": 150.0, "unit": "ml", "item_name": "butter chicken sauce"},
            {"quantity": 200.0, "unit": "grams", "item_name": "cooked tandoori chicken"},
            {"quantity": 150.0, "unit": "grams", "item_name": "mozzarella cheese"}
        ]
    },
    {
        "title": "Mac and Cheese Pizza",
        "cooking_time": 30,
        "servings": 4,
        "difficulty": RecipeDifficulty.EASY,
        "category_badges": ["Lunch", "Fusion", "American-Italian", "Vegetarian"],
        "image_url": "https://images.unsplash.com/photo-1513104890138-7c749659a591?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Prepare a thick, creamy macaroni and cheese.",
            "Brush a pizza crust with garlic butter.",
            "Spread the mac and cheese evenly over the crust.",
            "Top with extra cheddar and bake until the edges are crispy.",
            "Garnish with chopped parsley and serve."
        ],
        "calories": 800, "protein": 25.0, "carbs": 85.0, "fat": 40.0, "cost_per_serving": 4.50,
        "ingredients": [
            {"quantity": 1.0, "unit": "piece", "item_name": "pizza crust"},
            {"quantity": 300.0, "unit": "grams", "item_name": "prepared mac and cheese"},
            {"quantity": 100.0, "unit": "grams", "item_name": "cheddar cheese"},
            {"quantity": 2.0, "unit": "tbsp", "item_name": "garlic butter"}
        ]
    },
    {
        "title": "Lasagna Burrito",
        "cooking_time": 40,
        "servings": 2,
        "difficulty": RecipeDifficulty.MEDIUM,
        "category_badges": ["Lunch", "Fusion", "Italian-Mexican", "Non-Veg"],
        "image_url": "https://images.unsplash.com/photo-1626700051175-6818013e1d4f?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Cook ground beef with marinara sauce and Italian herbs.",
            "Mix ricotta cheese with an egg and parmesan.",
            "Layer the beef mixture, ricotta, mozzarella, and cooked lasagna noodles inside a large tortilla.",
            "Wrap tightly into a burrito shape.",
            "Pan-toast the burrito until crispy, then serve with extra marinara."
        ],
        "calories": 680, "protein": 36.0, "carbs": 50.0, "fat": 34.0, "cost_per_serving": 5.50,
        "ingredients": [
            {"quantity": 2.0, "unit": "pieces", "item_name": "large flour tortillas"},
            {"quantity": 200.0, "unit": "grams", "item_name": "ground beef in marinara"},
            {"quantity": 100.0, "unit": "grams", "item_name": "ricotta cheese mix"},
            {"quantity": 50.0, "unit": "grams", "item_name": "mozzarella cheese"}
        ]
    },
    {
        "title": "Spaghetti Tacos",
        "cooking_time": 25,
        "servings": 4,
        "difficulty": RecipeDifficulty.EASY,
        "category_badges": ["Lunch", "Fusion", "Italian-Mexican", "Vegetarian"],
        "image_url": "https://images.unsplash.com/photo-1541532713592-79a0317b6b77?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Cook spaghetti until al dente.",
            "Toss the pasta with rich tomato basil marinara sauce.",
            "Warm up hard taco shells.",
            "Fill the shells with the spaghetti.",
            "Top with parmesan cheese and fresh basil before serving."
        ],
        "calories": 350, "protein": 12.0, "carbs": 50.0, "fat": 10.0, "cost_per_serving": 2.00,
        "ingredients": [
            {"quantity": 8.0, "unit": "pieces", "item_name": "hard taco shells"},
            {"quantity": 250.0, "unit": "grams", "item_name": "spaghetti"},
            {"quantity": 200.0, "unit": "ml", "item_name": "marinara sauce"},
            {"quantity": 30.0, "unit": "grams", "item_name": "parmesan cheese"}
        ]
    },
    {
        "title": "Phoritto",
        "cooking_time": 35,
        "servings": 2,
        "difficulty": RecipeDifficulty.HARD,
        "category_badges": ["Lunch", "Fusion", "Vietnamese-Mexican", "Non-Veg"],
        "image_url": "https://images.unsplash.com/photo-1626700051175-6818013e1d4f?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Cook rice noodles in a concentrated, spiced pho broth.",
            "Thinly slice rare beef and briefly dunk in hot broth to cook.",
            "Lay out a large flour tortilla and add noodles, beef, bean sprouts, basil, and hoisin-sriracha sauce.",
            "Wrap tightly into a burrito.",
            "Serve with a small cup of pho broth on the side for dipping."
        ],
        "calories": 550, "protein": 34.0, "carbs": 65.0, "fat": 15.0, "cost_per_serving": 7.00,
        "ingredients": [
            {"quantity": 2.0, "unit": "pieces", "item_name": "large flour tortillas"},
            {"quantity": 150.0, "unit": "grams", "item_name": "rice noodles"},
            {"quantity": 200.0, "unit": "grams", "item_name": "thinly sliced beef"},
            {"quantity": 50.0, "unit": "grams", "item_name": "bean sprouts and basil"}
        ]
    }
]

async def seed_lunch_matrix():
    async with AsyncSessionLocal() as session:
        # 1) Retrofit existing recipes with 'Lunch' badge
        result = await session.execute(select(Recipe))
        all_recipes = result.scalars().all()
        updated_count = 0
        
        for recipe in all_recipes:
            # Check if this recipe title matches our LUNCH_TARGET_TITLES
            is_target = any(target.lower() in recipe.title.lower() for target in LUNCH_TARGET_TITLES)
            if is_target:
                badges = recipe.category_badges
                if "Lunch" not in badges:
                    new_badges = ["Lunch"] + badges
                    recipe.category_badges = new_badges
                    updated_count += 1
        
        # 2) Insert new fusion recipes
        new_inserted = 0
        for data in NEW_FUSION_LUNCHES:
            res = await session.execute(select(Recipe).where(Recipe.title == data["title"]))
            if not res.scalars().first():
                ingredients_data = data.pop("ingredients")
                new_recipe = Recipe(**data)
                session.add(new_recipe)
                await session.flush()
                
                for ing in ingredients_data:
                    session.add(Ingredient(recipe_id=new_recipe.id, **ing))
                new_inserted += 1
                
        await session.commit()
        
        total_lunch = updated_count + new_inserted
        print("\n" + "="*80)
        print(" 🚀 LUNCH CATEGORY MATRIX SEEDED SUCCESSFULLY ")
        print("="*80)
        print(f"  Existing Recipes Retrofitted with 'Lunch' Badge : {updated_count}")
        print(f"  New Fusion Lunch Recipes Injected               : {new_inserted}")
        print(f"  Total Dynamic Lunch Rows Committed              : {total_lunch}")
        print("="*80 + "\n")
        logger.info(f"Committed {total_lunch} lunch rows to data warehouse.")

if __name__ == "__main__":
    asyncio.run(seed_lunch_matrix())
