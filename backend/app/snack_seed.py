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
logger = logging.getLogger("rusank.snack_seeder")

# 1. Authentic Breakfast Dishes
NEW_BREAKFAST_ITEMS = [
    {
        "title": "Poha",
        "cooking_time": 15,
        "servings": 2,
        "difficulty": RecipeDifficulty.EASY,
        "category_badges": ["Breakfast", "Indian", "Vegetarian", "Gluten-Free"],
        "image_url": "https://images.unsplash.com/photo-1605333556094-1b15112526e0?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Wash flattened rice (poha) in a colander and let it soften.",
            "Heat oil in a pan; add mustard seeds, curry leaves, and green chilies.",
            "Sauté chopped onions and peanuts until golden.",
            "Add turmeric powder and salt, then mix in the softened poha.",
            "Garnish with fresh cilantro and a squeeze of lemon juice."
        ],
        "calories": 250, "protein": 5.0, "carbs": 45.0, "fat": 8.0, "cost_per_serving": 1.50,
        "ingredients": [
            {"quantity": 150.0, "unit": "grams", "item_name": "flattened rice (poha)"},
            {"quantity": 1.0, "unit": "piece", "item_name": "onion"},
            {"quantity": 30.0, "unit": "grams", "item_name": "roasted peanuts"},
            {"quantity": 1.0, "unit": "tsp", "item_name": "mustard seeds"}
        ]
    },
    {
        "title": "Upma",
        "cooking_time": 20,
        "servings": 3,
        "difficulty": RecipeDifficulty.EASY,
        "category_badges": ["Breakfast", "South Indian", "Vegetarian"],
        "image_url": "https://images.unsplash.com/photo-1610398752800-146f2fc9db1f?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Dry roast semolina (rava) until lightly golden and set aside.",
            "Temper mustard seeds, urad dal, curry leaves, and chopped ginger in ghee.",
            "Sauté mixed vegetables (carrots, peas, beans) with onions.",
            "Pour in water, add salt, and bring to a rolling boil.",
            "Slowly stir in the roasted semolina to prevent lumps, cover and simmer until cooked."
        ],
        "calories": 280, "protein": 7.0, "carbs": 48.0, "fat": 9.0, "cost_per_serving": 1.80,
        "ingredients": [
            {"quantity": 200.0, "unit": "grams", "item_name": "semolina (rava)"},
            {"quantity": 2.0, "unit": "tbsp", "item_name": "ghee"},
            {"quantity": 100.0, "unit": "grams", "item_name": "mixed vegetables"},
            {"quantity": 500.0, "unit": "ml", "item_name": "water"}
        ]
    },
    {
        "title": "Aloo Paratha",
        "cooking_time": 30,
        "servings": 4,
        "difficulty": RecipeDifficulty.MEDIUM,
        "category_badges": ["Breakfast", "North Indian", "Vegetarian"],
        "image_url": "https://images.unsplash.com/photo-1599818817738-d65fa36d1b7a?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Knead whole wheat flour with water to make a soft dough.",
            "Boil and mash potatoes, then mix with cumin, coriander, amchur powder, and chilies.",
            "Roll out a small dough circle, place a scoop of filling in the center, and seal it.",
            "Gently roll the stuffed dough flat.",
            "Cook on a hot griddle (tawa) with ghee or butter until crispy brown spots appear."
        ],
        "calories": 350, "protein": 8.0, "carbs": 55.0, "fat": 12.0, "cost_per_serving": 2.00,
        "ingredients": [
            {"quantity": 300.0, "unit": "grams", "item_name": "whole wheat flour"},
            {"quantity": 300.0, "unit": "grams", "item_name": "potatoes"},
            {"quantity": 2.0, "unit": "tbsp", "item_name": "ghee"},
            {"quantity": 1.0, "unit": "tsp", "item_name": "cumin powder"}
        ]
    },
    {
        "title": "Oats Porridge",
        "cooking_time": 10,
        "servings": 1,
        "difficulty": RecipeDifficulty.EASY,
        "category_badges": ["Breakfast", "Healthy", "Vegetarian", "Quick"],
        "image_url": "https://images.unsplash.com/photo-1517673132405-a56a62b18caf?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Combine rolled oats, milk, and a pinch of cinnamon in a saucepan.",
            "Bring to a gentle simmer over medium heat.",
            "Stir continuously until the oats are soft and creamy.",
            "Pour into a bowl and top with fresh berries and sliced almonds.",
            "Drizzle with honey or maple syrup."
        ],
        "calories": 220, "protein": 10.0, "carbs": 35.0, "fat": 5.0, "cost_per_serving": 1.20,
        "ingredients": [
            {"quantity": 50.0, "unit": "grams", "item_name": "rolled oats"},
            {"quantity": 250.0, "unit": "ml", "item_name": "milk"},
            {"quantity": 1.0, "unit": "tbsp", "item_name": "honey"},
            {"quantity": 20.0, "unit": "grams", "item_name": "mixed berries"}
        ]
    }
]

# 2. New Snack Partition Dishes
NEW_SNACK_ITEMS = [
    {
        "title": "Cruffin",
        "cooking_time": 45,
        "servings": 6,
        "difficulty": RecipeDifficulty.HARD,
        "category_badges": ["Snacks", "Bakery", "Dessert", "Vegetarian"],
        "image_url": "https://images.unsplash.com/photo-1509440159596-0249088772ff?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Prepare a laminated croissant dough with high-quality butter.",
            "Cut the chilled dough into strips and roll them loosely.",
            "Place the rolled dough upright into heavily buttered muffin tins.",
            "Proof until doubled in size, then bake at 200°C until deeply golden.",
            "Toss in granulated sugar and pipe with vanilla pastry cream."
        ],
        "calories": 450, "protein": 6.0, "carbs": 42.0, "fat": 28.0, "cost_per_serving": 3.50,
        "ingredients": [
            {"quantity": 500.0, "unit": "grams", "item_name": "croissant dough"},
            {"quantity": 150.0, "unit": "grams", "item_name": "butter"},
            {"quantity": 100.0, "unit": "grams", "item_name": "sugar"},
            {"quantity": 200.0, "unit": "ml", "item_name": "pastry cream"}
        ]
    },
    {
        "title": "Bonut",
        "cooking_time": 30,
        "servings": 8,
        "difficulty": RecipeDifficulty.MEDIUM,
        "category_badges": ["Snacks", "Bakery", "Dessert", "Vegetarian"],
        "image_url": "https://images.unsplash.com/photo-1551024601-bec78aea704b?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Prepare a rich biscuit dough enriched with buttermilk.",
            "Cut the dough into classic ring donut shapes.",
            "Deep fry in hot oil until golden brown on both sides.",
            "Drain briefly on paper towels.",
            "Dip in a thick vanilla or chocolate glaze while still warm."
        ],
        "calories": 380, "protein": 5.0, "carbs": 40.0, "fat": 22.0, "cost_per_serving": 2.00,
        "ingredients": [
            {"quantity": 400.0, "unit": "grams", "item_name": "biscuit dough"},
            {"quantity": 500.0, "unit": "ml", "item_name": "frying oil"},
            {"quantity": 150.0, "unit": "grams", "item_name": "powdered sugar"},
            {"quantity": 50.0, "unit": "ml", "item_name": "milk"}
        ]
    },
    {
        "title": "Croffle",
        "cooking_time": 15,
        "servings": 2,
        "difficulty": RecipeDifficulty.EASY,
        "category_badges": ["Snacks", "Fusion", "Dessert", "Vegetarian"],
        "image_url": "https://images.unsplash.com/photo-1627918451877-22444983e20d?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Take frozen unbaked croissants and let them thaw and proof slightly.",
            "Preheat a waffle iron and lightly butter the plates.",
            "Place the croissant into the waffle iron and press down firmly.",
            "Cook for 3-5 minutes until crispy and caramelized.",
            "Top with whipped cream, strawberries, and maple syrup."
        ],
        "calories": 310, "protein": 4.0, "carbs": 30.0, "fat": 18.0, "cost_per_serving": 2.50,
        "ingredients": [
            {"quantity": 2.0, "unit": "pieces", "item_name": "frozen croissants"},
            {"quantity": 1.0, "unit": "tbsp", "item_name": "butter"},
            {"quantity": 2.0, "unit": "tbsp", "item_name": "maple syrup"},
            {"quantity": 50.0, "unit": "grams", "item_name": "strawberries"}
        ]
    },
    {
        "title": "Duffin",
        "cooking_time": 25,
        "servings": 6,
        "difficulty": RecipeDifficulty.EASY,
        "category_badges": ["Snacks", "Bakery", "Dessert", "Vegetarian"],
        "image_url": "https://images.unsplash.com/photo-1599599811440-1a6bcce1b1bd?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Whisk flour, sugar, baking powder, and nutmeg together.",
            "Mix in wet ingredients (milk, egg, melted butter) until just combined.",
            "Scoop batter into a muffin tin, adding a dollop of raspberry jam in the center of each.",
            "Bake until golden and a toothpick comes out clean.",
            "Dip the warm tops in melted butter and roll in cinnamon sugar."
        ],
        "calories": 290, "protein": 4.0, "carbs": 45.0, "fat": 12.0, "cost_per_serving": 1.80,
        "ingredients": [
            {"quantity": 250.0, "unit": "grams", "item_name": "all-purpose flour"},
            {"quantity": 150.0, "unit": "grams", "item_name": "sugar"},
            {"quantity": 1.0, "unit": "piece", "item_name": "egg"},
            {"quantity": 3.0, "unit": "tbsp", "item_name": "raspberry jam"}
        ]
    },
    {
        "title": "Sugar Rush Stack",
        "cooking_time": 15,
        "servings": 2,
        "difficulty": RecipeDifficulty.EASY,
        "category_badges": ["Snacks", "Dessert", "Vegetarian", "Sweet"],
        "image_url": "https://images.unsplash.com/photo-1528207776546-365bb710ee93?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Stack warm chocolate chip cookies and mini pancakes alternately.",
            "Drizzle heavily with warm chocolate sauce and caramel.",
            "Top with a large scoop of vanilla bean ice cream.",
            "Sprinkle crushed honeycomb and rainbow sprinkles.",
            "Serve immediately before the ice cream fully melts."
        ],
        "calories": 750, "protein": 8.0, "carbs": 110.0, "fat": 35.0, "cost_per_serving": 4.50,
        "ingredients": [
            {"quantity": 4.0, "unit": "pieces", "item_name": "chocolate chip cookies"},
            {"quantity": 4.0, "unit": "pieces", "item_name": "mini pancakes"},
            {"quantity": 2.0, "unit": "scoops", "item_name": "vanilla ice cream"},
            {"quantity": 3.0, "unit": "tbsp", "item_name": "chocolate sauce"}
        ]
    },
    {
        "title": "Mochi Donut",
        "cooking_time": 40,
        "servings": 8,
        "difficulty": RecipeDifficulty.MEDIUM,
        "category_badges": ["Snacks", "Fusion", "Dessert", "Vegetarian"],
        "image_url": "https://images.unsplash.com/photo-1621236378699-8597faf6a176?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Mix sweet glutinous rice flour (mochiko) with soft tofu and sugar.",
            "Knead into a smooth dough, then shape into small balls.",
            "Connect the balls in a ring shape on squares of parchment paper.",
            "Deep fry the rings (parchment and all, it will peel off) until golden.",
            "Glaze with matcha or strawberry icing."
        ],
        "calories": 280, "protein": 3.0, "carbs": 48.0, "fat": 8.0, "cost_per_serving": 2.20,
        "ingredients": [
            {"quantity": 250.0, "unit": "grams", "item_name": "glutinous rice flour (mochiko)"},
            {"quantity": 150.0, "unit": "grams", "item_name": "silken tofu"},
            {"quantity": 500.0, "unit": "ml", "item_name": "frying oil"},
            {"quantity": 100.0, "unit": "grams", "item_name": "matcha glaze"}
        ]
    },
    {
        "title": "Kung Pao Chicken Wings",
        "cooking_time": 45,
        "servings": 4,
        "difficulty": RecipeDifficulty.MEDIUM,
        "category_badges": ["Snacks", "Fusion", "Asian", "Non-Veg"],
        "image_url": "https://images.unsplash.com/photo-1608039829572-78524f79c4c7?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Toss chicken wings in cornstarch, salt, and pepper.",
            "Bake or fry until very crispy and golden brown.",
            "In a wok, heat oil and toast dried red chilies and Sichuan peppercorns.",
            "Stir in a sauce of soy, vinegar, sugar, and ginger-garlic paste.",
            "Toss the crispy wings in the sauce along with roasted peanuts and scallions."
        ],
        "calories": 520, "protein": 35.0, "carbs": 12.0, "fat": 38.0, "cost_per_serving": 4.50,
        "ingredients": [
            {"quantity": 1.0, "unit": "kg", "item_name": "chicken wings"},
            {"quantity": 50.0, "unit": "grams", "item_name": "cornstarch"},
            {"quantity": 50.0, "unit": "grams", "item_name": "roasted peanuts"},
            {"quantity": 3.0, "unit": "tbsp", "item_name": "soy sauce"}
        ]
    },
    {
        "title": "Buffalo Chicken Egg Rolls",
        "cooking_time": 30,
        "servings": 6,
        "difficulty": RecipeDifficulty.MEDIUM,
        "category_badges": ["Snacks", "Fusion", "American-Asian", "Non-Veg"],
        "image_url": "https://images.unsplash.com/photo-1544025162-811c757fb4a7?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Mix shredded cooked chicken with buffalo sauce and cream cheese.",
            "Place a spoonful of the filling into an egg roll wrapper.",
            "Tuck the sides in and roll tightly, sealing the edge with water.",
            "Deep fry until the wrappers are crispy and golden brown.",
            "Serve immediately with a side of blue cheese or ranch dressing."
        ],
        "calories": 400, "protein": 18.0, "carbs": 25.0, "fat": 25.0, "cost_per_serving": 3.00,
        "ingredients": [
            {"quantity": 12.0, "unit": "pieces", "item_name": "egg roll wrappers"},
            {"quantity": 300.0, "unit": "grams", "item_name": "shredded chicken"},
            {"quantity": 100.0, "unit": "ml", "item_name": "buffalo sauce"},
            {"quantity": 150.0, "unit": "grams", "item_name": "cream cheese"}
        ]
    },
    {
        "title": "Naan-chos",
        "cooking_time": 15,
        "servings": 4,
        "difficulty": RecipeDifficulty.EASY,
        "category_badges": ["Snacks", "Fusion", "Indian-Mexican", "Vegetarian"],
        "image_url": "https://images.unsplash.com/photo-1582169505937-b9992bd01ed9?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Cut pre-made naan breads into triangles.",
            "Bake or air-fry the naan triangles until they are crispy like chips.",
            "Arrange on a platter and top with warm paneer tikka masala.",
            "Sprinkle generously with mozzarella and melt under the broiler.",
            "Garnish with chopped red onions, cilantro, and a drizzle of mint chutney."
        ],
        "calories": 550, "protein": 18.0, "carbs": 60.0, "fat": 28.0, "cost_per_serving": 3.80,
        "ingredients": [
            {"quantity": 3.0, "unit": "pieces", "item_name": "naan bread"},
            {"quantity": 250.0, "unit": "grams", "item_name": "paneer tikka masala"},
            {"quantity": 150.0, "unit": "grams", "item_name": "mozzarella cheese"},
            {"quantity": 2.0, "unit": "tbsp", "item_name": "mint chutney"}
        ]
    },
    {
        "title": "Kimchi Fries",
        "cooking_time": 30,
        "servings": 3,
        "difficulty": RecipeDifficulty.EASY,
        "category_badges": ["Snacks", "Fusion", "Korean-American", "Vegetarian"],
        "image_url": "https://images.unsplash.com/photo-1596797038530-2c107229654b?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Bake or fry a batch of crispy French fries.",
            "Finely chop fermented kimchi and sauté it quickly in a pan with butter.",
            "Pile the hot fries on a plate and layer the sautéed kimchi on top.",
            "Drizzle generously with spicy gochujang mayo and melted cheddar cheese.",
            "Garnish with chopped scallions and toasted sesame seeds."
        ],
        "calories": 480, "protein": 10.0, "carbs": 55.0, "fat": 25.0, "cost_per_serving": 4.00,
        "ingredients": [
            {"quantity": 400.0, "unit": "grams", "item_name": "french fries"},
            {"quantity": 150.0, "unit": "grams", "item_name": "kimchi"},
            {"quantity": 50.0, "unit": "grams", "item_name": "cheddar cheese"},
            {"quantity": 3.0, "unit": "tbsp", "item_name": "gochujang mayo"}
        ]
    }
]

# Items to scrub from Breakfast and re-map to Snacks
MIGRATE_TO_SNACKS = ["Dhokla", "Vada Pav", "Cruffin", "Bonut", "Croffle", "Duffin", "Sugar Rush Stack"]

async def seed_morning_and_snacks():
    async with AsyncSessionLocal() as session:
        # 1) Clean up existing DB rows (Migrate "Dhokla", "Vada Pav" from Breakfast to Snacks)
        result = await session.execute(select(Recipe))
        all_recipes = result.scalars().all()
        migrated_count = 0
        
        for recipe in all_recipes:
            # Check if this recipe title matches our migration list
            is_target = any(target.lower() in recipe.title.lower() for target in MIGRATE_TO_SNACKS)
            if is_target:
                badges = list(recipe.category_badges)
                needs_update = False
                
                # Remove Breakfast
                if "Breakfast" in badges:
                    badges.remove("Breakfast")
                    needs_update = True
                    
                # Add Snacks
                if "Snacks" not in badges:
                    badges.insert(0, "Snacks")
                    needs_update = True
                    
                if needs_update:
                    # Reassign to trigger SQLAlchemy JSON mutability
                    recipe.category_badges = badges
                    migrated_count += 1

        # 2) Insert Authentic Breakfast items
        new_breakfast_count = 0
        for data in NEW_BREAKFAST_ITEMS:
            res = await session.execute(select(Recipe).where(Recipe.title == data["title"]))
            if not res.scalars().first():
                ingredients_data = data.pop("ingredients")
                new_recipe = Recipe(**data)
                session.add(new_recipe)
                await session.flush()
                for ing in ingredients_data:
                    session.add(Ingredient(recipe_id=new_recipe.id, **ing))
                new_breakfast_count += 1
                
        # 3) Insert New Snack items
        new_snacks_count = 0
        for data in NEW_SNACK_ITEMS:
            res = await session.execute(select(Recipe).where(Recipe.title == data["title"]))
            if not res.scalars().first():
                ingredients_data = data.pop("ingredients")
                new_recipe = Recipe(**data)
                session.add(new_recipe)
                await session.flush()
                for ing in ingredients_data:
                    session.add(Ingredient(recipe_id=new_recipe.id, **ing))
                new_snacks_count += 1

        await session.commit()
        
        total_ops = migrated_count + new_breakfast_count + new_snacks_count
        print("\n" + "="*80)
        print(" 🌅 MORNING MENU & SNACKS PARTITION SEEDED SUCCESSFULLY ")
        print("="*80)
        print(f"  Existing Recipes Migrated to 'Snacks'    : {migrated_count}")
        print(f"  New Authentic Breakfast Recipes Injected : {new_breakfast_count}")
        print(f"  New Fusion Snack Recipes Injected        : {new_snacks_count}")
        print(f"  Total Dynamic Operations Committed       : {total_ops}")
        print("="*80 + "\n")
        logger.info(f"Committed {total_ops} operations to data warehouse.")

if __name__ == "__main__":
    asyncio.run(seed_morning_and_snacks())
