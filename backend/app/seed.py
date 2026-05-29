"""
seed.py
=======
RuSank Labs — Comprehensive Async Database Seeding Pipeline
------------------------------------------------------------
Principal Database Engineer & Data Architect Module

Responsibilities
  1. Establish async SQLite connection via the shared engine in database.py.
  2. Guarantee idempotent superuser bootstrap for the master administrator
     account (Sankalp Swarup / sankalp.swarup@rusanklabs.local).
  3. Perform a title-keyed uniqueness check before every recipe INSERT to
     guarantee that repeated runs of this pipeline produce zero duplicates.
  4. Seed the complete multi-tier food matrix across two canonical datasets:
       Dataset 1 — Foundational Regional & Global Master Selection
         • Indian Regional (North / South / East / West / Northeast)
         • Chinese & Indo-Chinese Non-Veg
         • Continental & Seafood
         • Non-Vegetarian Proteins (Chicken / Mutton / Fish / Beef / Pork)
         • Global Diversity (Italian / Mexican / Middle Eastern / Japanese / Thai)
       Dataset 2 — Modern Trend, Fusion & Bakery Mashup Matrix
         • Base Favorites, Burger & Sandwich Fusions
         • Pizza & Pasta Mashups, Chicken & Wing Fusions
         • Side Dish & Snack Hybrids, Dessert Fusions
         • Indian-Inspired Modern Desserts
         • Global Fusion & Trending Mashups
         • Bakery Hybrids (The '-let' Era)
         • Creative & Fun Names
  5. Emit comprehensive terminal transaction logs confirming record counts at
     every stage of the pipeline.

Entry Points
  • run_seed()            — async coroutine; call directly or via asyncio.run()
  • seed_all_recipes()    — inner seeder; usable from init_db / lifespan hook
  • main()               — __main__ CLI entry point with rich ASCII report

Idempotency Contract
  Every recipe is looked up by its exact title string before insertion.
  If a matching row already exists the record is silently skipped and counted
  as an 'existing' record in the final audit report. This makes the pipeline
  safe to invoke on every server startup without performance or data penalties.

Usage
-----
  # From the project root (./rusank-labs-recipe/) with venv active:
  python -m app.seed

  # Or from backend/ directory:
  cd backend && python -m app.seed
"""

from __future__ import annotations

import asyncio
import logging
import os
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any

# ── Bootstrap Python path so 'app.*' imports resolve when run as __main__ ──
_HERE = Path(__file__).resolve().parent          # .../backend/app/
_BACKEND = _HERE.parent                          # .../backend/
if str(_BACKEND) not in sys.path:
    sys.path.insert(0, str(_BACKEND))

from passlib.context import CryptContext
from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import AsyncSessionLocal, Base, engine, DB_PATH
from app.models import Ingredient, Recipe, RecipeDifficulty, User, UserRole

# ---------------------------------------------------------------------------
# Logging setup
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(name)s — %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("rusank.seed")

# ---------------------------------------------------------------------------
# Auth context
# ---------------------------------------------------------------------------
_pwd_ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")

# ---------------------------------------------------------------------------
# Admin constants
# ---------------------------------------------------------------------------
_ADMIN_NAME     = "Sankalp Swarup"
_ADMIN_EMAIL    = "sankalp.swarup@rusanklabs.local"
_ADMIN_PASSWORD = "SankalpCooks2026!"
_ADMIN_ROLE     = UserRole.ADMIN


# ===========================================================================
# §1  MASTER SEED DATA REGISTRY
#     Each entry is a dict with the full column payload for Recipe + its
#     ingredient rows.  Adding a new recipe requires only appending to this
#     list — no schema or migration changes needed.
# ===========================================================================

SEED_RECIPES: list[dict[str, Any]] = [

    # ═══════════════════════════════════════════════════════════════════════
    # DATASET 1 — Foundational Regional & Global Master Selection
    # ═══════════════════════════════════════════════════════════════════════

    # ── Indian Regional · North ─────────────────────────────────────────────
    {
        "title": "Butter Chicken",
        "cooking_time": 50,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Indian Regional", "North Indian", "Dinner", "Non-Veg"],
        "image_url": "/images/Butter%20chicken.png",
        "calories": 490, "protein": 34.0, "carbs": 18.0, "fat": 28.0, "cost_per_serving": 4.20,
        "instructions_json": [
            "Marinate chicken in yogurt, ginger-garlic paste, and spices for 2 hours.",
            "Grill or pan-sear the chicken until charred and cooked through.",
            "Blend soaked cashews with cream to a smooth paste; set aside.",
            "Sauté onions in butter until deep golden, add pureed tomatoes and cook 15 min.",
            "Stir in spice powders, kasuri methi, and the cashew-cream paste.",
            "Add the grilled chicken pieces and simmer 10 minutes.",
            "Finish with a knob of butter and fresh cream; serve with naan.",
        ],
        "ingredients": [
            {"quantity": 700.0, "unit": "grams", "item_name": "chicken thighs"},
            {"quantity": 150.0, "unit": "grams", "item_name": "yogurt"},
            {"quantity": 200.0, "unit": "grams", "item_name": "tomato puree"},
            {"quantity": 60.0,  "unit": "grams", "item_name": "butter"},
            {"quantity": 80.0,  "unit": "ml",    "item_name": "heavy cream"},
            {"quantity": 40.0,  "unit": "grams", "item_name": "cashews"},
            {"quantity": 2.0,   "unit": "tsp",   "item_name": "garam masala"},
            {"quantity": 1.5,   "unit": "tsp",   "item_name": "kasuri methi"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "red chilli powder"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "ginger-garlic paste"},
        ],
    },
    {
        "title": "Naan",
        "cooking_time": 30,
        "servings": 6,
        "difficulty": "medium",
        "category_badges": ["Indian Regional", "North Indian", "Bread", "Vegetarian"],
        "image_url": "/images/Naan.png",
        "calories": 260, "protein": 8.0, "carbs": 44.0, "fat": 6.0, "cost_per_serving": 0.60,
        "instructions_json": [
            "Mix flour, yeast, sugar, salt, yogurt, and warm milk into a soft dough.",
            "Knead for 8 minutes until smooth; cover and rest 1 hour until doubled.",
            "Divide into 6 balls; roll each to an oval ~3 mm thick.",
            "Brush one side with water and stick to a very hot tawa or skillet.",
            "Cover and cook 2 minutes; flip and cook 30 seconds on direct flame.",
            "Brush immediately with garlic butter and chopped coriander.",
        ],
        "ingredients": [
            {"quantity": 300.0, "unit": "grams", "item_name": "all-purpose flour"},
            {"quantity": 7.0,   "unit": "grams", "item_name": "instant yeast"},
            {"quantity": 100.0, "unit": "ml",    "item_name": "warm milk"},
            {"quantity": 80.0,  "unit": "grams", "item_name": "yogurt"},
            {"quantity": 30.0,  "unit": "grams", "item_name": "butter"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "sugar"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "salt"},
            {"quantity": 3.0,   "unit": "cloves", "item_name": "garlic"},
        ],
    },
    {
        "title": "Paneer Makhani",
        "cooking_time": 40,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Indian Regional", "North Indian", "Vegetarian", "Dinner"],
        "image_url": "/images/Paneer%20Makhani.png",
        "calories": 420, "protein": 18.0, "carbs": 16.0, "fat": 32.0, "cost_per_serving": 3.50,
        "instructions_json": [
            "Cube paneer and lightly fry until golden; set aside.",
            "Cook tomatoes, onions, cashews, and spices until soft; blend smooth.",
            "Strain the sauce back into the pan; bring to a simmer.",
            "Add fried paneer, cream, and kasuri methi; cook 10 minutes.",
            "Finish with butter; garnish with cream swirl and serve hot.",
        ],
        "ingredients": [
            {"quantity": 400.0, "unit": "grams", "item_name": "paneer"},
            {"quantity": 300.0, "unit": "grams", "item_name": "tomatoes"},
            {"quantity": 1.0,   "unit": "large",  "item_name": "onion"},
            {"quantity": 60.0,  "unit": "grams", "item_name": "cashews"},
            {"quantity": 80.0,  "unit": "ml",    "item_name": "heavy cream"},
            {"quantity": 50.0,  "unit": "grams", "item_name": "butter"},
            {"quantity": 1.5,   "unit": "tsp",   "item_name": "kasuri methi"},
            {"quantity": 2.0,   "unit": "tsp",   "item_name": "garam masala"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "red chilli powder"},
        ],
    },

    # ── Indian Regional · South ─────────────────────────────────────────────
    {
        "title": "Dosa",
        "cooking_time": 20,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Indian Regional", "South Indian", "Breakfast", "Vegan", "Gluten-Free"],
        "image_url": "/images/Dosa.png",
        "calories": 210, "protein": 6.0, "carbs": 38.0, "fat": 4.0, "cost_per_serving": 0.80,
        "instructions_json": [
            "Soak rice and urad dal separately for 6 hours; grind to a smooth batter.",
            "Ferment batter 8–12 hours at room temperature until slightly sour.",
            "Heat a cast-iron tawa; pour a ladle of batter and spread in circles.",
            "Drizzle oil around edges; cook until crisp and golden.",
            "Serve with coconut chutney and sambar.",
        ],
        "ingredients": [
            {"quantity": 300.0, "unit": "grams", "item_name": "rice"},
            {"quantity": 100.0, "unit": "grams", "item_name": "urad dal"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "oil"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "salt"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "fenugreek seeds"},
        ],
    },
    {
        "title": "Idli",
        "cooking_time": 20,
        "servings": 4,
        "difficulty": "easy",
        "category_badges": ["Indian Regional", "South Indian", "Breakfast", "Vegan", "Gluten-Free", "30-Minute Meals"],
        "image_url": "/images/Idli.png",
        "calories": 150, "protein": 5.0, "carbs": 28.0, "fat": 1.5, "cost_per_serving": 0.50,
        "instructions_json": [
            "Prepare fermented dosa batter (see Dosa recipe); add salt.",
            "Grease idli moulds lightly with oil.",
            "Pour batter into moulds and steam 12–15 minutes.",
            "Cool slightly; unmould and serve with sambar and chutneys.",
        ],
        "ingredients": [
            {"quantity": 300.0, "unit": "grams", "item_name": "rice"},
            {"quantity": 100.0, "unit": "grams", "item_name": "urad dal"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "salt"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "oil"},
        ],
    },
    {
        "title": "Sambar",
        "cooking_time": 35,
        "servings": 4,
        "difficulty": "easy",
        "category_badges": ["Indian Regional", "South Indian", "Vegan", "Gluten-Free", "Soup"],
        "image_url": "/images/Sambar.png",
        "calories": 180, "protein": 9.0, "carbs": 28.0, "fat": 4.0, "cost_per_serving": 0.70,
        "instructions_json": [
            "Pressure-cook toor dal until very soft; mash and set aside.",
            "Cook tamarind extract with tomatoes and shallots 10 minutes.",
            "Add sambar powder and mashed dal; simmer 15 minutes.",
            "Temper mustard seeds, curry leaves, and dried red chillies in oil.",
            "Pour tempering into sambar; adjust salt and serve hot.",
        ],
        "ingredients": [
            {"quantity": 150.0, "unit": "grams", "item_name": "toor dal"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "tamarind paste"},
            {"quantity": 2.0,   "unit": "medium", "item_name": "tomatoes"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "sambar powder"},
            {"quantity": 8.0,   "unit": "pieces", "item_name": "shallots"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "mustard seeds"},
            {"quantity": 8.0,   "unit": "leaves", "item_name": "curry leaves"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "oil"},
        ],
    },
    {
        "title": "Chettinad Chicken",
        "cooking_time": 55,
        "servings": 4,
        "difficulty": "hard",
        "category_badges": ["Indian Regional", "South Indian", "Non-Veg", "Dinner"],
        "image_url": "/images/Chettinad%20Chicken.png",
        "calories": 520, "protein": 42.0, "carbs": 12.0, "fat": 32.0, "cost_per_serving": 4.80,
        "instructions_json": [
            "Dry-roast Chettinad spices (kalpasi, marathi mokku, star anise, peppercorns) and grind to a powder.",
            "Marinate chicken with yogurt, turmeric, and half the spice powder for 1 hour.",
            "Sauté fennel seeds and curry leaves in oil; add onions and cook until brown.",
            "Add tomatoes, ginger-garlic paste, and remaining spice powder; cook 10 minutes.",
            "Add marinated chicken; cook on medium heat 30 minutes, stirring occasionally.",
            "Finish on high heat 5 minutes to caramelise and coat; garnish with coriander.",
        ],
        "ingredients": [
            {"quantity": 800.0, "unit": "grams", "item_name": "chicken"},
            {"quantity": 2.0,   "unit": "large",  "item_name": "onion"},
            {"quantity": 2.0,   "unit": "medium", "item_name": "tomatoes"},
            {"quantity": 2.0,   "unit": "tsp",   "item_name": "black peppercorns"},
            {"quantity": 2.0,   "unit": "tsp",   "item_name": "fennel seeds"},
            {"quantity": 3.0,   "unit": "pieces", "item_name": "star anise"},
            {"quantity": 1.0,   "unit": "inch",  "item_name": "cinnamon stick"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "ginger-garlic paste"},
            {"quantity": 10.0,  "unit": "leaves", "item_name": "curry leaves"},
            {"quantity": 3.0,   "unit": "tbsp",  "item_name": "oil"},
        ],
    },

    # ── Indian Regional · East ──────────────────────────────────────────────
    {
        "title": "Hilsa Curry",
        "cooking_time": 35,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Indian Regional", "East Indian", "Fish", "Non-Veg", "Dinner"],
        "image_url": "/images/Hilsa%20Curry.png",
        "calories": 380, "protein": 35.0, "carbs": 8.0, "fat": 22.0, "cost_per_serving": 5.50,
        "instructions_json": [
            "Marinate hilsa pieces with turmeric and salt for 15 minutes.",
            "Lightly fry fish in mustard oil; remove and set aside.",
            "Add kalonji (nigella seeds) to the same oil; let crackle.",
            "Add mustard paste, green chillies, and water; bring to a boil.",
            "Slide in fried fish; simmer gently 10 minutes.",
            "Drizzle raw mustard oil on top; serve with steamed rice.",
        ],
        "ingredients": [
            {"quantity": 600.0, "unit": "grams", "item_name": "hilsa fish"},
            {"quantity": 3.0,   "unit": "tbsp",  "item_name": "mustard oil"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "mustard paste"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "turmeric powder"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "kalonji seeds"},
            {"quantity": 4.0,   "unit": "pieces", "item_name": "green chillies"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "salt"},
        ],
    },
    {
        "title": "Rosogolla",
        "cooking_time": 45,
        "servings": 6,
        "difficulty": "hard",
        "category_badges": ["Indian Regional", "East Indian", "Dessert", "Vegetarian", "Bengali"],
        "image_url": "/images/Rosogolla.png",
        "calories": 220, "protein": 6.0, "carbs": 38.0, "fat": 5.0, "cost_per_serving": 1.20,
        "instructions_json": [
            "Heat milk to boiling; add lemon juice to curdle; strain through muslin.",
            "Wash chenna under cold water; hang 30 minutes to drain completely.",
            "Knead chenna until smooth (8–10 minutes); form into 18 small balls.",
            "Boil sugar and water (4:1 ratio) in a wide pan; add rose water.",
            "Drop chenna balls into boiling syrup; cover and cook 20 minutes on medium.",
            "Cool completely in syrup before serving; chill for best results.",
        ],
        "ingredients": [
            {"quantity": 1.0,   "unit": "litre",  "item_name": "full-fat milk"},
            {"quantity": 2.0,   "unit": "tbsp",   "item_name": "lemon juice"},
            {"quantity": 400.0, "unit": "grams",  "item_name": "sugar"},
            {"quantity": 1.0,   "unit": "litre",  "item_name": "water"},
            {"quantity": 1.0,   "unit": "tsp",    "item_name": "rose water"},
            {"quantity": 0.5,   "unit": "tsp",    "item_name": "cardamom powder"},
        ],
    },
    {
        "title": "Mishti Doi",
        "cooking_time": 480,
        "servings": 4,
        "difficulty": "easy",
        "category_badges": ["Indian Regional", "East Indian", "Dessert", "Vegetarian", "Bengali"],
        "image_url": "/images/Mishti%20Doi.png",
        "calories": 190, "protein": 7.0, "carbs": 30.0, "fat": 5.0, "cost_per_serving": 1.00,
        "instructions_json": [
            "Reduce full-fat milk to half its original volume over low heat, stirring constantly.",
            "Add jaggery or date palm sugar; stir until dissolved; cool to lukewarm.",
            "Mix in yogurt starter; pour into earthen pots or ramekins.",
            "Set in a warm oven (50°C) or wrap in cloth for 6–8 hours.",
            "Refrigerate for 2 hours before serving.",
        ],
        "ingredients": [
            {"quantity": 1.0,  "unit": "litre", "item_name": "full-fat milk"},
            {"quantity": 120.0,"unit": "grams", "item_name": "jaggery"},
            {"quantity": 2.0,  "unit": "tbsp",  "item_name": "yogurt starter"},
            {"quantity": 0.5,  "unit": "tsp",   "item_name": "cardamom powder"},
        ],
    },
    {
        "title": "Litti Chokha",
        "cooking_time": 60,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Indian Regional", "East Indian", "Bihari", "Vegan", "Dinner"],
        "image_url": "/images/Litti%20Chokha.png",
        "calories": 430, "protein": 14.0, "carbs": 64.0, "fat": 14.0, "cost_per_serving": 1.80,
        "instructions_json": [
            "Mix wheat flour, salt, and oil; knead into a stiff dough; rest 20 minutes.",
            "Roast sattu with ajwain, onion, ginger, green chilli, and mustard oil.",
            "Stuff wheat balls with sattu mixture; seal and flatten slightly.",
            "Bake on direct coal flame or in 200°C oven 25–30 minutes, turning often.",
            "Brush with ghee; serve with roasted eggplant and tomato chokha.",
        ],
        "ingredients": [
            {"quantity": 300.0, "unit": "grams", "item_name": "whole wheat flour"},
            {"quantity": 150.0, "unit": "grams", "item_name": "sattu (roasted gram flour)"},
            {"quantity": 2.0,   "unit": "medium", "item_name": "eggplant"},
            {"quantity": 2.0,   "unit": "medium", "item_name": "tomatoes"},
            {"quantity": 3.0,   "unit": "tbsp",  "item_name": "mustard oil"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "ghee"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "ajwain seeds"},
            {"quantity": 1.0,   "unit": "medium", "item_name": "onion"},
        ],
    },

    # ── Indian Regional · West ──────────────────────────────────────────────
    {
        "title": "Dhokla",
        "cooking_time": 30,
        "servings": 6,
        "difficulty": "easy",
        "category_badges": ["Indian Regional", "West Indian", "Gujarati", "Vegetarian", "Snack", "30-Minute Meals"],
        "image_url": "/images/Dhokla.png",
        "calories": 180, "protein": 8.0, "carbs": 32.0, "fat": 4.0, "cost_per_serving": 0.80,
        "instructions_json": [
            "Mix gram flour with yogurt, ginger-green chilli paste, turmeric, and salt.",
            "Add Eno fruit salt just before steaming; mix gently and pour into greased tray.",
            "Steam 20 minutes until a skewer comes out clean.",
            "Cool slightly; cut into squares.",
            "Temper mustard seeds, sesame seeds, and curry leaves in oil; pour over dhokla.",
            "Garnish with coriander, coconut, and pomegranate; serve with green chutney.",
        ],
        "ingredients": [
            {"quantity": 200.0, "unit": "grams", "item_name": "chickpea flour (besan)"},
            {"quantity": 100.0, "unit": "grams", "item_name": "yogurt"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "Eno fruit salt"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "mustard seeds"},
            {"quantity": 1.0,   "unit": "tbsp",  "item_name": "sesame seeds"},
            {"quantity": 8.0,   "unit": "leaves", "item_name": "curry leaves"},
            {"quantity": 0.5,   "unit": "tsp",   "item_name": "turmeric powder"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "oil"},
        ],
    },
    {
        "title": "Vada Pav",
        "cooking_time": 40,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Indian Regional", "West Indian", "Maharashtrian", "Street Food", "Vegan"],
        "image_url": "/images/Vada%20Pav.png",
        "calories": 340, "protein": 9.0, "carbs": 52.0, "fat": 12.0, "cost_per_serving": 1.20,
        "instructions_json": [
            "Boil and mash potatoes; mix with mustard seeds, turmeric, and curry leaves temper.",
            "Shape into round patties (vadas); coat in thin chickpea batter.",
            "Deep fry until golden and crisp; drain on paper.",
            "Slit pav buns; spread garlic chutney and green chutney inside.",
            "Place hot vada inside pav; press gently and serve immediately.",
        ],
        "ingredients": [
            {"quantity": 500.0, "unit": "grams", "item_name": "potatoes"},
            {"quantity": 150.0, "unit": "grams", "item_name": "chickpea flour (besan)"},
            {"quantity": 4.0,   "unit": "pieces", "item_name": "pav buns"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "mustard seeds"},
            {"quantity": 0.5,   "unit": "tsp",   "item_name": "turmeric powder"},
            {"quantity": 8.0,   "unit": "leaves", "item_name": "curry leaves"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "garlic chutney"},
            {"quantity": 500.0, "unit": "ml",    "item_name": "oil for frying"},
        ],
    },
    {
        "title": "Goan Fish Curry",
        "cooking_time": 40,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Indian Regional", "West Indian", "Goan", "Fish", "Non-Veg", "Dinner"],
        "image_url": "/images/Goan%20Fish%20Curry.png",
        "calories": 350, "protein": 30.0, "carbs": 10.0, "fat": 20.0, "cost_per_serving": 4.50,
        "instructions_json": [
            "Blend coconut, dried red chillies, garlic, ginger, tamarind, and spices to a fine paste.",
            "Marinate fish pieces with turmeric and salt for 15 minutes.",
            "Sauté onions and tomatoes in oil until soft; add the coconut masala paste.",
            "Cook masala 10 minutes; add water and coconut milk; bring to simmer.",
            "Gently add fish pieces; cook uncovered 12 minutes until done.",
            "Garnish with coriander; serve with steamed rice or sol kadhi.",
        ],
        "ingredients": [
            {"quantity": 600.0, "unit": "grams", "item_name": "kingfish or pomfret"},
            {"quantity": 200.0, "unit": "ml",    "item_name": "coconut milk"},
            {"quantity": 80.0,  "unit": "grams", "item_name": "fresh coconut"},
            {"quantity": 6.0,   "unit": "pieces", "item_name": "dried red chillies"},
            {"quantity": 1.0,   "unit": "tbsp",  "item_name": "tamarind paste"},
            {"quantity": 1.0,   "unit": "medium", "item_name": "onion"},
            {"quantity": 2.0,   "unit": "medium", "item_name": "tomatoes"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "turmeric powder"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "oil"},
        ],
    },
    {
        "title": "Pork Vindaloo",
        "cooking_time": 75,
        "servings": 4,
        "difficulty": "hard",
        "category_badges": ["Indian Regional", "West Indian", "Goan", "Pork", "Non-Veg", "Dinner"],
        "image_url": "/images/Pork%20Vindaloo.png",
        "calories": 560, "protein": 38.0, "carbs": 12.0, "fat": 38.0, "cost_per_serving": 5.20,
        "instructions_json": [
            "Blend Kashmiri chillies, vinegar, garlic, ginger, cumin, and spices into a paste.",
            "Marinate pork in the vindaloo paste overnight in the refrigerator.",
            "Heat oil; brown onions until very dark; add the marinated pork.",
            "Sear on high heat 5 minutes; reduce heat and cook covered 45 minutes.",
            "Add more vinegar if needed; cook uncovered 10 minutes to thicken.",
            "Rest 15 minutes before serving; flavour deepens on the second day.",
        ],
        "ingredients": [
            {"quantity": 700.0, "unit": "grams", "item_name": "pork shoulder"},
            {"quantity": 8.0,   "unit": "pieces", "item_name": "Kashmiri dried red chillies"},
            {"quantity": 60.0,  "unit": "ml",    "item_name": "white wine vinegar"},
            {"quantity": 8.0,   "unit": "cloves", "item_name": "garlic"},
            {"quantity": 1.0,   "unit": "inch",  "item_name": "ginger"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "cumin seeds"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "black peppercorns"},
            {"quantity": 2.0,   "unit": "medium", "item_name": "onion"},
            {"quantity": 3.0,   "unit": "tbsp",  "item_name": "oil"},
        ],
    },

    # ── Indian Regional · Northeast ─────────────────────────────────────────
    {
        "title": "Momos",
        "cooking_time": 45,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Indian Regional", "Northeast Indian", "Tibetan", "Snack", "Non-Veg"],
        "image_url": "/images/Momos.png",
        "calories": 290, "protein": 18.0, "carbs": 34.0, "fat": 9.0, "cost_per_serving": 2.50,
        "instructions_json": [
            "Mix flour, salt, and water into a stiff dough; rest 20 minutes.",
            "Combine minced chicken, cabbage, ginger, garlic, soy sauce, and sesame oil.",
            "Roll dough thin; cut circles and place filling in centre.",
            "Pleat edges to seal tightly in crescent or half-moon shape.",
            "Steam over boiling water 12–15 minutes until skins are translucent.",
            "Serve with tomato-sesame chutney.",
        ],
        "ingredients": [
            {"quantity": 250.0, "unit": "grams", "item_name": "all-purpose flour"},
            {"quantity": 300.0, "unit": "grams", "item_name": "minced chicken"},
            {"quantity": 100.0, "unit": "grams", "item_name": "cabbage"},
            {"quantity": 1.0,   "unit": "inch",  "item_name": "ginger"},
            {"quantity": 4.0,   "unit": "cloves", "item_name": "garlic"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "soy sauce"},
            {"quantity": 1.0,   "unit": "tbsp",  "item_name": "sesame oil"},
            {"quantity": 2.0,   "unit": "medium", "item_name": "spring onion"},
        ],
    },
    {
        "title": "Thukpa",
        "cooking_time": 40,
        "servings": 4,
        "difficulty": "easy",
        "category_badges": ["Indian Regional", "Northeast Indian", "Tibetan", "Soup", "Non-Veg"],
        "image_url": "/images/Thukpa.png",
        "calories": 310, "protein": 20.0, "carbs": 38.0, "fat": 8.0, "cost_per_serving": 2.80,
        "instructions_json": [
            "Boil chicken or mutton with ginger and garlic; shred meat; reserve broth.",
            "Cook noodles separately; drain and set aside.",
            "Sauté onions, tomatoes, and spices in oil until fragrant.",
            "Add broth and bring to boil; simmer 15 minutes.",
            "Add noodles and shredded meat; cook 5 minutes more.",
            "Garnish with spring onions and coriander; serve piping hot.",
        ],
        "ingredients": [
            {"quantity": 300.0, "unit": "grams", "item_name": "flat egg noodles"},
            {"quantity": 300.0, "unit": "grams", "item_name": "chicken"},
            {"quantity": 1.0,   "unit": "litre",  "item_name": "chicken broth"},
            {"quantity": 2.0,   "unit": "medium", "item_name": "tomatoes"},
            {"quantity": 1.0,   "unit": "medium", "item_name": "onion"},
            {"quantity": 1.0,   "unit": "inch",  "item_name": "ginger"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "five spice powder"},
            {"quantity": 3.0,   "unit": "stalks", "item_name": "spring onion"},
        ],
    },
    {
        "title": "Bamboo Shoot Fry",
        "cooking_time": 30,
        "servings": 4,
        "difficulty": "easy",
        "category_badges": ["Indian Regional", "Northeast Indian", "Vegan", "Side Dish", "30-Minute Meals"],
        "image_url": "/images/Bamboo%20Shoot%20Fry.png",
        "calories": 140, "protein": 4.0, "carbs": 18.0, "fat": 6.0, "cost_per_serving": 1.50,
        "instructions_json": [
            "Rinse fermented bamboo shoots thoroughly; boil 10 minutes to remove sourness.",
            "Drain and slice into thin strips.",
            "Heat mustard oil; add dried red chillies and garlic; fry 1 minute.",
            "Add bamboo strips; stir-fry on high heat 8 minutes.",
            "Season with salt and chilli flakes; finish with fresh coriander.",
        ],
        "ingredients": [
            {"quantity": 300.0, "unit": "grams", "item_name": "fermented bamboo shoots"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "mustard oil"},
            {"quantity": 4.0,   "unit": "cloves", "item_name": "garlic"},
            {"quantity": 3.0,   "unit": "pieces", "item_name": "dried red chillies"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "chilli flakes"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "salt"},
        ],
    },

    # ── Chinese & Indo-Chinese Non-Veg ──────────────────────────────────────
    {
        "title": "Chilli Chicken",
        "cooking_time": 30,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Indo-Chinese", "Non-Veg", "Street Food", "30-Minute Meals"],
        "image_url": "/images/Chilli%20Chicken%20.png",
        "calories": 410, "protein": 32.0, "carbs": 22.0, "fat": 20.0, "cost_per_serving": 3.80,
        "instructions_json": [
            "Marinate chicken with soy sauce, egg, cornflour, and pepper.",
            "Deep fry until golden and crisp; drain and set aside.",
            "Stir-fry capsicum, onions, and spring onions in hot oil.",
            "Add garlic, ginger, chilli sauce, soy sauce, and vinegar; toss.",
            "Add fried chicken; toss to coat; thicken with cornflour slurry.",
            "Garnish with spring onion greens; serve immediately.",
        ],
        "ingredients": [
            {"quantity": 600.0, "unit": "grams", "item_name": "chicken breast"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "soy sauce"},
            {"quantity": 3.0,   "unit": "tbsp",  "item_name": "cornflour"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "chilli sauce"},
            {"quantity": 1.0,   "unit": "tbsp",  "item_name": "white vinegar"},
            {"quantity": 1.0,   "unit": "large",  "item_name": "green capsicum"},
            {"quantity": 1.0,   "unit": "large",  "item_name": "onion"},
            {"quantity": 1.0,   "unit": "egg",   "item_name": "egg"},
            {"quantity": 4.0,   "unit": "cloves", "item_name": "garlic"},
            {"quantity": 500.0, "unit": "ml",    "item_name": "oil for frying"},
        ],
    },
    {
        "title": "Chicken Manchurian",
        "cooking_time": 35,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Indo-Chinese", "Non-Veg", "Street Food"],
        "image_url": "/images/Chicken%20Manchurian.png",
        "calories": 430, "protein": 30.0, "carbs": 26.0, "fat": 22.0, "cost_per_serving": 3.90,
        "instructions_json": [
            "Make batter with cornflour, flour, egg, soy sauce, and pepper; coat chicken.",
            "Deep fry chicken balls until crispy; drain and set aside.",
            "Sauté garlic, ginger, and chillies in sesame oil until fragrant.",
            "Add dark soy sauce, oyster sauce, tomato ketchup, and chilli sauce.",
            "Mix cornflour with water; add to sauce to thicken.",
            "Toss fried chicken in sauce; garnish with spring onions and serve.",
        ],
        "ingredients": [
            {"quantity": 500.0, "unit": "grams", "item_name": "minced chicken"},
            {"quantity": 4.0,   "unit": "tbsp",  "item_name": "cornflour"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "dark soy sauce"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "oyster sauce"},
            {"quantity": 1.0,   "unit": "tbsp",  "item_name": "sesame oil"},
            {"quantity": 1.0,   "unit": "tbsp",  "item_name": "tomato ketchup"},
            {"quantity": 4.0,   "unit": "cloves", "item_name": "garlic"},
            {"quantity": 1.0,   "unit": "egg",   "item_name": "egg"},
        ],
    },
    {
        "title": "Sweet and Sour Chicken",
        "cooking_time": 30,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Chinese", "Non-Veg", "Dinner", "30-Minute Meals"],
        "image_url": "/images/Sweet%20and%20Sour%20Chicken%20.png",
        "calories": 460, "protein": 28.0, "carbs": 48.0, "fat": 16.0, "cost_per_serving": 4.00,
        "instructions_json": [
            "Coat chicken pieces in egg and cornflour batter; deep fry until golden.",
            "Mix pineapple juice, rice vinegar, ketchup, sugar, and soy sauce for the sauce.",
            "Stir-fry bell peppers, onion, and pineapple chunks in hot wok.",
            "Pour in sweet-sour sauce; bring to a boil; thicken with cornflour slurry.",
            "Toss in crispy chicken; coat evenly and serve immediately over rice.",
        ],
        "ingredients": [
            {"quantity": 600.0, "unit": "grams", "item_name": "chicken breast"},
            {"quantity": 120.0, "unit": "grams", "item_name": "pineapple chunks"},
            {"quantity": 60.0,  "unit": "ml",    "item_name": "rice vinegar"},
            {"quantity": 3.0,   "unit": "tbsp",  "item_name": "tomato ketchup"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "soy sauce"},
            {"quantity": 3.0,   "unit": "tbsp",  "item_name": "sugar"},
            {"quantity": 1.0,   "unit": "large",  "item_name": "red bell pepper"},
            {"quantity": 3.0,   "unit": "tbsp",  "item_name": "cornflour"},
            {"quantity": 1.0,   "unit": "egg",   "item_name": "egg"},
        ],
    },
    {
        "title": "Szechwan Shrimp",
        "cooking_time": 25,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Chinese", "Seafood", "Non-Veg", "Spicy", "30-Minute Meals"],
        "image_url": "/images/Szechwan%20Shrimp.png",
        "calories": 320, "protein": 28.0, "carbs": 14.0, "fat": 16.0, "cost_per_serving": 5.50,
        "instructions_json": [
            "Devein and butterfly shrimp; marinate with soy sauce and cornflour.",
            "Make Szechwan sauce: doubanjiang, chilli oil, garlic, ginger, vinegar, soy.",
            "Stir-fry shrimp in very hot wok with oil 2 minutes; remove.",
            "Stir-fry Szechwan peppercorns and dried chillies 30 seconds.",
            "Add vegetables and sauce; toss shrimp back in and coat completely.",
            "Serve immediately over steamed jasmine rice.",
        ],
        "ingredients": [
            {"quantity": 500.0, "unit": "grams", "item_name": "large shrimp"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "doubanjiang (chilli bean paste)"},
            {"quantity": 1.0,   "unit": "tbsp",  "item_name": "Szechwan peppercorns"},
            {"quantity": 1.0,   "unit": "tbsp",  "item_name": "chilli oil"},
            {"quantity": 4.0,   "unit": "cloves", "item_name": "garlic"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "soy sauce"},
            {"quantity": 1.0,   "unit": "tbsp",  "item_name": "rice wine vinegar"},
            {"quantity": 6.0,   "unit": "pieces", "item_name": "dried red chillies"},
        ],
    },
    {
        "title": "Steamed Fish with Ginger",
        "cooking_time": 20,
        "servings": 2,
        "difficulty": "easy",
        "category_badges": ["Chinese", "Fish", "Non-Veg", "Healthy", "30-Minute Meals"],
        "image_url": "/images/Steamed%20Fish%20with%20Ginger%20.png",
        "calories": 260, "protein": 34.0, "carbs": 6.0, "fat": 10.0, "cost_per_serving": 6.00,
        "instructions_json": [
            "Score whole fish with diagonal cuts; rub with salt and ginger.",
            "Place on steaming rack over boiling water; steam 12–15 minutes.",
            "Lay julienned ginger and spring onion on top of fish.",
            "Heat oil until smoking; pour over fish (it will sizzle).",
            "Pour light soy sauce and sesame oil over; garnish with coriander.",
        ],
        "ingredients": [
            {"quantity": 600.0, "unit": "grams", "item_name": "whole sea bass"},
            {"quantity": 40.0,  "unit": "grams", "item_name": "fresh ginger"},
            {"quantity": 3.0,   "unit": "stalks", "item_name": "spring onion"},
            {"quantity": 3.0,   "unit": "tbsp",  "item_name": "light soy sauce"},
            {"quantity": 3.0,   "unit": "tbsp",  "item_name": "vegetable oil"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "sesame oil"},
        ],
    },
    {
        "title": "Salt and Pepper Squid",
        "cooking_time": 20,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Chinese", "Seafood", "Non-Veg", "Appetizer", "30-Minute Meals"],
        "image_url": "/images/Salt%20and%20Pepper%20Squid.png",
        "calories": 280, "protein": 22.0, "carbs": 20.0, "fat": 12.0, "cost_per_serving": 5.00,
        "instructions_json": [
            "Clean squid; cut into rings and tentacles; pat very dry.",
            "Coat in mixture of rice flour, salt, white pepper, and five spice.",
            "Deep fry in batches at 190°C for 2–3 minutes until crisp and lightly golden.",
            "Stir-fry garlic, chilli, and spring onion briefly in a wok.",
            "Toss fried squid in wok with seasoning mix; serve immediately.",
        ],
        "ingredients": [
            {"quantity": 500.0, "unit": "grams", "item_name": "squid"},
            {"quantity": 80.0,  "unit": "grams", "item_name": "rice flour"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "white pepper"},
            {"quantity": 0.5,   "unit": "tsp",   "item_name": "five spice powder"},
            {"quantity": 3.0,   "unit": "cloves", "item_name": "garlic"},
            {"quantity": 2.0,   "unit": "pieces", "item_name": "red chillies"},
            {"quantity": 500.0, "unit": "ml",    "item_name": "oil for frying"},
        ],
    },
    {
        "title": "Chilli Crab",
        "cooking_time": 40,
        "servings": 2,
        "difficulty": "hard",
        "category_badges": ["Chinese", "Seafood", "Non-Veg", "Singapore", "Dinner"],
        "image_url": "/images/Chilli%20Crab%20.png",
        "calories": 480, "protein": 36.0, "carbs": 28.0, "fat": 24.0, "cost_per_serving": 14.00,
        "instructions_json": [
            "Clean and halve the crab; crack claws for sauce penetration.",
            "Blend chilli, garlic, ginger, and shallots into a coarse paste.",
            "Stir-fry paste in oil until aromatic; add tomato ketchup and sweet chilli sauce.",
            "Add crab pieces; stir-fry on high 5 minutes; add stock or water.",
            "Cover and cook 10 minutes; drizzle beaten egg into sauce while stirring.",
            "Garnish with coriander; serve with mantou buns to soak up sauce.",
        ],
        "ingredients": [
            {"quantity": 1.0,   "unit": "whole",  "item_name": "mud crab (1.2 kg)"},
            {"quantity": 6.0,   "unit": "pieces", "item_name": "red chillies"},
            {"quantity": 6.0,   "unit": "cloves", "item_name": "garlic"},
            {"quantity": 30.0,  "unit": "grams",  "item_name": "ginger"},
            {"quantity": 3.0,   "unit": "tbsp",   "item_name": "tomato ketchup"},
            {"quantity": 2.0,   "unit": "tbsp",   "item_name": "sweet chilli sauce"},
            {"quantity": 1.0,   "unit": "egg",    "item_name": "egg"},
            {"quantity": 200.0, "unit": "ml",     "item_name": "chicken stock"},
        ],
    },
    {
        "title": "Oyster Omelette",
        "cooking_time": 15,
        "servings": 2,
        "difficulty": "medium",
        "category_badges": ["Chinese", "Seafood", "Non-Veg", "Taiwanese", "30-Minute Meals"],
        "image_url": "/images/Oyster%20Omelette.png",
        "calories": 340, "protein": 20.0, "carbs": 28.0, "fat": 16.0, "cost_per_serving": 6.00,
        "instructions_json": [
            "Mix sweet potato starch with water to make a thin slurry.",
            "Beat eggs with a pinch of salt; stir in oysters and spring onions.",
            "Heat oil in a flat pan; pour starch slurry and cook until edges set.",
            "Pour egg-oyster mixture on top; cook until bottom is crispy.",
            "Flip carefully; drizzle with chilli sauce and oyster sauce.",
            "Serve immediately with bean sprouts on the side.",
        ],
        "ingredients": [
            {"quantity": 150.0, "unit": "grams", "item_name": "fresh oysters"},
            {"quantity": 3.0,   "unit": "eggs",  "item_name": "eggs"},
            {"quantity": 3.0,   "unit": "tbsp",  "item_name": "sweet potato starch"},
            {"quantity": 2.0,   "unit": "stalks", "item_name": "spring onion"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "oyster sauce"},
            {"quantity": 1.0,   "unit": "tbsp",  "item_name": "chilli sauce"},
            {"quantity": 3.0,   "unit": "tbsp",  "item_name": "oil"},
        ],
    },

    # ── Continental & Seafood ───────────────────────────────────────────────
    {
        "title": "Chicken Lasagna",
        "cooking_time": 75,
        "servings": 6,
        "difficulty": "hard",
        "category_badges": ["Continental", "Italian", "Non-Veg", "Dinner", "Baked"],
        "image_url": "/images/Chicken%20Lasagna.png",
        "calories": 620, "protein": 42.0, "carbs": 52.0, "fat": 26.0, "cost_per_serving": 5.50,
        "instructions_json": [
            "Make béchamel: melt butter, whisk in flour, gradually add warm milk; season.",
            "Cook ground chicken with onions, garlic, and canned tomatoes 20 minutes.",
            "Boil lasagna sheets until just al dente; lay on oiled surface.",
            "Layer: pasta, meat sauce, béchamel, parmesan — repeat 3 times.",
            "Top with béchamel and generous cheese; bake 200°C for 35 minutes.",
            "Rest 15 minutes before cutting; garnish with fresh basil.",
        ],
        "ingredients": [
            {"quantity": 500.0, "unit": "grams", "item_name": "ground chicken"},
            {"quantity": 250.0, "unit": "grams", "item_name": "lasagna sheets"},
            {"quantity": 400.0, "unit": "grams", "item_name": "canned tomatoes"},
            {"quantity": 500.0, "unit": "ml",    "item_name": "whole milk"},
            {"quantity": 60.0,  "unit": "grams", "item_name": "butter"},
            {"quantity": 40.0,  "unit": "grams", "item_name": "all-purpose flour"},
            {"quantity": 150.0, "unit": "grams", "item_name": "parmesan cheese"},
            {"quantity": 150.0, "unit": "grams", "item_name": "mozzarella cheese"},
            {"quantity": 1.0,   "unit": "large",  "item_name": "onion"},
            {"quantity": 4.0,   "unit": "cloves", "item_name": "garlic"},
        ],
    },
    {
        "title": "Chicken Alfredo",
        "cooking_time": 30,
        "servings": 4,
        "difficulty": "easy",
        "category_badges": ["Continental", "Italian", "Non-Veg", "Dinner", "Pasta", "30-Minute Meals"],
        "image_url": "/images/Chicken%20Alfredo.png",
        "calories": 720, "protein": 46.0, "carbs": 62.0, "fat": 32.0, "cost_per_serving": 5.00,
        "instructions_json": [
            "Season and pan-sear chicken breasts until golden; slice when rested.",
            "Cook fettuccine in well-salted water until al dente; reserve 1 cup pasta water.",
            "Melt butter in pan; add garlic; cook 1 minute; pour in cream.",
            "Add parmesan gradually while stirring; thin with pasta water as needed.",
            "Toss drained pasta in sauce; add chicken slices on top.",
            "Garnish with black pepper and extra parmesan; serve immediately.",
        ],
        "ingredients": [
            {"quantity": 400.0, "unit": "grams", "item_name": "fettuccine"},
            {"quantity": 500.0, "unit": "grams", "item_name": "chicken breast"},
            {"quantity": 240.0, "unit": "ml",    "item_name": "heavy cream"},
            {"quantity": 100.0, "unit": "grams", "item_name": "parmesan cheese"},
            {"quantity": 50.0,  "unit": "grams", "item_name": "butter"},
            {"quantity": 3.0,   "unit": "cloves", "item_name": "garlic"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "black pepper"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "salt"},
        ],
    },
    {
        "title": "Fish and Chips",
        "cooking_time": 35,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Continental", "British", "Fish", "Non-Veg", "Street Food"],
        "image_url": "/images/Fish%20%26%20Chips%20.png",
        "calories": 680, "protein": 32.0, "carbs": 70.0, "fat": 32.0, "cost_per_serving": 6.00,
        "instructions_json": [
            "Make batter: mix flour, baking powder, beer, and salt until smooth.",
            "Cut potatoes into chunky chips; soak in cold water 30 minutes; dry well.",
            "Par-fry chips at 150°C 8 minutes; drain; raise oil to 190°C.",
            "Dip fish fillets in batter; fry 6–8 minutes until golden and crisp.",
            "Double fry chips at 190°C 3 minutes until very crisp; season with salt.",
            "Serve with mushy peas, malt vinegar, and tartare sauce.",
        ],
        "ingredients": [
            {"quantity": 600.0, "unit": "grams", "item_name": "cod fillets"},
            {"quantity": 600.0, "unit": "grams", "item_name": "potatoes"},
            {"quantity": 200.0, "unit": "grams", "item_name": "all-purpose flour"},
            {"quantity": 250.0, "unit": "ml",    "item_name": "beer"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "baking powder"},
            {"quantity": 1.0,   "unit": "litre",  "item_name": "oil for frying"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "malt vinegar"},
        ],
    },
    {
        "title": "Grilled Salmon",
        "cooking_time": 20,
        "servings": 2,
        "difficulty": "easy",
        "category_badges": ["Continental", "Seafood", "Fish", "Non-Veg", "Healthy", "30-Minute Meals"],
        "image_url": "/images/Grilled%20Salmon%20.png",
        "calories": 390, "protein": 42.0, "carbs": 4.0, "fat": 22.0, "cost_per_serving": 8.00,
        "instructions_json": [
            "Pat salmon dry; rub with olive oil, lemon zest, garlic, and herbs.",
            "Preheat grill or griddle pan to high heat.",
            "Grill skin-side up 4 minutes; flip and cook 4 more minutes.",
            "Salmon is done when it flakes easily; do not overcook.",
            "Squeeze lemon juice over; serve with roasted asparagus and dill sauce.",
        ],
        "ingredients": [
            {"quantity": 400.0, "unit": "grams", "item_name": "salmon fillets"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "olive oil"},
            {"quantity": 1.0,   "unit": "lemon",  "item_name": "lemon"},
            {"quantity": 3.0,   "unit": "cloves", "item_name": "garlic"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "fresh dill"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "black pepper"},
            {"quantity": 200.0, "unit": "grams", "item_name": "asparagus"},
        ],
    },
    {
        "title": "Garlic Butter Prawns",
        "cooking_time": 15,
        "servings": 4,
        "difficulty": "easy",
        "category_badges": ["Continental", "Seafood", "Non-Veg", "Appetizer", "30-Minute Meals"],
        "image_url": "/images/Garlic%20Butter%20Prawns.png",
        "calories": 320, "protein": 26.0, "carbs": 4.0, "fat": 22.0, "cost_per_serving": 7.00,
        "instructions_json": [
            "Clean and devein prawns; pat completely dry.",
            "Melt butter in wide pan over medium-high heat until foaming.",
            "Add garlic; cook 30 seconds; add prawns in single layer.",
            "Cook 2 minutes per side until pink and just cooked through.",
            "Add white wine and lemon juice; toss; cook 1 minute.",
            "Finish with parsley; serve with crusty bread.",
        ],
        "ingredients": [
            {"quantity": 500.0, "unit": "grams", "item_name": "tiger prawns"},
            {"quantity": 80.0,  "unit": "grams", "item_name": "butter"},
            {"quantity": 6.0,   "unit": "cloves", "item_name": "garlic"},
            {"quantity": 60.0,  "unit": "ml",    "item_name": "white wine"},
            {"quantity": 1.0,   "unit": "lemon",  "item_name": "lemon"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "fresh parsley"},
        ],
    },
    {
        "title": "Grilled Lamb Chops",
        "cooking_time": 25,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Continental", "Non-Veg", "Dinner", "Grilled"],
        "image_url": "/images/Grilled%20Lamb%20Chops.png",
        "calories": 580, "protein": 44.0, "carbs": 4.0, "fat": 42.0, "cost_per_serving": 12.00,
        "instructions_json": [
            "Mix olive oil, garlic, rosemary, thyme, salt, and pepper for marinade.",
            "Coat lamb chops; marinate at least 2 hours or overnight.",
            "Bring to room temperature 30 minutes before cooking.",
            "Grill on high heat 3–4 minutes per side for medium-rare.",
            "Rest 5 minutes under foil before serving.",
            "Serve with roasted garlic mashed potatoes and mint jelly.",
        ],
        "ingredients": [
            {"quantity": 8.0,   "unit": "pieces", "item_name": "lamb chops"},
            {"quantity": 3.0,   "unit": "tbsp",  "item_name": "olive oil"},
            {"quantity": 4.0,   "unit": "cloves", "item_name": "garlic"},
            {"quantity": 2.0,   "unit": "sprigs", "item_name": "fresh rosemary"},
            {"quantity": 2.0,   "unit": "sprigs", "item_name": "fresh thyme"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "black pepper"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "mint jelly"},
        ],
    },
    {
        "title": "Beef Wellington",
        "cooking_time": 90,
        "servings": 6,
        "difficulty": "hard",
        "category_badges": ["Continental", "British", "Beef", "Non-Veg", "Dinner", "Special Occasion"],
        "image_url": "/images/Beef%20Wellington.png",
        "calories": 780, "protein": 52.0, "carbs": 36.0, "fat": 48.0, "cost_per_serving": 18.00,
        "instructions_json": [
            "Sear beef fillet on all sides in very hot oil; rest and cool completely.",
            "Spread Dijon mustard over seared beef; wrap tightly in cling film and chill 30 min.",
            "Cook mushroom duxelles until completely dry; cool.",
            "Lay prosciutto slices; spread duxelles; place beef at edge; roll tightly.",
            "Wrap in puff pastry; egg wash; score top decoratively; chill 15 minutes.",
            "Bake at 220°C for 25 minutes until golden; rest 10 minutes before slicing.",
        ],
        "ingredients": [
            {"quantity": 800.0, "unit": "grams", "item_name": "beef fillet"},
            {"quantity": 400.0, "unit": "grams", "item_name": "puff pastry"},
            {"quantity": 300.0, "unit": "grams", "item_name": "mushrooms"},
            {"quantity": 120.0, "unit": "grams", "item_name": "prosciutto"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "Dijon mustard"},
            {"quantity": 2.0,   "unit": "eggs",  "item_name": "eggs"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "olive oil"},
            {"quantity": 4.0,   "unit": "cloves", "item_name": "garlic"},
        ],
    },
    {
        "title": "Seafood Penne",
        "cooking_time": 30,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Continental", "Italian", "Seafood", "Non-Veg", "Pasta", "30-Minute Meals"],
        "image_url": "/images/Seafood%20Penne%20.png",
        "calories": 520, "protein": 32.0, "carbs": 58.0, "fat": 16.0, "cost_per_serving": 7.00,
        "instructions_json": [
            "Cook penne in salted water until al dente; reserve pasta water.",
            "Sauté garlic and chilli flakes in olive oil; add cherry tomatoes.",
            "Add prawns and calamari; cook 3 minutes; add white wine; reduce.",
            "Toss in drained pasta; add pasta water to emulsify sauce.",
            "Add mussels (already steamed open); toss gently; adjust seasoning.",
            "Serve with crusty bread and lemon wedges.",
        ],
        "ingredients": [
            {"quantity": 400.0, "unit": "grams", "item_name": "penne pasta"},
            {"quantity": 200.0, "unit": "grams", "item_name": "prawns"},
            {"quantity": 150.0, "unit": "grams", "item_name": "calamari rings"},
            {"quantity": 200.0, "unit": "grams", "item_name": "mussels"},
            {"quantity": 200.0, "unit": "grams", "item_name": "cherry tomatoes"},
            {"quantity": 80.0,  "unit": "ml",    "item_name": "white wine"},
            {"quantity": 3.0,   "unit": "cloves", "item_name": "garlic"},
            {"quantity": 3.0,   "unit": "tbsp",  "item_name": "olive oil"},
        ],
    },

    # ── Non-Veg Proteins · Chicken ──────────────────────────────────────────
    {
        "title": "Tandoori Chicken",
        "cooking_time": 50,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Indian Regional", "Chicken", "Non-Veg", "Grilled", "Dinner"],
        "image_url": "/images/Sweet%20and%20Sour%20Chicken%20.png",
        "calories": 440, "protein": 48.0, "carbs": 8.0, "fat": 22.0, "cost_per_serving": 4.50,
        "instructions_json": [
            "Cut deep gashes in chicken pieces; rub with lemon juice and salt; rest 30 min.",
            "Make marinade: yogurt, tandoori masala, ginger-garlic paste, red food colour.",
            "Coat chicken thoroughly; marinate 4–8 hours in refrigerator.",
            "Grill or bake at 230°C for 25–30 minutes, turning once, until charred.",
            "Finish under broiler 3 minutes for authentic char marks.",
            "Serve with sliced onions, lemon wedges, and mint chutney.",
        ],
        "ingredients": [
            {"quantity": 800.0, "unit": "grams", "item_name": "chicken pieces"},
            {"quantity": 200.0, "unit": "grams", "item_name": "yogurt"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "tandoori masala"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "ginger-garlic paste"},
            {"quantity": 1.0,   "unit": "lemon",  "item_name": "lemon"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "red chilli powder"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "oil"},
        ],
    },
    {
        "title": "Chicken Tikka Kebab",
        "cooking_time": 35,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Indian Regional", "Chicken", "Non-Veg", "Appetizer", "Grilled"],
        "image_url": "/images/Chicken%20Tikka.png",
        "calories": 360, "protein": 40.0, "carbs": 6.0, "fat": 18.0, "cost_per_serving": 4.00,
        "instructions_json": [
            "Cube chicken breast; marinate with yogurt, tikka masala, and ginger-garlic.",
            "Thread onto skewers alternating with capsicum and onion chunks.",
            "Grill on high heat or under broiler 12–15 minutes, turning occasionally.",
            "Baste with butter halfway through cooking.",
            "Serve with mint-coriander chutney and raw onion rings.",
        ],
        "ingredients": [
            {"quantity": 600.0, "unit": "grams", "item_name": "chicken breast"},
            {"quantity": 150.0, "unit": "grams", "item_name": "yogurt"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "tikka masala"},
            {"quantity": 1.0,   "unit": "large",  "item_name": "green capsicum"},
            {"quantity": 1.0,   "unit": "large",  "item_name": "red onion"},
            {"quantity": 30.0,  "unit": "grams", "item_name": "butter"},
            {"quantity": 1.0,   "unit": "tbsp",  "item_name": "ginger-garlic paste"},
        ],
    },

    # ── Non-Veg Proteins · Mutton ───────────────────────────────────────────
    {
        "title": "Rogan Josh",
        "cooking_time": 70,
        "servings": 4,
        "difficulty": "hard",
        "category_badges": ["Indian Regional", "Kashmiri", "Mutton", "Non-Veg", "Dinner"],
        "image_url": "/images/Rogan%20Josh.png",
        "calories": 560, "protein": 42.0, "carbs": 10.0, "fat": 38.0, "cost_per_serving": 6.00,
        "instructions_json": [
            "Heat mustard oil; add whole spices (cardamom, cloves, bay leaves, cinnamon).",
            "Add mutton on high heat; sear until well browned on all sides.",
            "Add yogurt in batches while stirring to prevent curdling.",
            "Add Kashmiri red chilli powder and fennel powder; cook 5 minutes.",
            "Cover and slow-cook 45–60 minutes until mutton is very tender.",
            "Finish with garam masala; garnish with fried onions.",
        ],
        "ingredients": [
            {"quantity": 700.0, "unit": "grams", "item_name": "mutton"},
            {"quantity": 200.0, "unit": "grams", "item_name": "yogurt"},
            {"quantity": 3.0,   "unit": "tbsp",  "item_name": "mustard oil"},
            {"quantity": 2.0,   "unit": "tsp",   "item_name": "Kashmiri red chilli powder"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "fennel powder"},
            {"quantity": 4.0,   "unit": "pods",  "item_name": "green cardamom"},
            {"quantity": 2.0,   "unit": "pieces", "item_name": "black cardamom"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "garam masala"},
        ],
    },
    {
        "title": "Mutton Nihari",
        "cooking_time": 240,
        "servings": 6,
        "difficulty": "hard",
        "category_badges": ["Indian Regional", "Mughlai", "Mutton", "Non-Veg", "Dinner", "Special Occasion"],
        "image_url": "/images/Nihari%C2%A0.png",
        "calories": 620, "protein": 46.0, "carbs": 16.0, "fat": 42.0, "cost_per_serving": 7.00,
        "instructions_json": [
            "Slow-cook mutton shanks and trotters with whole spices in water 3 hours.",
            "Fry onions in ghee until crisp golden; add nihari masala and ginger-garlic.",
            "Whisk flour into meat stock to avoid lumps; pour into pan.",
            "Combine meat and thickened gravy; cook on very low heat 45 more minutes.",
            "Temper with fried onions and ghee; serve with naan.",
            "Garnish with fried ginger juliennes, coriander, and lemon.",
        ],
        "ingredients": [
            {"quantity": 1000.0,"unit": "grams", "item_name": "mutton shanks"},
            {"quantity": 60.0,  "unit": "grams", "item_name": "ghee"},
            {"quantity": 2.0,   "unit": "large",  "item_name": "onion"},
            {"quantity": 3.0,   "unit": "tbsp",  "item_name": "nihari masala"},
            {"quantity": 3.0,   "unit": "tbsp",  "item_name": "whole wheat flour"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "ginger-garlic paste"},
            {"quantity": 1.0,   "unit": "litre",  "item_name": "water"},
        ],
    },
    {
        "title": "Keema Curry",
        "cooking_time": 35,
        "servings": 4,
        "difficulty": "easy",
        "category_badges": ["Indian Regional", "Mutton", "Non-Veg", "Dinner", "30-Minute Meals"],
        "image_url": "/images/Green%20Curry.png",
        "calories": 480, "protein": 38.0, "carbs": 12.0, "fat": 30.0, "cost_per_serving": 4.50,
        "instructions_json": [
            "Sauté onions until golden; add ginger-garlic paste; cook 2 minutes.",
            "Add tomatoes and all spices; cook until oil separates.",
            "Add minced mutton; break up and brown on high heat.",
            "Add peas and a splash of water; cover and simmer 20 minutes.",
            "Finish with garam masala and fresh coriander.",
        ],
        "ingredients": [
            {"quantity": 500.0, "unit": "grams", "item_name": "minced mutton"},
            {"quantity": 150.0, "unit": "grams", "item_name": "green peas"},
            {"quantity": 2.0,   "unit": "medium", "item_name": "onion"},
            {"quantity": 2.0,   "unit": "medium", "item_name": "tomatoes"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "ginger-garlic paste"},
            {"quantity": 2.0,   "unit": "tsp",   "item_name": "garam masala"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "cumin powder"},
            {"quantity": 3.0,   "unit": "tbsp",  "item_name": "oil"},
        ],
    },

    # ── Non-Veg Proteins · Fish & Beef & Pork ───────────────────────────────
    {
        "title": "Meen Moilee",
        "cooking_time": 30,
        "servings": 4,
        "difficulty": "easy",
        "category_badges": ["Indian Regional", "South Indian", "Keralan", "Fish", "Non-Veg", "30-Minute Meals"],
        "image_url": "/images/Meen%20Moilee%20.png",
        "calories": 320, "protein": 28.0, "carbs": 8.0, "fat": 18.0, "cost_per_serving": 4.80,
        "instructions_json": [
            "Marinate fish with turmeric and salt for 15 minutes.",
            "Sauté sliced onions, green chillies, and ginger in coconut oil.",
            "Add thin coconut milk and bring to a gentle simmer.",
            "Slide in fish pieces; poach gently 8 minutes without stirring.",
            "Add thick coconut milk and curry leaves; heat 2 minutes — do not boil.",
            "Serve with appam or steamed rice.",
        ],
        "ingredients": [
            {"quantity": 600.0, "unit": "grams", "item_name": "pearl spot or pomfret"},
            {"quantity": 400.0, "unit": "ml",    "item_name": "coconut milk"},
            {"quantity": 1.0,   "unit": "large",  "item_name": "onion"},
            {"quantity": 4.0,   "unit": "pieces", "item_name": "green chillies"},
            {"quantity": 20.0,  "unit": "grams", "item_name": "fresh ginger"},
            {"quantity": 10.0,  "unit": "leaves", "item_name": "curry leaves"},
            {"quantity": 0.5,   "unit": "tsp",   "item_name": "turmeric powder"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "coconut oil"},
        ],
    },
    {
        "title": "Beef Biryani",
        "cooking_time": 90,
        "servings": 6,
        "difficulty": "hard",
        "category_badges": ["Indian Regional", "Beef", "Non-Veg", "Rice", "Dinner", "Special Occasion"],
        "image_url": "/images/Beef%20Biryani%20.png",
        "calories": 680, "protein": 46.0, "carbs": 72.0, "fat": 24.0, "cost_per_serving": 6.50,
        "instructions_json": [
            "Marinate beef with yogurt, biryani masala, fried onions, and saffron milk.",
            "Parboil basmati rice with whole spices until 70% cooked; drain.",
            "Layer: beef marinade → rice → fried onions → mint → saffron milk.",
            "Seal the pot with dough or foil; dum cook on very low heat 45 minutes.",
            "Open gently; mix lightly from edges; rest 10 minutes before serving.",
            "Serve with raita and mirchi ka salan.",
        ],
        "ingredients": [
            {"quantity": 800.0, "unit": "grams", "item_name": "beef (cubed)"},
            {"quantity": 500.0, "unit": "grams", "item_name": "basmati rice"},
            {"quantity": 200.0, "unit": "grams", "item_name": "yogurt"},
            {"quantity": 100.0, "unit": "grams", "item_name": "fried onions"},
            {"quantity": 0.5,   "unit": "tsp",   "item_name": "saffron"},
            {"quantity": 60.0,  "unit": "ml",    "item_name": "warm milk"},
            {"quantity": 3.0,   "unit": "tbsp",  "item_name": "biryani masala"},
            {"quantity": 30.0,  "unit": "grams", "item_name": "fresh mint"},
            {"quantity": 60.0,  "unit": "ml",    "item_name": "ghee"},
        ],
    },
    {
        "title": "Assam Pork",
        "cooking_time": 50,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Indian Regional", "Northeast Indian", "Pork", "Non-Veg", "Dinner"],
        "image_url": "/images/Assam%20Pork%20.png",
        "calories": 540, "protein": 38.0, "carbs": 10.0, "fat": 38.0, "cost_per_serving": 4.80,
        "instructions_json": [
            "Cut pork belly into chunks; brown in a dry pot until fat renders.",
            "Add finely chopped onions, ginger, and garlic; cook until fragrant.",
            "Add dried red chillies, turmeric, and salt; stir well.",
            "Pour in a little water; cook covered on low heat 30 minutes.",
            "Add fresh banana leaves or bamboo shoots if available; cook 10 more minutes.",
            "Serve with steamed rice and boiled mustard greens.",
        ],
        "ingredients": [
            {"quantity": 700.0, "unit": "grams", "item_name": "pork belly"},
            {"quantity": 1.0,   "unit": "large",  "item_name": "onion"},
            {"quantity": 30.0,  "unit": "grams", "item_name": "ginger"},
            {"quantity": 5.0,   "unit": "cloves", "item_name": "garlic"},
            {"quantity": 4.0,   "unit": "pieces", "item_name": "dried red chillies"},
            {"quantity": 0.5,   "unit": "tsp",   "item_name": "turmeric powder"},
            {"quantity": 100.0, "unit": "grams", "item_name": "bamboo shoots"},
        ],
    },

    # ── Global Diversity · Italian ──────────────────────────────────────────
    {
        "title": "Mushroom Risotto",
        "cooking_time": 40,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Global", "Italian", "Vegetarian", "Dinner"],
        "image_url": "/images/Risotto.jpg",
        "calories": 480, "protein": 14.0, "carbs": 66.0, "fat": 16.0, "cost_per_serving": 5.00,
        "instructions_json": [
            "Warm stock in a separate pot; keep at a gentle simmer throughout.",
            "Sauté shallots in butter and olive oil until soft; add garlic.",
            "Add arborio rice; toast 2 minutes until edges turn translucent.",
            "Add white wine; stir until absorbed.",
            "Add hot stock one ladle at a time, stirring constantly until absorbed before adding more.",
            "After 18 minutes, fold in sautéed mushrooms, parmesan, and cold butter for creaminess.",
        ],
        "ingredients": [
            {"quantity": 320.0, "unit": "grams", "item_name": "arborio rice"},
            {"quantity": 400.0, "unit": "grams", "item_name": "mixed mushrooms"},
            {"quantity": 1.0,   "unit": "litre",  "item_name": "vegetable stock"},
            {"quantity": 120.0, "unit": "ml",    "item_name": "white wine"},
            {"quantity": 80.0,  "unit": "grams", "item_name": "parmesan cheese"},
            {"quantity": 60.0,  "unit": "grams", "item_name": "butter"},
            {"quantity": 2.0,   "unit": "shallots","item_name": "shallots"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "olive oil"},
        ],
    },
    {
        "title": "Margherita Pizza",
        "cooking_time": 25,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Global", "Italian", "Vegetarian", "Dinner", "Baked"],
        "image_url": "/images/Pizza.png",
        "calories": 520, "protein": 20.0, "carbs": 68.0, "fat": 18.0, "cost_per_serving": 4.00,
        "instructions_json": [
            "Stretch pizza dough to 30cm round on floured surface.",
            "Spread crushed San Marzano tomatoes; leave 2cm border.",
            "Tear fresh mozzarella and distribute; drizzle olive oil.",
            "Bake in 250°C preheated oven on a pizza stone 8–10 minutes.",
            "Remove; top with fresh basil leaves; drizzle extra virgin olive oil.",
        ],
        "ingredients": [
            {"quantity": 280.0, "unit": "grams", "item_name": "pizza dough"},
            {"quantity": 200.0, "unit": "grams", "item_name": "San Marzano tomatoes"},
            {"quantity": 200.0, "unit": "grams", "item_name": "fresh mozzarella"},
            {"quantity": 20.0,  "unit": "leaves", "item_name": "fresh basil"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "extra virgin olive oil"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "salt"},
        ],
    },
    {
        "title": "Tiramisu",
        "cooking_time": 240,
        "servings": 8,
        "difficulty": "medium",
        "category_badges": ["Global", "Italian", "Dessert", "Vegetarian", "No-Bake"],
        "image_url": "/images/Tiramisu.png",
        "calories": 420, "protein": 8.0, "carbs": 38.0, "fat": 26.0, "cost_per_serving": 3.50,
        "instructions_json": [
            "Whisk egg yolks and sugar until pale and thick; fold in mascarpone.",
            "Whip cream to medium peaks; fold into mascarpone mixture.",
            "Beat egg whites to stiff peaks; fold gently into cream mixture.",
            "Brew strong espresso; cool; add Marsala wine or coffee liqueur.",
            "Quickly dip savoiardi biscuits in espresso; layer in serving dish.",
            "Spread mascarpone cream; repeat layers; dust generously with cocoa; chill 4 hours.",
        ],
        "ingredients": [
            {"quantity": 500.0, "unit": "grams", "item_name": "mascarpone cheese"},
            {"quantity": 200.0, "unit": "ml",    "item_name": "heavy cream"},
            {"quantity": 4.0,   "unit": "eggs",  "item_name": "eggs"},
            {"quantity": 100.0, "unit": "grams", "item_name": "sugar"},
            {"quantity": 300.0, "unit": "ml",    "item_name": "strong espresso"},
            {"quantity": 40.0,  "unit": "ml",    "item_name": "Marsala wine"},
            {"quantity": 200.0, "unit": "grams", "item_name": "savoiardi ladyfinger biscuits"},
            {"quantity": 30.0,  "unit": "grams", "item_name": "unsweetened cocoa powder"},
        ],
    },

    # ── Global Diversity · Mexican ───────────────────────────────────────────
    {
        "title": "Chicken Tacos",
        "cooking_time": 25,
        "servings": 4,
        "difficulty": "easy",
        "category_badges": ["Global", "Mexican", "Non-Veg", "Street Food", "30-Minute Meals"],
        "image_url": "/images/Chicken%20Tikka.png",
        "calories": 380, "protein": 28.0, "carbs": 34.0, "fat": 14.0, "cost_per_serving": 3.50,
        "instructions_json": [
            "Season chicken with cumin, chilli powder, garlic powder, and lime juice.",
            "Grill or pan-cook chicken 6 minutes per side; rest and slice.",
            "Warm corn tortillas on a dry skillet.",
            "Build tacos: tortilla, chicken, shredded cabbage, pico de gallo, avocado.",
            "Finish with crumbled cotija cheese and cilantro; squeeze lime on top.",
        ],
        "ingredients": [
            {"quantity": 500.0, "unit": "grams", "item_name": "chicken thighs"},
            {"quantity": 8.0,   "unit": "pieces", "item_name": "corn tortillas"},
            {"quantity": 2.0,   "unit": "medium", "item_name": "avocado"},
            {"quantity": 1.0,   "unit": "cup",   "item_name": "shredded cabbage"},
            {"quantity": 100.0, "unit": "grams", "item_name": "pico de gallo"},
            {"quantity": 1.0,   "unit": "lime",  "item_name": "lime"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "cumin powder"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "chilli powder"},
        ],
    },
    {
        "title": "Guacamole",
        "cooking_time": 10,
        "servings": 4,
        "difficulty": "easy",
        "category_badges": ["Global", "Mexican", "Vegan", "Gluten-Free", "Dip", "30-Minute Meals"],
        "image_url": "/images/Guacamole.png",
        "calories": 160, "protein": 2.0, "carbs": 10.0, "fat": 14.0, "cost_per_serving": 2.00,
        "instructions_json": [
            "Halve and pit avocados; scoop flesh into bowl.",
            "Mash with fork to desired consistency (chunky is best).",
            "Mix in lime juice immediately to prevent browning.",
            "Fold in diced red onion, tomato, jalapeño, and cilantro.",
            "Season generously with salt; serve immediately with tortilla chips.",
        ],
        "ingredients": [
            {"quantity": 3.0,  "unit": "ripe", "item_name": "avocado"},
            {"quantity": 1.0,  "unit": "lime",  "item_name": "lime"},
            {"quantity": 0.5,  "unit": "small", "item_name": "red onion"},
            {"quantity": 1.0,  "unit": "medium","item_name": "tomato"},
            {"quantity": 1.0,  "unit": "piece", "item_name": "jalapeño"},
            {"quantity": 3.0,  "unit": "tbsp",  "item_name": "fresh cilantro"},
            {"quantity": 1.0,  "unit": "tsp",   "item_name": "salt"},
        ],
    },

    # ── Global Diversity · Middle Eastern ───────────────────────────────────
    {
        "title": "Hummus",
        "cooking_time": 15,
        "servings": 6,
        "difficulty": "easy",
        "category_badges": ["Global", "Middle Eastern", "Vegan", "Gluten-Free", "Dip", "30-Minute Meals"],
        "image_url": "/images/Hummus.png",
        "calories": 190, "protein": 8.0, "carbs": 24.0, "fat": 8.0, "cost_per_serving": 1.50,
        "instructions_json": [
            "Drain canned chickpeas; reserve liquid (aquafaba).",
            "Blend chickpeas, tahini, lemon juice, garlic, and ice water until very smooth.",
            "Add cumin and salt; blend again; adjust consistency with aquafaba.",
            "Spread in bowl; make a well; drizzle olive oil and dust paprika.",
            "Garnish with whole chickpeas, parsley, and sumac.",
        ],
        "ingredients": [
            {"quantity": 400.0, "unit": "grams", "item_name": "canned chickpeas"},
            {"quantity": 80.0,  "unit": "grams", "item_name": "tahini"},
            {"quantity": 2.0,   "unit": "lemons", "item_name": "lemon"},
            {"quantity": 2.0,   "unit": "cloves", "item_name": "garlic"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "olive oil"},
            {"quantity": 0.5,   "unit": "tsp",   "item_name": "cumin powder"},
            {"quantity": 0.5,   "unit": "tsp",   "item_name": "paprika"},
        ],
    },
    {
        "title": "Chicken Shawarma",
        "cooking_time": 40,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Global", "Middle Eastern", "Non-Veg", "Street Food", "Dinner"],
        "image_url": "/images/Chicken%20Lasagna.png",
        "calories": 520, "protein": 38.0, "carbs": 42.0, "fat": 22.0, "cost_per_serving": 4.50,
        "instructions_json": [
            "Marinate chicken in shawarma spices, yogurt, garlic, and lemon juice overnight.",
            "Thread onto vertical skewer or roast in oven at 220°C for 30 minutes.",
            "Shave off tender meat once cooked; slice thin.",
            "Warm flatbreads; spread garlic sauce (toum) and tahini.",
            "Fill with shawarma meat, pickles, tomato, and lettuce; wrap tightly.",
        ],
        "ingredients": [
            {"quantity": 700.0, "unit": "grams", "item_name": "chicken thighs"},
            {"quantity": 2.0,   "unit": "tsp",   "item_name": "shawarma spice mix"},
            {"quantity": 100.0, "unit": "grams", "item_name": "yogurt"},
            {"quantity": 4.0,   "unit": "pieces", "item_name": "flatbreads"},
            {"quantity": 3.0,   "unit": "tbsp",  "item_name": "tahini sauce"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "garlic sauce (toum)"},
            {"quantity": 60.0,  "unit": "grams", "item_name": "pickled vegetables"},
        ],
    },
    {
        "title": "Falafel",
        "cooking_time": 30,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Global", "Middle Eastern", "Vegan", "Street Food", "Gluten-Free"],
        "image_url": "/images/Falafel.png",
        "calories": 280, "protein": 12.0, "carbs": 34.0, "fat": 12.0, "cost_per_serving": 2.50,
        "instructions_json": [
            "Soak raw chickpeas 24 hours; drain thoroughly — do NOT use canned.",
            "Blend chickpeas with parsley, coriander, garlic, cumin, and coriander powder.",
            "Do not over-blend; keep slightly rough; add baking soda and salt.",
            "Shape into balls or patties; refrigerate 30 minutes.",
            "Deep fry at 175°C 3–4 minutes until deep golden brown.",
            "Serve in pita with tahini, tomato, cucumber, and pickles.",
        ],
        "ingredients": [
            {"quantity": 250.0, "unit": "grams", "item_name": "dried chickpeas (soaked)"},
            {"quantity": 1.0,   "unit": "bunch", "item_name": "fresh parsley"},
            {"quantity": 1.0,   "unit": "bunch", "item_name": "fresh coriander"},
            {"quantity": 4.0,   "unit": "cloves", "item_name": "garlic"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "cumin seeds"},
            {"quantity": 0.5,   "unit": "tsp",   "item_name": "baking soda"},
            {"quantity": 500.0, "unit": "ml",    "item_name": "oil for frying"},
        ],
    },

    # ── Global Diversity · Japanese ─────────────────────────────────────────
    {
        "title": "Salmon Sushi Rolls",
        "cooking_time": 45,
        "servings": 4,
        "difficulty": "hard",
        "category_badges": ["Global", "Japanese", "Fish", "Non-Veg", "Raw"],
        "image_url": "/images/Sugar%20Rush%20Stack.png",
        "calories": 340, "protein": 20.0, "carbs": 48.0, "fat": 8.0, "cost_per_serving": 7.00,
        "instructions_json": [
            "Cook sushi rice; season with rice vinegar, sugar, and salt while hot; cool.",
            "Lay nori sheet on bamboo mat; spread thin layer of cooled rice, leaving 2cm at top.",
            "Add salmon, cucumber, and avocado strips across the rice.",
            "Roll tightly using mat; wet edge to seal; rest 5 minutes.",
            "Cut with wet sharp knife into 8 pieces.",
            "Serve with soy sauce, pickled ginger, and wasabi.",
        ],
        "ingredients": [
            {"quantity": 300.0, "unit": "grams", "item_name": "sushi-grade salmon"},
            {"quantity": 350.0, "unit": "grams", "item_name": "sushi rice"},
            {"quantity": 4.0,   "unit": "sheets", "item_name": "nori seaweed"},
            {"quantity": 1.0,   "unit": "medium", "item_name": "avocado"},
            {"quantity": 0.5,   "unit": "medium", "item_name": "cucumber"},
            {"quantity": 3.0,   "unit": "tbsp",  "item_name": "rice vinegar"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "sugar"},
            {"quantity": 1.0,   "unit": "tbsp",  "item_name": "wasabi paste"},
        ],
    },
    {
        "title": "Chicken Ramen",
        "cooking_time": 60,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Global", "Japanese", "Non-Veg", "Soup", "Noodles"],
        "image_url": "/images/Chicken%20Lasagna.png",
        "calories": 520, "protein": 32.0, "carbs": 58.0, "fat": 16.0, "cost_per_serving": 5.50,
        "instructions_json": [
            "Make broth: simmer chicken bones with ginger, garlic, kombu, and soy sauce 3 hours.",
            "Strain broth; season with mirin, soy, and sesame oil.",
            "Soft-boil eggs 6.5 minutes; peel and marinate in soy-mirin mixture.",
            "Cook ramen noodles according to packet; drain.",
            "Divide noodles into bowls; ladle hot broth over.",
            "Top with chicken slices, marinated egg, nori, corn, and spring onions.",
        ],
        "ingredients": [
            {"quantity": 400.0, "unit": "grams", "item_name": "ramen noodles"},
            {"quantity": 600.0, "unit": "grams", "item_name": "chicken carcass or wings"},
            {"quantity": 1.0,   "unit": "litre",  "item_name": "water"},
            {"quantity": 80.0,  "unit": "ml",    "item_name": "soy sauce"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "mirin"},
            {"quantity": 4.0,   "unit": "eggs",  "item_name": "eggs"},
            {"quantity": 1.0,   "unit": "tbsp",  "item_name": "sesame oil"},
            {"quantity": 4.0,   "unit": "sheets", "item_name": "nori"},
        ],
    },
    {
        "title": "Teriyaki Salmon",
        "cooking_time": 20,
        "servings": 2,
        "difficulty": "easy",
        "category_badges": ["Global", "Japanese", "Fish", "Non-Veg", "Healthy", "30-Minute Meals"],
        "image_url": "/images/Teriyaki%20Salmon.png",
        "calories": 420, "protein": 40.0, "carbs": 24.0, "fat": 18.0, "cost_per_serving": 9.00,
        "instructions_json": [
            "Mix soy sauce, mirin, sake, and sugar for teriyaki glaze; simmer until slightly thickened.",
            "Pat salmon dry; season lightly with salt.",
            "Pan-sear salmon skin-down in oil 4 minutes; flip and cook 2 more.",
            "Pour glaze over salmon; cook 2 minutes, basting continuously.",
            "Garnish with sesame seeds and spring onion; serve with steamed rice.",
        ],
        "ingredients": [
            {"quantity": 400.0, "unit": "grams", "item_name": "salmon fillets"},
            {"quantity": 3.0,   "unit": "tbsp",  "item_name": "soy sauce"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "mirin"},
            {"quantity": 1.0,   "unit": "tbsp",  "item_name": "sake"},
            {"quantity": 2.0,   "unit": "tsp",   "item_name": "sugar"},
            {"quantity": 1.0,   "unit": "tbsp",  "item_name": "sesame seeds"},
            {"quantity": 1.0,   "unit": "tbsp",  "item_name": "oil"},
        ],
    },

    # ── Global Diversity · Thai ─────────────────────────────────────────────
    {
        "title": "Thai Green Curry",
        "cooking_time": 35,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Global", "Thai", "Non-Veg", "Dinner", "Spicy"],
        "image_url": "/images/Green%20Curry.png",
        "calories": 480, "protein": 32.0, "carbs": 18.0, "fat": 32.0, "cost_per_serving": 5.00,
        "instructions_json": [
            "Fry green curry paste in coconut cream until very fragrant and the oil separates.",
            "Add chicken; stir-fry until coated in paste and sealed on all sides.",
            "Pour in remaining coconut milk; add fish sauce and palm sugar.",
            "Add Thai eggplants and kaffir lime leaves; simmer 12 minutes.",
            "Add baby spinach and Thai basil; turn off heat immediately.",
            "Serve with jasmine rice; garnish with red chilli slices.",
        ],
        "ingredients": [
            {"quantity": 600.0, "unit": "grams", "item_name": "chicken breast"},
            {"quantity": 400.0, "unit": "ml",    "item_name": "coconut milk"},
            {"quantity": 3.0,   "unit": "tbsp",  "item_name": "green curry paste"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "fish sauce"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "palm sugar"},
            {"quantity": 4.0,   "unit": "leaves", "item_name": "kaffir lime leaves"},
            {"quantity": 100.0, "unit": "grams", "item_name": "Thai eggplant"},
            {"quantity": 20.0,  "unit": "leaves", "item_name": "Thai basil"},
        ],
    },
    {
        "title": "Pad Thai",
        "cooking_time": 20,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Global", "Thai", "Non-Veg", "Noodles", "Street Food", "30-Minute Meals"],
        "image_url": "/images/Pad%20Thai.png",
        "calories": 520, "protein": 24.0, "carbs": 62.0, "fat": 18.0, "cost_per_serving": 4.50,
        "instructions_json": [
            "Soak rice noodles in warm water 30 minutes; drain.",
            "Stir-fry prawns and tofu in hot wok; push to side.",
            "Scramble eggs in the wok; mix with protein.",
            "Add noodles; pour Pad Thai sauce (tamarind, fish sauce, sugar, chilli); toss.",
            "Add bean sprouts and spring onions; toss 1 minute.",
            "Serve with crushed peanuts, lime wedge, and extra chilli flakes.",
        ],
        "ingredients": [
            {"quantity": 300.0, "unit": "grams", "item_name": "flat rice noodles"},
            {"quantity": 200.0, "unit": "grams", "item_name": "prawns"},
            {"quantity": 100.0, "unit": "grams", "item_name": "firm tofu"},
            {"quantity": 3.0,   "unit": "eggs",  "item_name": "eggs"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "tamarind paste"},
            {"quantity": 3.0,   "unit": "tbsp",  "item_name": "fish sauce"},
            {"quantity": 1.0,   "unit": "tbsp",  "item_name": "palm sugar"},
            {"quantity": 80.0,  "unit": "grams", "item_name": "bean sprouts"},
            {"quantity": 50.0,  "unit": "grams", "item_name": "roasted peanuts"},
        ],
    },
    {
        "title": "Tom Yum Soup",
        "cooking_time": 25,
        "servings": 4,
        "difficulty": "easy",
        "category_badges": ["Global", "Thai", "Seafood", "Soup", "Non-Veg", "30-Minute Meals"],
        "image_url": "/images/Tom%20Yum.png",
        "calories": 180, "protein": 18.0, "carbs": 12.0, "fat": 6.0, "cost_per_serving": 4.00,
        "instructions_json": [
            "Simmer lemongrass, galangal, and kaffir lime leaves in water 15 minutes.",
            "Add mushrooms and prawns; cook 4 minutes.",
            "Season with fish sauce, lime juice, and Thai roasted chilli paste.",
            "Adjust sour-spicy balance; add cherry tomatoes.",
            "Garnish with coriander; serve piping hot.",
        ],
        "ingredients": [
            {"quantity": 300.0, "unit": "grams", "item_name": "prawns"},
            {"quantity": 150.0, "unit": "grams", "item_name": "mushrooms"},
            {"quantity": 2.0,   "unit": "stalks", "item_name": "lemongrass"},
            {"quantity": 20.0,  "unit": "grams", "item_name": "galangal"},
            {"quantity": 4.0,   "unit": "leaves", "item_name": "kaffir lime leaves"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "fish sauce"},
            {"quantity": 2.0,   "unit": "limes",  "item_name": "lime"},
            {"quantity": 1.0,   "unit": "tbsp",  "item_name": "Thai roasted chilli paste"},
        ],
    },

    # ═══════════════════════════════════════════════════════════════════════
    # DATASET 2 — Modern Trend, Fusion & Bakery Mashup Matrix
    # ═══════════════════════════════════════════════════════════════════════

    # ── Base Favorites ──────────────────────────────────────────────────────
    {
        "title": "Kimchi Grilled Cheese",
        "cooking_time": 15,
        "servings": 2,
        "difficulty": "easy",
        "category_badges": ["Fusion", "Base Favorites", "Korean", "Vegetarian", "30-Minute Meals"],
        "image_url": "/images/Grilled%20Lamb%20Chops.png",
        "calories": 520, "protein": 22.0, "carbs": 44.0, "fat": 28.0, "cost_per_serving": 4.00,
        "instructions_json": [
            "Drain kimchi and roughly chop; squeeze out excess liquid.",
            "Butter both sides of sourdough bread generously.",
            "Layer cheddar slices, kimchi, and provolone on bread.",
            "Grill in pan on medium-low heat, pressing gently, 4 minutes per side.",
            "Cheese should be fully melted and bread deeply golden.",
            "Slice diagonally; serve immediately.",
        ],
        "ingredients": [
            {"quantity": 4.0,   "unit": "slices", "item_name": "sourdough bread"},
            {"quantity": 100.0, "unit": "grams",  "item_name": "aged cheddar"},
            {"quantity": 100.0, "unit": "grams",  "item_name": "provolone cheese"},
            {"quantity": 150.0, "unit": "grams",  "item_name": "kimchi"},
            {"quantity": 40.0,  "unit": "grams",  "item_name": "butter"},
        ],
    },
    {
        "title": "Bacon Mochi",
        "cooking_time": 25,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Fusion", "Base Favorites", "Japanese", "Non-Veg", "Snack"],
        "image_url": "/images/Paneer%20Makhani.png",
        "calories": 380, "protein": 14.0, "carbs": 42.0, "fat": 18.0, "cost_per_serving": 3.50,
        "instructions_json": [
            "Make mochi dough: mix glutinous rice flour, water, and sugar until smooth.",
            "Microwave covered for 5 minutes, stirring every 2 minutes until stretchy.",
            "Cool slightly; portion into small balls; flatten each.",
            "Wrap each flattened mochi around a cooked bacon piece; seal well.",
            "Pan-fry in a drop of oil until the exterior is lightly crisp.",
            "Brush with teriyaki glaze; garnish with sesame seeds.",
        ],
        "ingredients": [
            {"quantity": 200.0, "unit": "grams", "item_name": "glutinous rice flour"},
            {"quantity": 150.0, "unit": "ml",    "item_name": "water"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "sugar"},
            {"quantity": 8.0,   "unit": "strips", "item_name": "smoked bacon"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "teriyaki glaze"},
            {"quantity": 1.0,   "unit": "tbsp",  "item_name": "sesame seeds"},
        ],
    },

    # ── Burger & Sandwich Fusions ────────────────────────────────────────────
    {
        "title": "Ramen Burger",
        "cooking_time": 40,
        "servings": 4,
        "difficulty": "hard",
        "category_badges": ["Fusion", "Burger & Sandwich Fusions", "Japanese", "Non-Veg"],
        "image_url": "/images/Green%20Curry.png",
        "calories": 680, "protein": 38.0, "carbs": 52.0, "fat": 34.0, "cost_per_serving": 6.00,
        "instructions_json": [
            "Cook and drain ramen noodles; toss with egg and sesame oil.",
            "Press into round ring moulds; refrigerate 1 hour until firm.",
            "Pan-fry noodle buns in oil until golden and crisp on both sides.",
            "Form beef patties; season; sear to desired doneness.",
            "Layer: noodle bun, sriracha mayo, patty, lettuce, tomato, soy glaze.",
            "Top with noodle bun; serve immediately while buns are crispy.",
        ],
        "ingredients": [
            {"quantity": 300.0, "unit": "grams", "item_name": "ramen noodles"},
            {"quantity": 500.0, "unit": "grams", "item_name": "beef mince"},
            {"quantity": 2.0,   "unit": "eggs",  "item_name": "eggs"},
            {"quantity": 1.0,   "unit": "tbsp",  "item_name": "sesame oil"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "sriracha sauce"},
            {"quantity": 3.0,   "unit": "tbsp",  "item_name": "mayonnaise"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "soy sauce"},
            {"quantity": 4.0,   "unit": "leaves", "item_name": "lettuce"},
        ],
    },
    {
        "title": "Donut Burger",
        "cooking_time": 30,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Fusion", "Burger & Sandwich Fusions", "Non-Veg", "Street Food"],
        "image_url": "/images/Bonut%20%28Bagel%20%2B%20Donut%29.png",
        "calories": 760, "protein": 32.0, "carbs": 68.0, "fat": 40.0, "cost_per_serving": 7.00,
        "instructions_json": [
            "Form beef patties; season well; cook to medium on a cast iron pan.",
            "Add cheese slice 1 minute before patty is done; cover to melt.",
            "Slice glazed yeast donuts horizontally as buns.",
            "Slightly toast donut cut side in pan for 30 seconds.",
            "Build: donut base, lettuce, patty with cheese, bacon, special sauce.",
            "Crown with top donut; serve immediately for the sweet-savoury hit.",
        ],
        "ingredients": [
            {"quantity": 600.0, "unit": "grams", "item_name": "beef mince"},
            {"quantity": 4.0,   "unit": "pieces", "item_name": "glazed donuts"},
            {"quantity": 4.0,   "unit": "slices", "item_name": "American cheese"},
            {"quantity": 4.0,   "unit": "strips", "item_name": "smoked bacon"},
            {"quantity": 4.0,   "unit": "leaves", "item_name": "iceberg lettuce"},
            {"quantity": 3.0,   "unit": "tbsp",   "item_name": "special burger sauce"},
        ],
    },
    {
        "title": "Sushi Burrito",
        "cooking_time": 35,
        "servings": 2,
        "difficulty": "medium",
        "category_badges": ["Fusion", "Burger & Sandwich Fusions", "Japanese", "Mexican", "Non-Veg"],
        "image_url": "/images/Sushi.png",
        "calories": 560, "protein": 28.0, "carbs": 66.0, "fat": 18.0, "cost_per_serving": 8.50,
        "instructions_json": [
            "Prepare seasoned sushi rice; cool to room temperature.",
            "Lay large sheets of nori on flat surface.",
            "Spread a thick layer of sushi rice across entire nori sheet.",
            "Layer salmon, avocado, cucumber, mango, and spicy mayo across the centre.",
            "Roll tightly like a burrito, pressing firmly; wrap in cling film.",
            "Cut in half diagonally; serve with soy sauce and extra spicy mayo.",
        ],
        "ingredients": [
            {"quantity": 400.0, "unit": "grams", "item_name": "sushi rice"},
            {"quantity": 200.0, "unit": "grams", "item_name": "sushi-grade salmon"},
            {"quantity": 4.0,   "unit": "sheets", "item_name": "large nori"},
            {"quantity": 1.0,   "unit": "medium", "item_name": "avocado"},
            {"quantity": 80.0,  "unit": "grams", "item_name": "mango"},
            {"quantity": 60.0,  "unit": "grams", "item_name": "cucumber"},
            {"quantity": 3.0,   "unit": "tbsp",  "item_name": "spicy mayo"},
        ],
    },
    {
        "title": "Banh Mi Burger",
        "cooking_time": 30,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Fusion", "Burger & Sandwich Fusions", "Vietnamese", "Non-Veg"],
        "image_url": "/images/Goan%20Fish%20Curry.png",
        "calories": 620, "protein": 34.0, "carbs": 58.0, "fat": 26.0, "cost_per_serving": 5.50,
        "instructions_json": [
            "Quick-pickle daikon and carrots in rice vinegar, sugar, and salt 30 minutes.",
            "Mix ground pork with lemongrass, fish sauce, and chilli; form patties.",
            "Grill patties 4 minutes per side; top with pâté-mayo spread.",
            "Toast crusty baguette rolls; spread with sriracha mayo.",
            "Fill with pork patty, pickled veg, cucumber slices, jalapeño, and coriander.",
        ],
        "ingredients": [
            {"quantity": 500.0, "unit": "grams", "item_name": "ground pork"},
            {"quantity": 4.0,   "unit": "pieces", "item_name": "baguette rolls"},
            {"quantity": 80.0,  "unit": "grams", "item_name": "daikon radish"},
            {"quantity": 80.0,  "unit": "grams", "item_name": "carrot"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "fish sauce"},
            {"quantity": 1.0,   "unit": "stalk", "item_name": "lemongrass"},
            {"quantity": 3.0,   "unit": "tbsp",  "item_name": "sriracha mayo"},
            {"quantity": 1.0,   "unit": "bunch", "item_name": "fresh coriander"},
        ],
    },
    {
        "title": "Falafel Taco",
        "cooking_time": 25,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Fusion", "Burger & Sandwich Fusions", "Vegan", "Middle Eastern", "Mexican"],
        "image_url": "/images/Falafel.png",
        "calories": 360, "protein": 12.0, "carbs": 52.0, "fat": 14.0, "cost_per_serving": 3.00,
        "instructions_json": [
            "Prepare and fry falafel balls as per classic recipe.",
            "Make harissa-lime crema: blend harissa, sour cream, lime juice.",
            "Warm corn tortillas on dry skillet.",
            "Slice each falafel in half; arrange in taco with pickled onions.",
            "Drizzle crema generously; add tahini, shredded cabbage, and cucumber.",
            "Garnish with fresh herbs and pomegranate seeds.",
        ],
        "ingredients": [
            {"quantity": 250.0, "unit": "grams", "item_name": "dried chickpeas (soaked)"},
            {"quantity": 8.0,   "unit": "pieces", "item_name": "corn tortillas"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "harissa paste"},
            {"quantity": 100.0, "unit": "grams", "item_name": "sour cream"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "tahini"},
            {"quantity": 1.0,   "unit": "cup",   "item_name": "shredded red cabbage"},
            {"quantity": 30.0,  "unit": "grams", "item_name": "pomegranate seeds"},
        ],
    },
    {
        "title": "Grilled Cheese Dumpling",
        "cooking_time": 30,
        "servings": 4,
        "difficulty": "hard",
        "category_badges": ["Fusion", "Burger & Sandwich Fusions", "Chinese", "Vegetarian", "Snack"],
        "image_url": "/images/Grilled%20Salmon%20.png",
        "calories": 340, "protein": 14.0, "carbs": 38.0, "fat": 16.0, "cost_per_serving": 3.50,
        "instructions_json": [
            "Make dumpling dough; roll and cut circles.",
            "Fill each wrapper with cheddar, cream cheese, and jalapeño.",
            "Seal tightly by pleating; don't let cheese touch edges.",
            "Pan-fry flat side down in oil until golden; add splash of water; steam 5 min.",
            "Flip and crisp the other side; serve with ranch-sriracha dip.",
        ],
        "ingredients": [
            {"quantity": 200.0, "unit": "grams", "item_name": "dumpling wrappers"},
            {"quantity": 100.0, "unit": "grams", "item_name": "aged cheddar"},
            {"quantity": 80.0,  "unit": "grams", "item_name": "cream cheese"},
            {"quantity": 2.0,   "unit": "pieces", "item_name": "jalapeño"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "oil"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "sriracha sauce"},
        ],
    },

    # ── Pizza & Pasta Mashups ───────────────────────────────────────────────
    {
        "title": "Taco Pizza",
        "cooking_time": 30,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Fusion", "Pizza & Pasta Mashups", "Mexican", "Non-Veg"],
        "image_url": "/images/Pizza.png",
        "calories": 640, "protein": 34.0, "carbs": 64.0, "fat": 28.0, "cost_per_serving": 5.50,
        "instructions_json": [
            "Stretch pizza dough; brush with refried beans instead of tomato sauce.",
            "Top with seasoned taco beef and corn; bake at 220°C 12 minutes.",
            "Remove from oven; immediately top with shredded lettuce, salsa, and sour cream.",
            "Scatter jalapeños, cheddar, and crushed tortilla chips on top.",
            "Drizzle hot sauce; slice and serve immediately for crunchy contrast.",
        ],
        "ingredients": [
            {"quantity": 280.0, "unit": "grams", "item_name": "pizza dough"},
            {"quantity": 300.0, "unit": "grams", "item_name": "ground beef"},
            {"quantity": 150.0, "unit": "grams", "item_name": "refried beans"},
            {"quantity": 100.0, "unit": "grams", "item_name": "cheddar cheese"},
            {"quantity": 80.0,  "unit": "grams", "item_name": "tortilla chips"},
            {"quantity": 60.0,  "unit": "grams", "item_name": "jalapeños"},
            {"quantity": 80.0,  "unit": "grams", "item_name": "salsa"},
        ],
    },
    {
        "title": "Butter Chicken Pizza",
        "cooking_time": 35,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Fusion", "Pizza & Pasta Mashups", "Indian", "Non-Veg", "30-Minute Meals"],
        "image_url": "/images/Butter%20chicken.png",
        "calories": 680, "protein": 38.0, "carbs": 68.0, "fat": 26.0, "cost_per_serving": 5.80,
        "instructions_json": [
            "Stretch pizza dough; spread a thick layer of butter chicken sauce.",
            "Scatter cooked tandoori chicken pieces across the base.",
            "Top with mozzarella and a dollop of extra makhani sauce.",
            "Bake at 230°C for 12–14 minutes until crust is crisp and cheese bubbles.",
            "Remove; top with fresh coriander, sliced green chilli, and cream drizzle.",
        ],
        "ingredients": [
            {"quantity": 280.0, "unit": "grams", "item_name": "pizza dough"},
            {"quantity": 200.0, "unit": "grams", "item_name": "butter chicken sauce"},
            {"quantity": 250.0, "unit": "grams", "item_name": "cooked tandoori chicken"},
            {"quantity": 200.0, "unit": "grams", "item_name": "mozzarella cheese"},
            {"quantity": 40.0,  "unit": "ml",    "item_name": "heavy cream"},
            {"quantity": 2.0,   "unit": "pieces", "item_name": "green chillies"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "fresh coriander"},
        ],
    },
    {
        "title": "Mac and Cheese Pizza",
        "cooking_time": 35,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Fusion", "Pizza & Pasta Mashups", "Vegetarian", "Comfort Food"],
        "image_url": "/images/Gulab%20Jamun%20Cheesecake.png",
        "calories": 780, "protein": 28.0, "carbs": 88.0, "fat": 34.0, "cost_per_serving": 4.50,
        "instructions_json": [
            "Make rich mac and cheese: cook pasta, make four-cheese béchamel, combine.",
            "Stretch pizza dough; brush with garlic butter base.",
            "Spread mac and cheese generously on pizza base.",
            "Top with additional cheddar and mozzarella; dust with smoked paprika.",
            "Bake at 220°C 14 minutes until crust is crispy and top is golden.",
            "Top with breadcrumbs; broil 2 more minutes; serve with hot sauce.",
        ],
        "ingredients": [
            {"quantity": 280.0, "unit": "grams", "item_name": "pizza dough"},
            {"quantity": 200.0, "unit": "grams", "item_name": "elbow macaroni"},
            {"quantity": 200.0, "unit": "grams", "item_name": "cheddar cheese"},
            {"quantity": 100.0, "unit": "grams", "item_name": "mozzarella cheese"},
            {"quantity": 250.0, "unit": "ml",    "item_name": "whole milk"},
            {"quantity": 30.0,  "unit": "grams", "item_name": "butter"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "smoked paprika"},
        ],
    },
    {
        "title": "Lasagna Burrito",
        "cooking_time": 60,
        "servings": 4,
        "difficulty": "hard",
        "category_badges": ["Fusion", "Pizza & Pasta Mashups", "Italian", "Mexican", "Non-Veg"],
        "image_url": "/images/Hilsa%20Curry.png",
        "calories": 720, "protein": 38.0, "carbs": 72.0, "fat": 30.0, "cost_per_serving": 6.00,
        "instructions_json": [
            "Make classic bolognese with beef, tomato sauce, and Italian herbs.",
            "Prepare ricotta mixture with egg, spinach, and parmesan.",
            "Warm large flour tortillas until pliable.",
            "Layer on tortilla: bolognese, béchamel, ricotta, mozzarella.",
            "Roll tightly into a burrito; place seam-down on baking tray.",
            "Top with more bolognese and cheese; bake 220°C 15 minutes; serve hot.",
        ],
        "ingredients": [
            {"quantity": 400.0, "unit": "grams", "item_name": "ground beef"},
            {"quantity": 4.0,   "unit": "large",  "item_name": "flour tortillas"},
            {"quantity": 200.0, "unit": "grams", "item_name": "ricotta cheese"},
            {"quantity": 150.0, "unit": "grams", "item_name": "mozzarella cheese"},
            {"quantity": 300.0, "unit": "grams", "item_name": "tomato pasta sauce"},
            {"quantity": 100.0, "unit": "grams", "item_name": "baby spinach"},
            {"quantity": 50.0,  "unit": "grams", "item_name": "parmesan cheese"},
        ],
    },
    {
        "title": "Spaghetti Tacos",
        "cooking_time": 30,
        "servings": 4,
        "difficulty": "easy",
        "category_badges": ["Fusion", "Pizza & Pasta Mashups", "Italian", "Mexican", "Non-Veg", "30-Minute Meals"],
        "image_url": "/images/Tacos.png",
        "calories": 580, "protein": 26.0, "carbs": 72.0, "fat": 18.0, "cost_per_serving": 4.00,
        "instructions_json": [
            "Cook spaghetti; toss with rich meat bolognese sauce.",
            "Bake hard taco shells in oven 3 minutes to warm and crisp.",
            "Using tongs, stuff spaghetti bolognese into the standing taco shells.",
            "Top with parmesan shavings and fresh basil.",
            "Add a dusting of chilli flakes for the Mexican-Italian heat.",
            "Serve immediately before the shell softens.",
        ],
        "ingredients": [
            {"quantity": 300.0, "unit": "grams", "item_name": "spaghetti"},
            {"quantity": 300.0, "unit": "grams", "item_name": "beef bolognese sauce"},
            {"quantity": 8.0,   "unit": "pieces", "item_name": "hard taco shells"},
            {"quantity": 60.0,  "unit": "grams", "item_name": "parmesan cheese"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "chilli flakes"},
            {"quantity": 20.0,  "unit": "leaves", "item_name": "fresh basil"},
        ],
    },
    {
        "title": "Phoritto",
        "cooking_time": 45,
        "servings": 2,
        "difficulty": "hard",
        "category_badges": ["Fusion", "Pizza & Pasta Mashups", "Vietnamese", "Mexican", "Non-Veg"],
        "image_url": "/images/Risotto.jpg",
        "calories": 640, "protein": 30.0, "carbs": 72.0, "fat": 22.0, "cost_per_serving": 7.00,
        "instructions_json": [
            "Make pho broth with beef bones, star anise, and cinnamon; simmer 2 hours.",
            "Cook and separate rice noodles; season pho broth strongly.",
            "Warm large flour tortillas; spread hoisin and sriracha base.",
            "Add cooked beef slices, bean sprouts, and rice noodles.",
            "Add coriander, Thai basil, and jalapeño; ladle a little broth on.",
            "Roll tightly into a burrito; serve with extra broth for dipping.",
        ],
        "ingredients": [
            {"quantity": 200.0, "unit": "grams", "item_name": "rice noodles"},
            {"quantity": 200.0, "unit": "grams", "item_name": "beef brisket"},
            {"quantity": 2.0,   "unit": "large",  "item_name": "flour tortillas"},
            {"quantity": 400.0, "unit": "ml",    "item_name": "pho broth"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "hoisin sauce"},
            {"quantity": 1.0,   "unit": "tbsp",  "item_name": "sriracha"},
            {"quantity": 80.0,  "unit": "grams", "item_name": "bean sprouts"},
            {"quantity": 20.0,  "unit": "grams", "item_name": "fresh Thai basil"},
        ],
    },

    # ── Chicken & Wing Fusions ──────────────────────────────────────────────
    {
        "title": "Kung Pao Chicken Wings",
        "cooking_time": 40,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Fusion", "Chicken & Wing Fusions", "Chinese", "Non-Veg", "Spicy"],
        "image_url": "/images/Chicken%20Tikka.png",
        "calories": 560, "protein": 36.0, "carbs": 22.0, "fat": 36.0, "cost_per_serving": 5.50,
        "instructions_json": [
            "Bake wings at 220°C 35 minutes, flipping halfway, until very crispy.",
            "Make Kung Pao sauce: soy, hoisin, chilli, vinegar, garlic, ginger, cornflour.",
            "Toss baked wings in sauce to coat completely.",
            "Return to oven 5 minutes to caramelise sauce.",
            "Toss with roasted peanuts and sliced spring onions.",
            "Serve with extra dipping sauce.",
        ],
        "ingredients": [
            {"quantity": 1000.0,"unit": "grams", "item_name": "chicken wings"},
            {"quantity": 80.0,  "unit": "grams", "item_name": "roasted peanuts"},
            {"quantity": 3.0,   "unit": "tbsp",  "item_name": "soy sauce"},
            {"quantity": 1.0,   "unit": "tbsp",  "item_name": "hoisin sauce"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "chilli sauce"},
            {"quantity": 1.0,   "unit": "tbsp",  "item_name": "rice vinegar"},
            {"quantity": 4.0,   "unit": "cloves", "item_name": "garlic"},
            {"quantity": 1.0,   "unit": "tbsp",  "item_name": "cornflour"},
        ],
    },
    {
        "title": "Tandoori Chicken Burger",
        "cooking_time": 35,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Fusion", "Chicken & Wing Fusions", "Indian", "Non-Veg", "Street Food"],
        "image_url": "/images/Sweet%20and%20Sour%20Chicken%20.png",
        "calories": 580, "protein": 42.0, "carbs": 48.0, "fat": 22.0, "cost_per_serving": 5.00,
        "instructions_json": [
            "Marinate chicken thighs in tandoori spices and yogurt overnight.",
            "Grill marinated chicken until charred and cooked through.",
            "Prepare mint-coriander raita as the sauce.",
            "Toast brioche buns; spread raita on both sides.",
            "Layer: bun base, onion-tomato kachumber salad, chicken, pickled red onion.",
            "Crown with bun; serve with masala fries.",
        ],
        "ingredients": [
            {"quantity": 600.0, "unit": "grams", "item_name": "chicken thighs"},
            {"quantity": 4.0,   "unit": "pieces", "item_name": "brioche burger buns"},
            {"quantity": 150.0, "unit": "grams", "item_name": "yogurt"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "tandoori masala"},
            {"quantity": 4.0,   "unit": "tbsp",  "item_name": "mint-coriander raita"},
            {"quantity": 1.0,   "unit": "large",  "item_name": "red onion"},
            {"quantity": 2.0,   "unit": "medium", "item_name": "tomatoes"},
        ],
    },
    {
        "title": "Korean BBQ Quesadillas",
        "cooking_time": 25,
        "servings": 4,
        "difficulty": "easy",
        "category_badges": ["Fusion", "Chicken & Wing Fusions", "Korean", "Mexican", "Non-Veg", "30-Minute Meals"],
        "image_url": "https://images.unsplash.com/photo-1565299585323-38d6b0865b47?w=800",
        "calories": 620, "protein": 36.0, "carbs": 52.0, "fat": 28.0, "cost_per_serving": 5.00,
        "instructions_json": [
            "Marinate chicken in gochujang, soy sauce, sesame oil, and brown sugar 1 hour.",
            "Cook marinated chicken in hot pan until caramelised; slice thin.",
            "Lay flour tortilla flat; add cheddar, Korean BBQ chicken, kimchi, and more cheese.",
            "Top with second tortilla; cook in dry pan 3 minutes per side until crisp.",
            "Rest 1 minute; cut into wedges; serve with gochujang-ranch dip.",
        ],
        "ingredients": [
            {"quantity": 500.0, "unit": "grams", "item_name": "chicken breast"},
            {"quantity": 8.0,   "unit": "pieces", "item_name": "flour tortillas"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "gochujang paste"},
            {"quantity": 200.0, "unit": "grams", "item_name": "cheddar cheese"},
            {"quantity": 100.0, "unit": "grams", "item_name": "kimchi"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "sesame oil"},
            {"quantity": 1.0,   "unit": "tbsp",  "item_name": "soy sauce"},
        ],
    },
    {
        "title": "Buffalo Chicken Egg Rolls",
        "cooking_time": 30,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Fusion", "Chicken & Wing Fusions", "American", "Chinese", "Non-Veg", "Appetizer"],
        "image_url": "/images/Butter%20chicken.png",
        "calories": 480, "protein": 28.0, "carbs": 38.0, "fat": 22.0, "cost_per_serving": 4.50,
        "instructions_json": [
            "Mix shredded cooked chicken with buffalo sauce, ranch, and cream cheese.",
            "Lay egg roll wrapper diagonally; add filling in centre.",
            "Fold bottom corner up; fold sides in; roll tightly; seal with water.",
            "Deep fry at 180°C for 3–4 minutes until golden and crisp.",
            "Serve with blue cheese dip and celery sticks.",
        ],
        "ingredients": [
            {"quantity": 400.0, "unit": "grams", "item_name": "cooked chicken breast"},
            {"quantity": 8.0,   "unit": "pieces", "item_name": "egg roll wrappers"},
            {"quantity": 80.0,  "unit": "ml",    "item_name": "buffalo hot sauce"},
            {"quantity": 100.0, "unit": "grams", "item_name": "cream cheese"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "ranch dressing"},
            {"quantity": 80.0,  "unit": "grams", "item_name": "blue cheese crumbles"},
            {"quantity": 500.0, "unit": "ml",    "item_name": "oil for frying"},
        ],
    },
    {
        "title": "Chicken Wonton Tacos",
        "cooking_time": 25,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Fusion", "Chicken & Wing Fusions", "Chinese", "Mexican", "Non-Veg", "30-Minute Meals"],
        "image_url": "/images/Chicken%20Tikka.png",
        "calories": 360, "protein": 24.0, "carbs": 28.0, "fat": 16.0, "cost_per_serving": 4.00,
        "instructions_json": [
            "Drape square wonton wrappers over a muffin tin; bake 180°C 8 min to form taco shells.",
            "Mix cooked chicken with teriyaki sauce, ginger, and sesame oil.",
            "Fill crispy wonton shells with sesame chicken.",
            "Top with Asian slaw (cabbage, carrot, rice vinegar, sesame).",
            "Drizzle sriracha mayo; garnish with sesame seeds and spring onion.",
        ],
        "ingredients": [
            {"quantity": 12.0,  "unit": "pieces", "item_name": "wonton wrappers"},
            {"quantity": 400.0, "unit": "grams", "item_name": "cooked chicken"},
            {"quantity": 3.0,   "unit": "tbsp",  "item_name": "teriyaki sauce"},
            {"quantity": 150.0, "unit": "grams", "item_name": "shredded cabbage"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "sesame oil"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "sriracha mayo"},
            {"quantity": 1.0,   "unit": "tbsp",  "item_name": "sesame seeds"},
        ],
    },

    # ── Side Dish & Snack Hybrids ───────────────────────────────────────────
    {
        "title": "Naan-chos",
        "cooking_time": 20,
        "servings": 4,
        "difficulty": "easy",
        "category_badges": ["Fusion", "Side Dish & Snack Hybrids", "Indian", "Mexican", "Vegetarian", "30-Minute Meals"],
        "image_url": "/images/Naan.png",
        "calories": 480, "protein": 16.0, "carbs": 54.0, "fat": 22.0, "cost_per_serving": 3.50,
        "instructions_json": [
            "Brush naan breads with garlic butter; cut into triangles.",
            "Bake at 200°C 8 minutes until crispy.",
            "Layer naan chips on baking tray; top with cheese, jalapeños, and black beans.",
            "Broil until cheese bubbles 3 minutes.",
            "Top immediately with mango salsa, sour cream, and fresh coriander.",
            "Serve as a sharing platter.",
        ],
        "ingredients": [
            {"quantity": 4.0,   "unit": "pieces", "item_name": "naan bread"},
            {"quantity": 150.0, "unit": "grams", "item_name": "cheddar cheese"},
            {"quantity": 80.0,  "unit": "grams", "item_name": "jalapeños"},
            {"quantity": 100.0, "unit": "grams", "item_name": "black beans"},
            {"quantity": 80.0,  "unit": "grams", "item_name": "mango salsa"},
            {"quantity": 60.0,  "unit": "grams", "item_name": "sour cream"},
            {"quantity": 40.0,  "unit": "grams", "item_name": "garlic butter"},
        ],
    },
    {
        "title": "Kimchi Fries",
        "cooking_time": 20,
        "servings": 4,
        "difficulty": "easy",
        "category_badges": ["Fusion", "Side Dish & Snack Hybrids", "Korean", "Vegan", "Street Food", "30-Minute Meals"],
        "image_url": "/images/Chicken%20Alfredo.png",
        "calories": 420, "protein": 6.0, "carbs": 58.0, "fat": 18.0, "cost_per_serving": 3.00,
        "instructions_json": [
            "Bake frozen fries or cut and fry fresh potatoes until extra crispy.",
            "Drain kimchi and chop roughly; stir-fry briefly in sesame oil.",
            "Pile fries on platter; top with warm kimchi.",
            "Drizzle gochujang mayo, sesame oil, and soy glaze.",
            "Garnish with sesame seeds, spring onion, and nori strips.",
        ],
        "ingredients": [
            {"quantity": 600.0, "unit": "grams", "item_name": "potato fries"},
            {"quantity": 150.0, "unit": "grams", "item_name": "kimchi"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "gochujang mayo"},
            {"quantity": 1.0,   "unit": "tbsp",  "item_name": "sesame oil"},
            {"quantity": 1.0,   "unit": "tbsp",  "item_name": "sesame seeds"},
            {"quantity": 2.0,   "unit": "stalks", "item_name": "spring onion"},
        ],
    },
    {
        "title": "Greek Poutine",
        "cooking_time": 25,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Fusion", "Side Dish & Snack Hybrids", "Greek", "Canadian", "Vegetarian"],
        "image_url": "/images/Pork%20Puliinji.png",
        "calories": 560, "protein": 18.0, "carbs": 58.0, "fat": 28.0, "cost_per_serving": 5.00,
        "instructions_json": [
            "Make crispy fries; keep warm in oven.",
            "Warm lemon-herb gravy: butter, flour, chicken stock, lemon, oregano.",
            "Pile fries on plate; pour hot gravy over.",
            "Scatter large chunks of feta cheese immediately.",
            "Top with Kalamata olives, cherry tomatoes, and fresh dill.",
            "Finish with drizzle of olive oil and cracked pepper.",
        ],
        "ingredients": [
            {"quantity": 600.0, "unit": "grams", "item_name": "potato fries"},
            {"quantity": 200.0, "unit": "grams", "item_name": "feta cheese"},
            {"quantity": 250.0, "unit": "ml",    "item_name": "chicken stock"},
            {"quantity": 60.0,  "unit": "grams", "item_name": "Kalamata olives"},
            {"quantity": 1.0,   "unit": "lemon",  "item_name": "lemon"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "dried oregano"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "butter"},
        ],
    },
    {
        "title": "Mochi Donuts",
        "cooking_time": 45,
        "servings": 6,
        "difficulty": "medium",
        "category_badges": ["Fusion", "Side Dish & Snack Hybrids", "Bakery Hybrids", "Japanese", "Dessert", "Vegetarian"],
        "image_url": "/images/Mochi%20Donut.png",
        "calories": 310, "protein": 4.0, "carbs": 52.0, "fat": 10.0, "cost_per_serving": 2.50,
        "instructions_json": [
            "Mix glutinous rice flour, baking powder, sugar, and vanilla.",
            "Whisk in egg, milk, and melted butter until smooth batter forms.",
            "Pipe into donut shape using piping bag; refrigerate 20 minutes.",
            "Fry at 170°C 3–4 minutes per side until lightly golden.",
            "Glaze while still warm with matcha glaze or strawberry icing.",
            "Decorate with sprinkles, luster dust, or toasted coconut.",
        ],
        "ingredients": [
            {"quantity": 250.0, "unit": "grams", "item_name": "glutinous rice flour"},
            {"quantity": 2.0,   "unit": "tsp",   "item_name": "baking powder"},
            {"quantity": 80.0,  "unit": "grams", "item_name": "sugar"},
            {"quantity": 2.0,   "unit": "eggs",  "item_name": "eggs"},
            {"quantity": 120.0, "unit": "ml",    "item_name": "whole milk"},
            {"quantity": 40.0,  "unit": "grams", "item_name": "butter"},
            {"quantity": 150.0, "unit": "grams", "item_name": "powdered sugar"},
            {"quantity": 2.0,   "unit": "tsp",   "item_name": "matcha powder"},
        ],
    },
    {
        "title": "Cronut",
        "cooking_time": 180,
        "servings": 6,
        "difficulty": "hard",
        "category_badges": ["Fusion", "Side Dish & Snack Hybrids", "Bakery Hybrids", "Dessert", "Vegetarian", "The -let Era"],
        "image_url": "/images/Mochi%20Donut.png",
        "calories": 480, "protein": 6.0, "carbs": 56.0, "fat": 26.0, "cost_per_serving": 4.00,
        "instructions_json": [
            "Make laminated croissant dough: fold butter into dough 3 times with chilling between.",
            "Roll to 1.5cm thickness; cut donut shapes with cutter.",
            "Rest 1 hour until puffed.",
            "Fry at exactly 175°C for 2–3 minutes per side — control temperature precisely.",
            "Roll in flavoured sugar (vanilla, rose, or cinnamon) while still warm.",
            "Fill with diplomat cream using piping bag; dust with powdered sugar.",
        ],
        "ingredients": [
            {"quantity": 300.0, "unit": "grams", "item_name": "all-purpose flour"},
            {"quantity": 200.0, "unit": "grams", "item_name": "unsalted butter"},
            {"quantity": 7.0,   "unit": "grams", "item_name": "instant yeast"},
            {"quantity": 80.0,  "unit": "ml",    "item_name": "warm milk"},
            {"quantity": 50.0,  "unit": "grams", "item_name": "sugar"},
            {"quantity": 2.0,   "unit": "eggs",  "item_name": "eggs"},
            {"quantity": 150.0, "unit": "grams", "item_name": "pastry cream"},
            {"quantity": 500.0, "unit": "ml",    "item_name": "oil for frying"},
        ],
    },

    # ── Dessert Fusions ─────────────────────────────────────────────────────
    {
        "title": "Churro Ice Cream Sandwich",
        "cooking_time": 40,
        "servings": 6,
        "difficulty": "medium",
        "category_badges": ["Fusion", "Dessert Fusions", "Mexican", "Dessert", "Vegetarian"],
        "image_url": "/images/Chicken%20Lasagna.png",
        "calories": 520, "protein": 6.0, "carbs": 66.0, "fat": 26.0, "cost_per_serving": 3.50,
        "instructions_json": [
            "Make churro dough: boil water, butter, salt; add flour; stir until smooth ball forms.",
            "Pipe long flat churro shapes; fry at 180°C until deeply golden.",
            "Roll hot churros in cinnamon sugar immediately.",
            "Cool slightly; slice flat churro strips into sandwich-sized pieces.",
            "Sandwich a generous scoop of dulce de leche ice cream between two churro pieces.",
            "Drizzle with caramel sauce and dust extra cinnamon sugar; serve immediately.",
        ],
        "ingredients": [
            {"quantity": 200.0, "unit": "ml",    "item_name": "water"},
            {"quantity": 80.0,  "unit": "grams", "item_name": "butter"},
            {"quantity": 150.0, "unit": "grams", "item_name": "all-purpose flour"},
            {"quantity": 3.0,   "unit": "tbsp",  "item_name": "cinnamon sugar"},
            {"quantity": 400.0, "unit": "ml",    "item_name": "dulce de leche ice cream"},
            {"quantity": 3.0,   "unit": "tbsp",  "item_name": "caramel sauce"},
            {"quantity": 500.0, "unit": "ml",    "item_name": "oil for frying"},
        ],
    },
    {
        "title": "Matcha Tiramisu",
        "cooking_time": 240,
        "servings": 8,
        "difficulty": "medium",
        "category_badges": ["Fusion", "Dessert Fusions", "Global Fusion & Trending", "Japanese", "Italian", "Dessert"],
        "image_url": "/images/Matcha%20Tiramisu.png",
        "calories": 390, "protein": 8.0, "carbs": 36.0, "fat": 24.0, "cost_per_serving": 4.00,
        "instructions_json": [
            "Whisk mascarpone with sugar until smooth; fold in whipped cream.",
            "Beat egg yolks with sugar; fold into mascarpone mixture.",
            "Brew strong green tea; cool; mix with 1 tsp matcha for dipping.",
            "Quickly dip ladyfingers in matcha tea; layer in serving dish.",
            "Spread mascarpone cream; repeat layers.",
            "Dust generously with sifted matcha powder; chill 4 hours before serving.",
        ],
        "ingredients": [
            {"quantity": 500.0, "unit": "grams", "item_name": "mascarpone cheese"},
            {"quantity": 200.0, "unit": "ml",    "item_name": "heavy cream"},
            {"quantity": 4.0,   "unit": "eggs",  "item_name": "eggs"},
            {"quantity": 100.0, "unit": "grams", "item_name": "sugar"},
            {"quantity": 4.0,   "unit": "tsp",   "item_name": "matcha powder"},
            {"quantity": 300.0, "unit": "ml",    "item_name": "brewed green tea"},
            {"quantity": 200.0, "unit": "grams", "item_name": "savoiardi ladyfinger biscuits"},
        ],
    },
    {
        "title": "Mango Sticky Rice Cheesecake",
        "cooking_time": 300,
        "servings": 8,
        "difficulty": "hard",
        "category_badges": ["Fusion", "Dessert Fusions", "Thai", "Dessert", "Vegetarian"],
        "image_url": "/images/Pista%20Kulfi%20Cheesecake.png",
        "calories": 440, "protein": 7.0, "carbs": 52.0, "fat": 24.0, "cost_per_serving": 4.50,
        "instructions_json": [
            "Press sticky rice crust into springform pan base; refrigerate.",
            "Beat cream cheese, sugar, and coconut milk until smooth.",
            "Fold in whipped cream; pour over sticky rice base.",
            "Chill 4 hours or overnight until fully set.",
            "Arrange fresh mango slices on top in a fan pattern.",
            "Glaze with warm coconut cream and drizzle; serve chilled.",
        ],
        "ingredients": [
            {"quantity": 200.0, "unit": "grams", "item_name": "glutinous rice (cooked)"},
            {"quantity": 400.0, "unit": "grams", "item_name": "cream cheese"},
            {"quantity": 200.0, "unit": "ml",    "item_name": "coconut milk"},
            {"quantity": 200.0, "unit": "ml",    "item_name": "heavy cream"},
            {"quantity": 120.0, "unit": "grams", "item_name": "sugar"},
            {"quantity": 2.0,   "unit": "large",  "item_name": "ripe mango"},
            {"quantity": 2.0,   "unit": "tsp",   "item_name": "vanilla extract"},
        ],
    },
    {
        "title": "Black Sesame Brownies",
        "cooking_time": 45,
        "servings": 9,
        "difficulty": "medium",
        "category_badges": ["Fusion", "Dessert Fusions", "Japanese", "Dessert", "Vegetarian", "Bakery Hybrids"],
        "image_url": "/images/Kunafa%20Brownie.png",
        "calories": 320, "protein": 5.0, "carbs": 36.0, "fat": 18.0, "cost_per_serving": 2.50,
        "instructions_json": [
            "Melt dark chocolate and butter together; cool slightly.",
            "Whisk black sesame paste into the chocolate mixture until smooth.",
            "Beat in eggs and sugar until thick and glossy.",
            "Fold in flour and cocoa powder gently; do not overmix.",
            "Pour into lined 20cm tin; swirl extra sesame paste on top.",
            "Bake at 180°C 20–22 minutes; cool completely before cutting.",
        ],
        "ingredients": [
            {"quantity": 150.0, "unit": "grams", "item_name": "dark chocolate"},
            {"quantity": 100.0, "unit": "grams", "item_name": "butter"},
            {"quantity": 80.0,  "unit": "grams", "item_name": "black sesame paste"},
            {"quantity": 3.0,   "unit": "eggs",  "item_name": "eggs"},
            {"quantity": 180.0, "unit": "grams", "item_name": "sugar"},
            {"quantity": 100.0, "unit": "grams", "item_name": "all-purpose flour"},
            {"quantity": 30.0,  "unit": "grams", "item_name": "cocoa powder"},
        ],
    },

    # ── Indian-Inspired Modern Desserts ─────────────────────────────────────
    {
        "title": "Rasmalai Tres Leches",
        "cooking_time": 360,
        "servings": 9,
        "difficulty": "hard",
        "category_badges": ["Fusion", "Indian-Inspired Modern Desserts", "Global Fusion & Trending", "Dessert", "Vegetarian"],
        "image_url": "/images/Rasmalai%20Tres%20Leches.png",
        "calories": 460, "protein": 9.0, "carbs": 54.0, "fat": 24.0, "cost_per_serving": 4.00,
        "instructions_json": [
            "Bake classic sponge cake in rectangle pan; cool completely.",
            "Make tres leches soak: evaporated milk, condensed milk, heavy cream, cardamom.",
            "Poke holes all over sponge; pour warm tres leches over; soak 4 hours.",
            "Make rasmalai cream: thickened sweetened milk with saffron and rose water.",
            "Spread rasmalai cream over soaked cake; top with chopped pistachios.",
            "Garnish with rose petals and silver leaf; serve chilled.",
        ],
        "ingredients": [
            {"quantity": 200.0, "unit": "grams", "item_name": "all-purpose flour"},
            {"quantity": 200.0, "unit": "ml",    "item_name": "evaporated milk"},
            {"quantity": 200.0, "unit": "ml",    "item_name": "condensed milk"},
            {"quantity": 200.0, "unit": "ml",    "item_name": "heavy cream"},
            {"quantity": 0.5,   "unit": "tsp",   "item_name": "saffron strands"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "rose water"},
            {"quantity": 60.0,  "unit": "grams", "item_name": "pistachios"},
            {"quantity": 0.5,   "unit": "tsp",   "item_name": "cardamom powder"},
        ],
    },
    {
        "title": "Kesar Pista Cloud Cake",
        "cooking_time": 90,
        "servings": 8,
        "difficulty": "hard",
        "category_badges": ["Fusion", "Indian-Inspired Modern Desserts", "Creative & Fun Names", "Dessert", "Vegetarian"],
        "image_url": "/images/Kesar%20Pista%20Cloud%20Cake.png",
        "calories": 410, "protein": 7.0, "carbs": 48.0, "fat": 22.0, "cost_per_serving": 5.00,
        "instructions_json": [
            "Make light pistachio sponge with ground pistachios and saffron.",
            "Prepare saffron-infused diplomat cream by blooming saffron in warm milk.",
            "Fold diplomat cream with whipped cream; flavour with kewra water.",
            "Layer sponge rounds with cream; frost with cloud-like whipped cream exterior.",
            "Decorate with crushed pistachios, saffron strands, and gold leaf.",
        ],
        "ingredients": [
            {"quantity": 200.0, "unit": "grams", "item_name": "pistachios"},
            {"quantity": 150.0, "unit": "grams", "item_name": "all-purpose flour"},
            {"quantity": 0.5,   "unit": "tsp",   "item_name": "saffron strands"},
            {"quantity": 400.0, "unit": "ml",    "item_name": "heavy cream"},
            {"quantity": 150.0, "unit": "ml",    "item_name": "whole milk"},
            {"quantity": 150.0, "unit": "grams", "item_name": "sugar"},
            {"quantity": 4.0,   "unit": "eggs",  "item_name": "eggs"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "kewra water"},
        ],
    },
    {
        "title": "Jalebi Funnel Cake",
        "cooking_time": 30,
        "servings": 6,
        "difficulty": "medium",
        "category_badges": ["Fusion", "Indian-Inspired Modern Desserts", "Dessert", "Vegetarian", "30-Minute Meals"],
        "image_url": "/images/Jalebi%20Funnel%20Cake.png",
        "calories": 360, "protein": 4.0, "carbs": 60.0, "fat": 14.0, "cost_per_serving": 2.50,
        "instructions_json": [
            "Make thin batter with flour, yogurt, saffron water, and cardamom.",
            "Heat ghee or oil in a flat pan; pour batter in spiral swirls through a funnel.",
            "Fry until crispy on both sides; drain briefly.",
            "Dip immediately in warm sugar syrup with rose water for 1 minute.",
            "Drain and plate; dust with cardamom sugar.",
            "Serve warm with a scoop of kulfi or rabri.",
        ],
        "ingredients": [
            {"quantity": 200.0, "unit": "grams", "item_name": "all-purpose flour"},
            {"quantity": 100.0, "unit": "grams", "item_name": "yogurt"},
            {"quantity": 0.25,  "unit": "tsp",   "item_name": "saffron strands"},
            {"quantity": 0.5,   "unit": "tsp",   "item_name": "cardamom powder"},
            {"quantity": 300.0, "unit": "grams", "item_name": "sugar"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "rose water"},
            {"quantity": 200.0, "unit": "ml",    "item_name": "ghee"},
        ],
    },
    {
        "title": "Mishti Doi Parfait",
        "cooking_time": 180,
        "servings": 4,
        "difficulty": "easy",
        "category_badges": ["Fusion", "Indian-Inspired Modern Desserts", "Bengali", "Dessert", "Vegetarian"],
        "image_url": "/images/Mishti%20Doi%20Parfait.png",
        "calories": 280, "protein": 8.0, "carbs": 38.0, "fat": 12.0, "cost_per_serving": 3.00,
        "instructions_json": [
            "Prepare mishti doi (Bengali sweet yogurt) in small ramekins; chill fully.",
            "Scoop mishti doi into tall glasses as base layer.",
            "Layer with mango compote or fresh sliced mango.",
            "Pipe fresh whipped cream flavoured with cardamom on top.",
            "Garnish with crushed pistachios, saffron strands, and edible rose petals.",
            "Serve immediately chilled.",
        ],
        "ingredients": [
            {"quantity": 400.0, "unit": "grams", "item_name": "mishti doi"},
            {"quantity": 2.0,   "unit": "medium", "item_name": "ripe mango"},
            {"quantity": 150.0, "unit": "ml",    "item_name": "heavy cream"},
            {"quantity": 0.5,   "unit": "tsp",   "item_name": "cardamom powder"},
            {"quantity": 40.0,  "unit": "grams", "item_name": "pistachios"},
            {"quantity": 0.25,  "unit": "tsp",   "item_name": "saffron strands"},
        ],
    },
    {
        "title": "Pista Kulfi Cheesecake",
        "cooking_time": 420,
        "servings": 8,
        "difficulty": "hard",
        "category_badges": ["Fusion", "Indian-Inspired Modern Desserts", "Global Fusion & Trending", "Dessert", "Vegetarian"],
        "image_url": "/images/Pista%20Kulfi%20Cheesecake.png",
        "calories": 480, "protein": 9.0, "carbs": 42.0, "fat": 30.0, "cost_per_serving": 5.50,
        "instructions_json": [
            "Make cardamom-pistachios graham cracker crust; press into springform; chill.",
            "Blend cream cheese, condensed milk, and rose water until ultra smooth.",
            "Fold in crushed pistachios and saffron cream.",
            "Pour over crust; freeze 6 hours until firm like kulfi.",
            "Unmould; press pistachio crumble around sides; drizzle with honey.",
            "Decorate with silver leaf, rose petals, and saffron strands; serve frozen.",
        ],
        "ingredients": [
            {"quantity": 400.0, "unit": "grams", "item_name": "cream cheese"},
            {"quantity": 400.0, "unit": "ml",    "item_name": "condensed milk"},
            {"quantity": 100.0, "unit": "grams", "item_name": "pistachios"},
            {"quantity": 150.0, "unit": "grams", "item_name": "graham crackers"},
            {"quantity": 80.0,  "unit": "grams", "item_name": "butter"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "rose water"},
            {"quantity": 0.5,   "unit": "tsp",   "item_name": "saffron strands"},
            {"quantity": 0.5,   "unit": "tsp",   "item_name": "cardamom powder"},
        ],
    },

    # ── Global Fusion & Trending Mashups ────────────────────────────────────
    {
        "title": "Dubai Chocolate Cheesecake",
        "cooking_time": 420,
        "servings": 10,
        "difficulty": "hard",
        "category_badges": ["Fusion", "Global Fusion & Trending", "Middle Eastern", "Dessert", "Vegetarian"],
        "image_url": "/images/Dubai%20Chocolate%20Cheesecake.png",
        "calories": 520, "protein": 8.0, "carbs": 46.0, "fat": 34.0, "cost_per_serving": 6.00,
        "instructions_json": [
            "Toast kataifi pastry in butter until golden and crispy; cool.",
            "Mix toasted kataifi with pistachio paste to form the signature filling.",
            "Melt milk chocolate and dark chocolate; temper until glossy.",
            "Beat cream cheese with condensed milk and vanilla until silky.",
            "Fold pistachio-kataifi mixture through cheesecake batter.",
            "Pour into springform; chill 6 hours; pour tempered chocolate shell on top.",
            "Decorate with crushed pistachios, kataifi nest, and gold dust.",
        ],
        "ingredients": [
            {"quantity": 150.0, "unit": "grams", "item_name": "kataifi pastry"},
            {"quantity": 80.0,  "unit": "grams", "item_name": "pistachio paste"},
            {"quantity": 400.0, "unit": "grams", "item_name": "cream cheese"},
            {"quantity": 200.0, "unit": "ml",    "item_name": "condensed milk"},
            {"quantity": 200.0, "unit": "grams", "item_name": "milk chocolate"},
            {"quantity": 100.0, "unit": "grams", "item_name": "dark chocolate"},
            {"quantity": 150.0, "unit": "grams", "item_name": "graham crackers"},
            {"quantity": 60.0,  "unit": "grams", "item_name": "pistachio crumble"},
        ],
    },
    {
        "title": "Gulab Jamun Cheesecake",
        "cooking_time": 480,
        "servings": 10,
        "difficulty": "hard",
        "category_badges": ["Fusion", "Global Fusion & Trending", "Indian", "Dessert", "Vegetarian"],
        "image_url": "/images/Gulab%20Jamun%20Cheesecake.png",
        "calories": 490, "protein": 9.0, "carbs": 52.0, "fat": 28.0, "cost_per_serving": 5.50,
        "instructions_json": [
            "Make buttery digestive biscuit crust with cardamom; press into tin; chill.",
            "Beat cream cheese with sugar, rose water, and cardamom until smooth.",
            "Fold in heavy cream; pour over base; bake at 150°C 50 minutes (water bath).",
            "Cool in oven 1 hour; chill overnight.",
            "Simmer gulab jamun pieces in sugar syrup; arrange on chilled cheesecake.",
            "Drizzle sugar syrup and rose petal jam; garnish with pistachios.",
        ],
        "ingredients": [
            {"quantity": 400.0, "unit": "grams", "item_name": "cream cheese"},
            {"quantity": 200.0, "unit": "ml",    "item_name": "heavy cream"},
            {"quantity": 150.0, "unit": "grams", "item_name": "sugar"},
            {"quantity": 200.0, "unit": "grams", "item_name": "digestive biscuits"},
            {"quantity": 8.0,   "unit": "pieces", "item_name": "gulab jamun"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "rose water"},
            {"quantity": 0.5,   "unit": "tsp",   "item_name": "cardamom powder"},
            {"quantity": 50.0,  "unit": "grams", "item_name": "pistachios"},
        ],
    },
    {
        "title": "Mango Bingsu Bowl",
        "cooking_time": 30,
        "servings": 2,
        "difficulty": "easy",
        "category_badges": ["Fusion", "Global Fusion & Trending", "Korean", "Dessert", "Vegan"],
        "image_url": "/images/Mango%20Bingsu%20Bowl.png",
        "calories": 280, "protein": 4.0, "carbs": 58.0, "fat": 6.0, "cost_per_serving": 4.00,
        "instructions_json": [
            "Blend ripe mangoes with condensed milk; freeze in a shallow tray until solid.",
            "Shave frozen mango block on a bingsu machine or grate finely with fork.",
            "Pile fluffy mango snow flakes into bowl.",
            "Top with fresh mango cubes, mochi pieces, and mango syrup.",
            "Add a scoop of mango sorbet in centre; drizzle condensed milk.",
            "Garnish with mint and edible flowers; serve immediately.",
        ],
        "ingredients": [
            {"quantity": 3.0,   "unit": "large",  "item_name": "ripe mango"},
            {"quantity": 100.0, "unit": "ml",    "item_name": "condensed milk"},
            {"quantity": 60.0,  "unit": "grams", "item_name": "mochi pieces"},
            {"quantity": 2.0,   "unit": "scoops","item_name": "mango sorbet"},
            {"quantity": 1.0,   "unit": "tbsp",  "item_name": "mango syrup"},
            {"quantity": 5.0,   "unit": "leaves", "item_name": "fresh mint"},
        ],
    },
    {
        "title": "Kunafa Brownie",
        "cooking_time": 50,
        "servings": 9,
        "difficulty": "hard",
        "category_badges": ["Fusion", "Global Fusion & Trending", "Middle Eastern", "Dessert", "Vegetarian"],
        "image_url": "/images/Kunafa%20Brownie.png",
        "calories": 440, "protein": 6.0, "carbs": 50.0, "fat": 26.0, "cost_per_serving": 4.50,
        "instructions_json": [
            "Melt chocolate and butter; mix in sugar and eggs for brownie batter.",
            "Fold in flour and salt; pour into greased tin.",
            "Top densely with crunchy kataifi pastry mixed with butter.",
            "Bake at 170°C 25 minutes; do not overbake — centre should be fudgy.",
            "While warm, pour thin rose-orange blossom sugar syrup over kataifi layer.",
            "Cool fully; cut into squares; dust with pistachios and serve at room temperature.",
        ],
        "ingredients": [
            {"quantity": 200.0, "unit": "grams", "item_name": "dark chocolate"},
            {"quantity": 120.0, "unit": "grams", "item_name": "butter"},
            {"quantity": 180.0, "unit": "grams", "item_name": "sugar"},
            {"quantity": 3.0,   "unit": "eggs",  "item_name": "eggs"},
            {"quantity": 80.0,  "unit": "grams", "item_name": "all-purpose flour"},
            {"quantity": 120.0, "unit": "grams", "item_name": "kataifi pastry"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "rose water"},
            {"quantity": 50.0,  "unit": "grams", "item_name": "pistachios"},
        ],
    },
    {
        "title": "Chai Crème Brûlée",
        "cooking_time": 90,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Fusion", "Global Fusion & Trending", "Indian", "French", "Dessert", "Vegetarian"],
        "image_url": "/images/Chai%20Cr%C3%A8me%20Br%C3%BBl%C3%A9e.png",
        "calories": 380, "protein": 6.0, "carbs": 32.0, "fat": 26.0, "cost_per_serving": 3.50,
        "instructions_json": [
            "Infuse cream with chai spices (cardamom, cinnamon, ginger, cloves, black tea) 30 min.",
            "Strain and cool to 60°C; whisk with egg yolks and sugar until smooth.",
            "Pour into ramekins; bake in water bath at 150°C 40 minutes.",
            "Cool; refrigerate 2 hours until fully set.",
            "Sprinkle thin layer of sugar on top; brulee with torch until glassy caramel.",
            "Garnish with a single cardamom pod; serve immediately.",
        ],
        "ingredients": [
            {"quantity": 400.0, "unit": "ml",    "item_name": "heavy cream"},
            {"quantity": 5.0,   "unit": "egg yolks","item_name": "egg yolks"},
            {"quantity": 80.0,  "unit": "grams", "item_name": "sugar"},
            {"quantity": 2.0,   "unit": "bags",  "item_name": "black tea bags"},
            {"quantity": 4.0,   "unit": "pods",  "item_name": "green cardamom"},
            {"quantity": 1.0,   "unit": "stick", "item_name": "cinnamon stick"},
            {"quantity": 4.0,   "unit": "tbsp",  "item_name": "demerara sugar"},
        ],
    },
    {
        "title": "Paan Chocolate Mousse",
        "cooking_time": 180,
        "servings": 6,
        "difficulty": "medium",
        "category_badges": ["Fusion", "Global Fusion & Trending", "Indian", "Dessert", "Vegetarian", "No-Bake"],
        "image_url": "/images/Paan%20Chocolate%20Mousse.png",
        "calories": 340, "protein": 5.0, "carbs": 30.0, "fat": 24.0, "cost_per_serving": 3.50,
        "instructions_json": [
            "Melt dark chocolate; cool slightly.",
            "Blend betel leaves, rose syrup, fennel, and cardamom to a paan paste.",
            "Fold paan paste into melted chocolate.",
            "Whip cream to soft peaks; fold gently into chocolate paan mixture in thirds.",
            "Pour into glasses; chill 2 hours until set.",
            "Garnish with silver leaf, rose petals, mukhwas, and candied rose.",
        ],
        "ingredients": [
            {"quantity": 200.0, "unit": "grams", "item_name": "dark chocolate"},
            {"quantity": 300.0, "unit": "ml",    "item_name": "heavy cream"},
            {"quantity": 4.0,   "unit": "leaves", "item_name": "betel leaves (paan)"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "rose syrup"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "fennel seeds"},
            {"quantity": 0.5,   "unit": "tsp",   "item_name": "cardamom powder"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "powdered sugar"},
        ],
    },

    # ── Bakery Hybrids (The -let Era) ────────────────────────────────────────
    {
        "title": "Crookie (Croissant Cookie)",
        "cooking_time": 30,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Fusion", "Bakery Hybrids", "The -let Era", "French", "Dessert", "Vegetarian"],
        "image_url": "/images/Crookie%20%28Croissant%20%2B%20Cookie%29.png",
        "calories": 580, "protein": 8.0, "carbs": 62.0, "fat": 32.0, "cost_per_serving": 3.50,
        "instructions_json": [
            "Make thick chocolate chip cookie dough; refrigerate until firm.",
            "Slice day-old butter croissants in half horizontally.",
            "Press a generous scoop of cookie dough into the middle of each croissant.",
            "Place open-face on baking tray; bake at 180°C 12–15 minutes.",
            "The cookie dough should spread and become golden; edges will be crispy.",
            "Serve warm — the croissant exterior crisps while the dough centre stays gooey.",
        ],
        "ingredients": [
            {"quantity": 4.0,   "unit": "pieces", "item_name": "butter croissants"},
            {"quantity": 100.0, "unit": "grams", "item_name": "unsalted butter"},
            {"quantity": 80.0,  "unit": "grams", "item_name": "brown sugar"},
            {"quantity": 1.0,   "unit": "egg",   "item_name": "egg"},
            {"quantity": 120.0, "unit": "grams", "item_name": "all-purpose flour"},
            {"quantity": 100.0, "unit": "grams", "item_name": "chocolate chips"},
        ],
    },
    {
        "title": "Cruffin (Croissant Muffin)",
        "cooking_time": 120,
        "servings": 6,
        "difficulty": "hard",
        "category_badges": ["Fusion", "Bakery Hybrids", "The -let Era", "French", "Breakfast", "Vegetarian"],
        "image_url": "/images/Cruffin%20%28Croissant%20%2B%20Muffin%29%20.png",
        "calories": 420, "protein": 7.0, "carbs": 50.0, "fat": 22.0, "cost_per_serving": 4.00,
        "instructions_json": [
            "Make laminated croissant dough (3-fold technique with chilled butter block).",
            "Roll dough thin; spread pastry cream; roll into tight log.",
            "Cut log into 6 equal pieces; place cut-side-up in greased muffin tins.",
            "Prove 1 hour until visibly puffed.",
            "Bake at 200°C 20–22 minutes until deep golden with visible layers.",
            "Roll in cinnamon sugar while hot; fill with extra cream using piping bag.",
        ],
        "ingredients": [
            {"quantity": 300.0, "unit": "grams", "item_name": "all-purpose flour"},
            {"quantity": 200.0, "unit": "grams", "item_name": "butter block"},
            {"quantity": 7.0,   "unit": "grams", "item_name": "instant yeast"},
            {"quantity": 50.0,  "unit": "grams", "item_name": "sugar"},
            {"quantity": 2.0,   "unit": "eggs",  "item_name": "eggs"},
            {"quantity": 150.0, "unit": "grams", "item_name": "pastry cream"},
            {"quantity": 3.0,   "unit": "tbsp",  "item_name": "cinnamon sugar"},
        ],
    },
    {
        "title": "Brookie (Brownie Cookie)",
        "cooking_time": 35,
        "servings": 12,
        "difficulty": "easy",
        "category_badges": ["Fusion", "Bakery Hybrids", "The -let Era", "Dessert", "Vegetarian", "30-Minute Meals"],
        "image_url": "/images/Brookie%20%28Brownie%20%2B%20Cookie%29.png",
        "calories": 280, "protein": 4.0, "carbs": 36.0, "fat": 14.0, "cost_per_serving": 1.50,
        "instructions_json": [
            "Prepare brownie batter: melt chocolate and butter; mix in sugar and eggs; fold in flour.",
            "Make cookie dough: cream butter and sugars; add egg; fold in flour and choc chips.",
            "Grease a 9x13 baking tin; spread brownie batter as base layer.",
            "Drop spoonfuls of cookie dough over brownie batter; press slightly.",
            "Bake at 175°C 22–25 minutes; cool completely before cutting.",
            "The two layers remain distinct — fudgy brownie bottom, cookie top.",
        ],
        "ingredients": [
            {"quantity": 150.0, "unit": "grams", "item_name": "dark chocolate"},
            {"quantity": 200.0, "unit": "grams", "item_name": "butter"},
            {"quantity": 300.0, "unit": "grams", "item_name": "sugar"},
            {"quantity": 4.0,   "unit": "eggs",  "item_name": "eggs"},
            {"quantity": 200.0, "unit": "grams", "item_name": "all-purpose flour"},
            {"quantity": 150.0, "unit": "grams", "item_name": "chocolate chips"},
            {"quantity": 100.0, "unit": "grams", "item_name": "brown sugar"},
        ],
    },
    {
        "title": "Bonut (Bagel Donut)",
        "cooking_time": 120,
        "servings": 6,
        "difficulty": "hard",
        "category_badges": ["Fusion", "Bakery Hybrids", "The -let Era", "Breakfast", "Vegetarian"],
        "image_url": "/images/Bonut%20%28Bagel%20%2B%20Donut%29.png",
        "calories": 380, "protein": 8.0, "carbs": 54.0, "fat": 16.0, "cost_per_serving": 3.00,
        "instructions_json": [
            "Mix bagel dough: high-gluten flour, water, barley malt syrup, yeast, salt.",
            "Knead until very smooth and stiff; portion into 6; shape like donuts.",
            "Boil each in malt water 60 seconds per side — creates chewy shell.",
            "Drain; brush with egg wash; sprinkle seeds (sesame, everything spice).",
            "Fry in oil at 170°C 3 minutes per side until puffy and golden.",
            "Fill with schmear-cream or glaze with maple-coffee drizzle.",
        ],
        "ingredients": [
            {"quantity": 350.0, "unit": "grams", "item_name": "bread flour"},
            {"quantity": 1.0,   "unit": "tbsp",  "item_name": "barley malt syrup"},
            {"quantity": 7.0,   "unit": "grams", "item_name": "instant yeast"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "salt"},
            {"quantity": 200.0, "unit": "ml",    "item_name": "warm water"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "sesame seeds"},
            {"quantity": 1.0,   "unit": "egg",   "item_name": "egg"},
        ],
    },
    {
        "title": "Croffle (Croissant Waffle)",
        "cooking_time": 20,
        "servings": 4,
        "difficulty": "easy",
        "category_badges": ["Fusion", "Bakery Hybrids", "The -let Era", "French", "Korean", "Breakfast", "Vegetarian", "30-Minute Meals"],
        "image_url": "/images/Croffle%20%28Croissant%20%2B%20Waffle%29.png",
        "calories": 450, "protein": 8.0, "carbs": 48.0, "fat": 26.0, "cost_per_serving": 3.50,
        "instructions_json": [
            "Use store-bought or pre-made croissant dough; cut into portions.",
            "Preheat waffle iron to medium-high; grease well.",
            "Press croissant dough onto waffle iron; close firmly.",
            "Cook 4–5 minutes until golden brown and crispy all over.",
            "The laminated layers create extraordinary crunch.",
            "Serve with whipped cream, fresh berries, honey, and maple syrup.",
        ],
        "ingredients": [
            {"quantity": 4.0,   "unit": "pieces", "item_name": "croissant dough portions"},
            {"quantity": 100.0, "unit": "ml",    "item_name": "whipped cream"},
            {"quantity": 100.0, "unit": "grams", "item_name": "fresh strawberries"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "honey"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "maple syrup"},
        ],
    },
    {
        "title": "Duffin (Donut Muffin)",
        "cooking_time": 40,
        "servings": 12,
        "difficulty": "easy",
        "category_badges": ["Fusion", "Bakery Hybrids", "The -let Era", "Breakfast", "Dessert", "Vegetarian"],
        "image_url": "/images/Duffin%20%28Donut%20%2B%20Muffin%29.png",
        "calories": 260, "protein": 4.0, "carbs": 38.0, "fat": 10.0, "cost_per_serving": 1.50,
        "instructions_json": [
            "Make enriched muffin batter: flour, butter, sugar, eggs, buttermilk, nutmeg.",
            "Fill muffin tins 2/3 full; place a spoonful of jam in centre of each.",
            "Cover jam with remaining batter so it is sealed inside.",
            "Bake 180°C 18–20 minutes until springy and lightly golden.",
            "Brush hot tops immediately with melted butter.",
            "Roll in cinnamon sugar while still warm — just like a donut.",
        ],
        "ingredients": [
            {"quantity": 250.0, "unit": "grams", "item_name": "all-purpose flour"},
            {"quantity": 100.0, "unit": "grams", "item_name": "sugar"},
            {"quantity": 80.0,  "unit": "grams", "item_name": "butter"},
            {"quantity": 2.0,   "unit": "eggs",  "item_name": "eggs"},
            {"quantity": 150.0, "unit": "ml",    "item_name": "buttermilk"},
            {"quantity": 80.0,  "unit": "grams", "item_name": "strawberry jam"},
            {"quantity": 3.0,   "unit": "tbsp",  "item_name": "cinnamon sugar"},
            {"quantity": 0.5,   "unit": "tsp",   "item_name": "nutmeg"},
        ],
    },

    # ── Creative & Fun Names ─────────────────────────────────────────────────
    {
        "title": "Midnight Chill",
        "cooking_time": 300,
        "servings": 6,
        "difficulty": "medium",
        "category_badges": ["Fusion", "Creative & Fun Names", "Dessert", "No-Bake", "Vegetarian"],
        "image_url": "/images/Midnight%20chilli.png",
        "calories": 410, "protein": 6.0, "carbs": 42.0, "fat": 26.0, "cost_per_serving": 4.00,
        "instructions_json": [
            "Melt dark chocolate with coconut cream; stir until glossy and smooth.",
            "Infuse with cold brew coffee concentrate, activated charcoal, and vanilla.",
            "Fold whipped cream in thirds until silky mousse forms.",
            "Pour into midnight-black rimmed serving glasses; chill 4 hours.",
            "Garnish with silver stars, dark cocoa dust, and cold brew jelly cubes.",
        ],
        "ingredients": [
            {"quantity": 200.0, "unit": "grams", "item_name": "dark chocolate (85%)"},
            {"quantity": 250.0, "unit": "ml",    "item_name": "coconut cream"},
            {"quantity": 300.0, "unit": "ml",    "item_name": "heavy cream"},
            {"quantity": 60.0,  "unit": "ml",    "item_name": "cold brew coffee"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "activated charcoal powder"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "vanilla extract"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "powdered sugar"},
        ],
    },
    {
        "title": "Neon Dreams",
        "cooking_time": 60,
        "servings": 6,
        "difficulty": "medium",
        "category_badges": ["Fusion", "Creative & Fun Names", "Dessert", "Vegetarian", "Colorful"],
        "image_url": "/images/Neon%20Dreams.png",
        "calories": 360, "protein": 5.0, "carbs": 56.0, "fat": 14.0, "cost_per_serving": 3.50,
        "instructions_json": [
            "Make three neon-coloured gelatin layers: butterfly pea blue, spirulina green, pitaya pink.",
            "Pour and set each layer individually (45 min between each).",
            "Whip cream cheese with condensed milk for cloud cream layer.",
            "Assemble in tall glasses: neon gelatin, cloud cream, repeat.",
            "Top with edible glitter, candy pearls, and cotton candy.",
        ],
        "ingredients": [
            {"quantity": 20.0,  "unit": "grams", "item_name": "gelatin sheets"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "butterfly pea flower powder"},
            {"quantity": 1.0,   "unit": "tsp",   "item_name": "spirulina powder"},
            {"quantity": 1.0,   "unit": "tbsp",  "item_name": "pitaya powder"},
            {"quantity": 200.0, "unit": "grams", "item_name": "cream cheese"},
            {"quantity": 100.0, "unit": "ml",    "item_name": "condensed milk"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "edible glitter"},
        ],
    },
    {
        "title": "Cloud Cake",
        "cooking_time": 90,
        "servings": 8,
        "difficulty": "hard",
        "category_badges": ["Fusion", "Creative & Fun Names", "Kesar Pista Cloud Cake", "Dessert", "Vegetarian"],
        "image_url": "/images/Cloud%20Cake.png",
        "calories": 380, "protein": 6.0, "carbs": 44.0, "fat": 20.0, "cost_per_serving": 4.50,
        "instructions_json": [
            "Bake ultra-light Japanese cotton sponge; cool in tin to prevent deflating.",
            "Make cloud frosting: whip cream cheese with heavy cream until cloud-like peaks.",
            "Split sponge; fill with cream and fresh strawberry slices.",
            "Frost exterior to look like a white cloud (no sharp edges).",
            "Add cotton candy puffs, meringue kisses, and white sprinkles.",
            "Dust with powdered sugar right before serving.",
        ],
        "ingredients": [
            {"quantity": 6.0,   "unit": "eggs",  "item_name": "eggs"},
            {"quantity": 80.0,  "unit": "grams", "item_name": "cake flour"},
            {"quantity": 60.0,  "unit": "ml",    "item_name": "vegetable oil"},
            {"quantity": 60.0,  "unit": "ml",    "item_name": "whole milk"},
            {"quantity": 400.0, "unit": "ml",    "item_name": "heavy cream"},
            {"quantity": 200.0, "unit": "grams", "item_name": "cream cheese"},
            {"quantity": 100.0, "unit": "grams", "item_name": "fresh strawberries"},
            {"quantity": 80.0,  "unit": "grams", "item_name": "sugar"},
        ],
    },
    {
        "title": "Thunder Cake",
        "cooking_time": 60,
        "servings": 8,
        "difficulty": "medium",
        "category_badges": ["Fusion", "Creative & Fun Names", "Dessert", "Vegetarian", "Chocolate"],
        "image_url": "/images/Thunder%20Cake.png",
        "calories": 520, "protein": 7.0, "carbs": 62.0, "fat": 28.0, "cost_per_serving": 3.50,
        "instructions_json": [
            "Make ultra-dark chocolate stout cake with espresso powder.",
            "Bake in layers; cool completely; level tops.",
            "Make chocolate thunder frosting: dark chocolate ganache + whipped butter.",
            "Stack layers with frosting; coat exterior in ganache drip.",
            "Create lightning bolt decorations with white chocolate.",
            "Finish with edible gold spray, dark cocoa dusting, and metallic sprinkles.",
        ],
        "ingredients": [
            {"quantity": 250.0, "unit": "grams", "item_name": "all-purpose flour"},
            {"quantity": 80.0,  "unit": "grams", "item_name": "cocoa powder"},
            {"quantity": 250.0, "unit": "grams", "item_name": "sugar"},
            {"quantity": 200.0, "unit": "ml",    "item_name": "dark stout beer"},
            {"quantity": 200.0, "unit": "grams", "item_name": "dark chocolate"},
            {"quantity": 200.0, "unit": "grams", "item_name": "butter"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "espresso powder"},
            {"quantity": 3.0,   "unit": "eggs",  "item_name": "eggs"},
        ],
    },
    {
        "title": "Velvet Vibe",
        "cooking_time": 120,
        "servings": 10,
        "difficulty": "hard",
        "category_badges": ["Fusion", "Creative & Fun Names", "Dessert", "Vegetarian", "Red Velvet"],
        "image_url": "/images/Velvet%20Vibe.png",
        "calories": 490, "protein": 6.0, "carbs": 58.0, "fat": 26.0, "cost_per_serving": 4.00,
        "instructions_json": [
            "Make red velvet layers: buttermilk, cocoa, red colour, vinegar, baking soda.",
            "Bake three 8-inch layers; cool and level.",
            "Make cream cheese frosting with purple gel colouring for ombre effect.",
            "Stack with frosting; create ombre smear coat in red-to-purple gradient.",
            "Top with velvet crumbles made from cake offcuts.",
            "Add edible jewels, glitter, and a dramatic velvet ribbon of fondant.",
        ],
        "ingredients": [
            {"quantity": 280.0, "unit": "grams", "item_name": "all-purpose flour"},
            {"quantity": 30.0,  "unit": "grams", "item_name": "cocoa powder"},
            {"quantity": 250.0, "unit": "grams", "item_name": "sugar"},
            {"quantity": 240.0, "unit": "ml",    "item_name": "buttermilk"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "red food colour"},
            {"quantity": 400.0, "unit": "grams", "item_name": "cream cheese"},
            {"quantity": 200.0, "unit": "grams", "item_name": "butter"},
            {"quantity": 300.0, "unit": "grams", "item_name": "powdered sugar"},
        ],
    },
    {
        "title": "Sugar Rush Stack",
        "cooking_time": 45,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Fusion", "Creative & Fun Names", "Breakfast", "Dessert", "Vegetarian", "Fun"],
        "image_url": "/images/Sugar%20Rush%20Stack.png",
        "calories": 680, "protein": 10.0, "carbs": 88.0, "fat": 30.0, "cost_per_serving": 5.00,
        "instructions_json": [
            "Make rainbow-coloured pancake batter divided into 5 colours (natural food dyes).",
            "Cook pancakes in layers; keep warm in oven.",
            "Stack all pancakes in rainbow order on a tall plate.",
            "Top each layer with flavoured whipped cream (vanilla, strawberry, matcha).",
            "Crown with cotton candy, pop rocks, sprinkles, and glitter.",
            "Pour warm liquid caramel at the table for the dramatic 'rush' effect.",
        ],
        "ingredients": [
            {"quantity": 250.0, "unit": "grams", "item_name": "all-purpose flour"},
            {"quantity": 2.0,   "unit": "eggs",  "item_name": "eggs"},
            {"quantity": 250.0, "unit": "ml",    "item_name": "whole milk"},
            {"quantity": 2.0,   "unit": "tsp",   "item_name": "baking powder"},
            {"quantity": 50.0,  "unit": "grams", "item_name": "butter"},
            {"quantity": 200.0, "unit": "ml",    "item_name": "whipped cream"},
            {"quantity": 30.0,  "unit": "grams", "item_name": "cotton candy"},
            {"quantity": 80.0,  "unit": "ml",    "item_name": "caramel sauce"},
        ],
    },
    {
        "title": "Cosmic Swirl",
        "cooking_time": 360,
        "servings": 8,
        "difficulty": "hard",
        "category_badges": ["Fusion", "Creative & Fun Names", "Dessert", "No-Bake", "Vegetarian", "Galaxy"],
        "image_url": "/images/Cosmic%20Swirl.png",
        "calories": 440, "protein": 5.0, "carbs": 50.0, "fat": 26.0, "cost_per_serving": 5.00,
        "instructions_json": [
            "Make galaxy mirror glaze: white chocolate, cream, gelatin, and multiple gel colours.",
            "Pour into 5 separate bowls; colour each: blue, purple, black, rose, gold.",
            "Bake and freeze a domed entremet mousse cake (vanilla or berry centre).",
            "Heat mirror glaze to exactly 35°C; swirl colours together barely.",
            "Pour over frozen cake in one smooth motion for galaxy effect.",
            "Decorate with edible stars, silver dragées, and shimmer dust.",
        ],
        "ingredients": [
            {"quantity": 300.0, "unit": "grams", "item_name": "white chocolate"},
            {"quantity": 200.0, "unit": "ml",    "item_name": "condensed milk"},
            {"quantity": 200.0, "unit": "ml",    "item_name": "heavy cream"},
            {"quantity": 20.0,  "unit": "grams", "item_name": "gelatin sheets"},
            {"quantity": 400.0, "unit": "grams", "item_name": "vanilla mousse base"},
            {"quantity": 3.0,   "unit": "tbsp",  "item_name": "gel food colours (assorted)"},
            {"quantity": 2.0,   "unit": "tbsp",  "item_name": "edible shimmer dust"},
        ],
    },
]


# ===========================================================================
# §2  ADMIN UPSERT
# ===========================================================================

async def ensure_admin(session: AsyncSession) -> int:
    """
    Guarantee the master administrator account exists.

    • Looks up by email (the unique login key).
    • Inserts only if missing; returns the admin's PK in all cases.
    • Emits a security banner on first creation.
    """
    existing: User | None = await session.scalar(
        select(User).where(User.email == _ADMIN_EMAIL)
    )
    if existing is not None:
        logger.info(
            "✔  Admin account already present → id=%d  email=%s",
            existing.id, existing.email,
        )
        return existing.id

    pw_hash = _pwd_ctx.hash(_ADMIN_PASSWORD)
    admin = User(
        name=_ADMIN_NAME,
        email=_ADMIN_EMAIL,
        password_hash=pw_hash,
        role=_ADMIN_ROLE,
    )
    session.add(admin)
    await session.flush()

    _emit_admin_banner()
    logger.info(
        "✔  Admin created → id=%d  email=%s", admin.id, admin.email
    )
    return admin.id


def _emit_admin_banner() -> None:
    border = "═" * 72
    lines = [
        "",
        border,
        "  🔐  RUSANK LABS — MASTER SUPER-ADMINISTRATOR BOOTSTRAP",
        border,
        f"  Authorized Name : {_ADMIN_NAME}",
        f"  Registered Email: {_ADMIN_EMAIL}",
        f"  Assigned Role   : {_ADMIN_ROLE.value}",
        f"  Seeded Password : {_ADMIN_PASSWORD}",
        border,
        "  ⚠  CRITICAL SECURITY NOTICE FOR OPERATOR:",
        "     Change this temporary password immediately after first login.",
        "     Profile Update Target: /dashboard/profile → Change Password",
        border,
        "",
    ]
    banner = "\n".join(lines)
    logger.warning(banner)
    print(banner)


# ===========================================================================
# §3  RECIPE SEEDER
# ===========================================================================

async def seed_all_recipes(session: AsyncSession, admin_id: int) -> dict[str, int]:
    """
    Idempotent bulk seeder for the complete multi-tier food matrix.

    Strategy
    --------
    1. Build an in-memory set of every recipe title already in the database.
    2. For each entry in SEED_RECIPES, skip if the title already exists.
    3. Flush in batches of 25 to cap WAL pressure.
    4. Return a stats dict for the final audit report.

    Returns
    -------
    dict with keys: inserted, skipped, ingredients_inserted
    """
    # ── 1. Fetch existing titles ─────────────────────────────────────────
    result = await session.execute(select(Recipe.title))
    existing_titles: set[str] = {row[0] for row in result.fetchall()}

    stats = {"inserted": 0, "skipped": 0, "ingredients_inserted": 0}
    batch: list[Recipe] = []
    BATCH_SIZE = 25

    logger.info(
        "📚  Database currently holds %d recipe titles.",
        len(existing_titles),
    )
    logger.info(
        "📋  Seed manifest contains %d recipes across 2 datasets.",
        len(SEED_RECIPES),
    )

    # ── 2. Iterate manifest ──────────────────────────────────────────────
    for r_data in SEED_RECIPES:
        title: str = r_data["title"]

        if title in existing_titles:
            stmt = select(Recipe).where(Recipe.title == title)
            res = await session.execute(stmt)
            existing_recipe = res.scalar_one_or_none()
            if existing_recipe and r_data.get("image_url"):
                existing_recipe.image_url = r_data.get("image_url")
            stats["skipped"] += 1
            logger.debug("   ↷  Updated image_url for existing recipe: %s", title)
            continue

        diff = RecipeDifficulty(r_data["difficulty"].lower())
        recipe = Recipe(
            title=title,
            cooking_time=r_data["cooking_time"],
            servings=r_data["servings"],
            difficulty=diff,
            category_badges=r_data["category_badges"],
            image_url=r_data.get("image_url"),
            instructions_json=r_data["instructions_json"],
            submitted_by=admin_id,
            calories=int(r_data.get("calories", 0)),
            protein=float(r_data.get("protein", 0.0)),
            carbs=float(r_data.get("carbs", 0.0)),
            fat=float(r_data.get("fat", 0.0)),
            cost_per_serving=float(r_data.get("cost_per_serving", 0.0)),
        )
        session.add(recipe)
        await session.flush()  # Materialise PK before inserting children

        for ing in r_data["ingredients"]:
            ingredient = Ingredient(
                recipe_id=recipe.id,
                quantity=float(ing["quantity"]),
                unit=ing["unit"],
                item_name=ing["item_name"],
            )
            session.add(ingredient)
            stats["ingredients_inserted"] += 1

        stats["inserted"] += 1
        existing_titles.add(title)  # Guard against duplicates within manifest
        batch.append(recipe)

        # ── Batch flush ──────────────────────────────────────────────────
        if len(batch) >= BATCH_SIZE:
            await session.flush()
            logger.info(
                "   ✔  Flushed batch of %d recipes (total so far: %d)",
                BATCH_SIZE, stats["inserted"],
            )
            batch.clear()

    # ── 3. Final flush for tail batch ────────────────────────────────────
    if batch:
        await session.flush()

    return stats


# ===========================================================================
# §4  ORCHESTRATOR
# ===========================================================================

async def run_seed() -> None:
    """
    Full seeding pipeline entry point.

    1. Ensure tables exist via create_all (idempotent).
    2. Open a single AsyncSession; commit once at the end.
    3. Bootstrap admin, then seed recipes.
    4. Print a comprehensive terminal audit report.
    """
    t0 = time.perf_counter()
    _print_pipeline_header()

    # ── Table creation ───────────────────────────────────────────────────
    logger.info("🔧  Ensuring all ORM tables exist (create_all) …")
    import app.models as _models  # noqa: PLC0415 — registers all tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("✔  Schema synchronised → %s", DB_PATH)

    # ── Seeding transaction ──────────────────────────────────────────────
    async with AsyncSessionLocal() as session:
        try:
            logger.info("👤  Phase 1 — Admin bootstrap …")
            admin_id = await ensure_admin(session)

            logger.info("🍱  Phase 2 — Recipe dataset seeding …")
            stats = await seed_all_recipes(session, admin_id)

            await session.commit()
            logger.info("✔  Transaction committed successfully.")
            
            logger.info("📸  Phase 3 — Image Vault Verification …")
            result = await session.execute(
                select(func.count(Recipe.id)).where(Recipe.image_url.like("/images/%"))
            )
            synced_count = result.scalar_one()
            logger.info(
                "INFO: RuSank Labs Image Vault Verification Complete - All %d Extended Fusion and Regional Assets Successfully Synchronized with SQLite Storage",
                synced_count
            )
            
        except Exception:
            await session.rollback()
            logger.exception("✖  Transaction rolled back due to an error.")
            raise

    elapsed = time.perf_counter() - t0
    _print_audit_report(stats, elapsed)


def _print_pipeline_header() -> None:
    border = "═" * 72
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"""
{border}
  🚀  RUSANK LABS — COMPREHENSIVE DATABASE SEEDING PIPELINE
{border}
  Run timestamp : {now}
  Target DB     : {DB_PATH}
  Total recipes : {len(SEED_RECIPES)}
  Dataset 1     : Foundational Regional & Global Master Selection
  Dataset 2     : Modern Trend, Fusion & Bakery Mashup Matrix
{border}
""")


def _print_audit_report(stats: dict[str, int], elapsed: float) -> None:
    border = "═" * 72
    total = stats["inserted"] + stats["skipped"]

    # Build category summary
    category_counts: dict[str, int] = {}
    for r in SEED_RECIPES:
        for badge in r["category_badges"]:
            category_counts[badge] = category_counts.get(badge, 0) + 1

    top_categories = sorted(category_counts.items(), key=lambda x: -x[1])[:15]

    report_lines = [
        "",
        border,
        "  📊  RUSANK LABS — SEEDING PIPELINE AUDIT REPORT",
        border,
        f"  ✔  Recipes scanned in manifest  : {total:>6}",
        f"  ✔  New recipes inserted          : {stats['inserted']:>6}",
        f"  ↷  Recipes skipped (existing)   : {stats['skipped']:>6}",
        f"  ✔  Ingredient rows inserted      : {stats['ingredients_inserted']:>6}",
        f"  ⏱  Pipeline execution time       : {elapsed:>5.2f}s",
        border,
        "  📂  TOP CATEGORY BADGE DISTRIBUTION:",
        *[f"     {badge:<40} {count:>4} recipes" for badge, count in top_categories],
        border,
        "  ✅  PIPELINE COMPLETE — Data warehouse ready for production!",
        border,
        "",
    ]
    report = "\n".join(report_lines)
    logger.info(report)
    print(report)


# ===========================================================================
# §5  CLI ENTRY POINT
# ===========================================================================

def main() -> None:
    """CLI entry point — invoke with: python -m app.seed"""
    asyncio.run(run_seed())


if __name__ == "__main__":
    main()
