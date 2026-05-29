# -*- coding: utf-8 -*-
"""
seed_data.py — RuSank Labs Seeding Matrix
=========================================
Contains 61 high-fidelity recipes distributing cleanly across global,
regional, and protein categories. All ingredients map relationally
to the pantry search engine with precise units and metrics.
"""

RECIPES_SEED_DATA = [
    # ─── 1. INDIAN REGIONAL: NORTH ──────────────────────────────────────────
    {
        "title": "Classic Butter Chicken (Murgh Makhani)",
        "cooking_time": 45,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Dinner", "Indian", "North", "Chicken", "Non-Vegetarian"],
        "image_url": "https://images.unsplash.com/photo-1603894584373-5ac82b2ae398?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Marinate the chicken in yogurt, lemon juice, ginger-garlic paste, garam masala, and kashmiri chili powder for 2 hours.",
            "Thread marinated chicken onto skewers and grill or bake in a hot oven until charred and cooked through.",
            "For the gravy, simmer tomatoes, cashews, ginger, garlic, and cardamom in water until soft, then blend into a smooth puree.",
            "Strain the tomato-cashew puree into a pan, bring to a simmer, and stir in butter, heavy cream, and toasted kasuri methi.",
            "Add the grilled chicken pieces to the rich gravy and simmer gently for 10 minutes before serving hot."
        ],
        "calories": 480,
        "protein": 34.5,
        "carbs": 12.0,
        "fat": 32.5,
        "cost_per_serving": 4.50,
        "ingredients": [
            {"item_name": "Chicken Thighs", "quantity": 800.0, "unit": "grams"},
            {"item_name": "Greek Yogurt", "quantity": 150.0, "unit": "grams"},
            {"item_name": "Ginger-Garlic Paste", "quantity": 30.0, "unit": "grams"},
            {"item_name": "Kashmiri Chili Powder", "quantity": 15.0, "unit": "grams"},
            {"item_name": "Roma Tomatoes", "quantity": 600.0, "unit": "grams"},
            {"item_name": "Cashews", "quantity": 50.0, "unit": "grams"},
            {"item_name": "Unsalted Butter", "quantity": 80.0, "unit": "grams"},
            {"item_name": "Heavy Cream", "quantity": 100.0, "unit": "ml"},
            {"item_name": "Kasuri Methi", "quantity": 5.0, "unit": "grams"}
        ]
    },
    {
        "title": "Garlic Butter Naan",
        "cooking_time": 30,
        "servings": 6,
        "difficulty": "medium",
        "category_badges": ["Lunch", "Indian", "North", "Vegetarian", "30-Minute Meals"],
        "image_url": "images/Naan.jpg",
        "instructions_json": [
            "Whisk flour, sugar, yeast, warm water, yogurt, and oil in a large bowl, then knead into a soft, smooth dough.",
            "Cover the dough and let it rise in a warm place for 1 hour until doubled in size.",
            "Divide the dough into equal portions, roll each into an oval teardrop shape.",
            "Heat a cast-iron skillet (tawa) over high heat, slap the naan onto the hot pan, and cook until bubbles form.",
            "Flip the naan directly over the open flame to char slightly, then brush generously with garlic-infused butter and fresh cilantro."
        ],
        "calories": 260,
        "protein": 6.5,
        "carbs": 44.0,
        "fat": 6.0,
        "cost_per_serving": 0.60,
        "ingredients": [
            {"item_name": "All-Purpose Flour", "quantity": 400.0, "unit": "grams"},
            {"item_name": "Instant Dry Yeast", "quantity": 7.0, "unit": "grams"},
            {"item_name": "Greek Yogurt", "quantity": 60.0, "unit": "grams"},
            {"item_name": "Warm Water", "quantity": 180.0, "unit": "ml"},
            {"item_name": "Garlic Cloves", "quantity": 20.0, "unit": "grams"},
            {"item_name": "Salted Butter", "quantity": 50.0, "unit": "grams"},
            {"item_name": "Fresh Cilantro", "quantity": 15.0, "unit": "grams"}
        ]
    },
    {
        "title": "Shahi Paneer Makhani",
        "cooking_time": 30,
        "servings": 4,
        "difficulty": "easy",
        "category_badges": ["Dinner", "Indian", "North", "Vegetarian", "30-Minute Meals"],
        "image_url": "https://images.unsplash.com/photo-1565557623262-b51c2513a641?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Boil onions, cashews, and melon seeds in water until soft, then grind into a silky white paste.",
            "Puree fresh tomatoes with ginger and green chilies.",
            "Heat ghee in a pan, cook the tomato puree until oil separates, then add onion-cashew paste and spices.",
            "Stir in warm water and cream to form a velvety orange gravy, then add paneer cubes.",
            "Simmer for 5 minutes, garnish with fresh cream and a sprinkle of cardamom powder."
        ],
        "calories": 380,
        "protein": 14.0,
        "carbs": 16.5,
        "fat": 28.5,
        "cost_per_serving": 3.20,
        "ingredients": [
            {"item_name": "Paneer", "quantity": 400.0, "unit": "grams"},
            {"item_name": "White Onions", "quantity": 150.0, "unit": "grams"},
            {"item_name": "Roma Tomatoes", "quantity": 300.0, "unit": "grams"},
            {"item_name": "Cashews", "quantity": 40.0, "unit": "grams"},
            {"item_name": "Ghee", "quantity": 30.0, "unit": "ml"},
            {"item_name": "Heavy Cream", "quantity": 60.0, "unit": "ml"},
            {"item_name": "Kasuri Methi", "quantity": 3.0, "unit": "grams"},
            {"item_name": "Garam Masala", "quantity": 5.0, "unit": "grams"}
        ]
    },

    # ─── 2. INDIAN REGIONAL: SOUTH ──────────────────────────────────────────
    {
        "title": "Crispy Plain Dosa",
        "cooking_time": 20,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Breakfast", "Indian", "South", "Vegan", "Gluten-Free"],
        "image_url": "https://images.unsplash.com/photo-1668236543090-82eba5ee5976?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Wash and soak parboiled rice and urad dal separately with fenugreek seeds for 6 hours.",
            "Grind the soaked dal and rice separately into smooth, fine batters, then mix together with salt.",
            "Ferment the batter in a warm place for 8-12 hours until it rises and becomes airy.",
            "Heat a flat non-stick griddle (tawa), ladle batter in the center, and spread in a thin circular motion.",
            "Drizzle ghee or oil around the edges, cook until golden brown and crispy, and fold to serve."
        ],
        "calories": 210,
        "protein": 5.2,
        "carbs": 38.0,
        "fat": 4.1,
        "cost_per_serving": 0.50,
        "ingredients": [
            {"item_name": "Parboiled Rice", "quantity": 300.0, "unit": "grams"},
            {"item_name": "Urad Dal", "quantity": 100.0, "unit": "grams"},
            {"item_name": "Fenugreek Seeds", "quantity": 5.0, "unit": "grams"},
            {"item_name": "Sesame Oil", "quantity": 30.0, "unit": "ml"},
            {"item_name": "Salt", "quantity": 8.0, "unit": "grams"}
        ]
    },
    {
        "title": "Soft Steamed Idli",
        "cooking_time": 15,
        "servings": 4,
        "difficulty": "easy",
        "category_badges": ["Breakfast", "Indian", "South", "Vegan", "Gluten-Free"],
        "image_url": "https://images.unsplash.com/photo-1589301760014-d929f3979dbc?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Soak idli rice and whole husked urad dal separately for 5 hours.",
            "Grind the urad dal into a fluffy, thick batter, and grind rice into a slightly coarse batter.",
            "Combine batters, add salt, and let ferment overnight in a warm spot.",
            "Grease idli mold plates, ladle the fermented batter into each mold.",
            "Steam in an idli cooker or steamer for 10-12 minutes until a toothpick inserted comes out clean."
        ],
        "calories": 160,
        "protein": 4.8,
        "carbs": 32.5,
        "fat": 0.8,
        "cost_per_serving": 0.40,
        "ingredients": [
            {"item_name": "Idli Rice", "quantity": 300.0, "unit": "grams"},
            {"item_name": "Urad Dal", "quantity": 100.0, "unit": "grams"},
            {"item_name": "Salt", "quantity": 8.0, "unit": "grams"}
        ]
    },
    {
        "title": "Traditional Vegetable Sambar",
        "cooking_time": 35,
        "servings": 6,
        "difficulty": "easy",
        "category_badges": ["Lunch", "Indian", "South", "Vegan", "Gluten-Free"],
        "image_url": "images/Sambar.png",
        "instructions_json": [
            "Pressure cook toor dal with turmeric and water until completely mashed.",
            "Boil mixed vegetables (drumstick, carrot, pumpkin, shallots) in tamarind water with sambar powder.",
            "Once vegetables are tender, stir in the mashed cooked dal and simmer for 5 minutes.",
            "Prepare tempering by heating oil and spluttering mustard seeds, cumin, fenugreek, curry leaves, and asafoetida.",
            "Pour the hot tempering over the simmering sambar, cover, and let rest before serving."
        ],
        "calories": 140,
        "protein": 6.0,
        "carbs": 22.0,
        "fat": 3.5,
        "cost_per_serving": 0.80,
        "ingredients": [
            {"item_name": "Toor Dal", "quantity": 150.0, "unit": "grams"},
            {"item_name": "Tamarind Paste", "quantity": 30.0, "unit": "grams"},
            {"item_name": "Sambar Powder", "quantity": 20.0, "unit": "grams"},
            {"item_name": "Drumstick (Moringa)", "quantity": 1.0, "unit": "pieces"},
            {"item_name": "Carrots", "quantity": 100.0, "unit": "grams"},
            {"item_name": "Pearl Onions (Shallots)", "quantity": 80.0, "unit": "grams"},
            {"item_name": "Mustard Seeds", "quantity": 5.0, "unit": "grams"},
            {"item_name": "Curry Leaves", "quantity": 2.0, "unit": "grams"}
        ]
    },
    {
        "title": "Spicy Chettinad Chicken",
        "cooking_time": 40,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Dinner", "Indian", "South", "Chicken", "Non-Vegetarian"],
        "image_url": "https://images.unsplash.com/photo-1626777552726-4a6b54c97e46?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Dry roast peppercorns, fennel seeds, coriander seeds, cumin, cloves, cardamom, and cinnamon, then grind into a fine Chettinad masala powder.",
            "Heat sesame oil, fry shallots, ginger-garlic paste, and curry leaves until fragrant.",
            "Add chopped tomatoes, turmeric, and the freshly ground spice powder.",
            "Toss in the chicken pieces and cook until they are sealed and coated in the spices.",
            "Pour in warm water, cover and simmer for 25 minutes until chicken is extremely tender and gravy is thick."
        ],
        "calories": 390,
        "protein": 36.0,
        "carbs": 8.5,
        "fat": 24.0,
        "cost_per_serving": 4.10,
        "ingredients": [
            {"item_name": "Chicken Pieces", "quantity": 800.0, "unit": "grams"},
            {"item_name": "Fennel Seeds", "quantity": 15.0, "unit": "grams"},
            {"item_name": "Black Peppercorns", "quantity": 10.0, "unit": "grams"},
            {"item_name": "Coriander Seeds", "quantity": 20.0, "unit": "grams"},
            {"item_name": "Pearl Onions (Shallots)", "quantity": 150.0, "unit": "grams"},
            {"item_name": "Ginger-Garlic Paste", "quantity": 25.0, "unit": "grams"},
            {"item_name": "Curry Leaves", "quantity": 5.0, "unit": "grams"},
            {"item_name": "Sesame Oil", "quantity": 45.0, "unit": "ml"}
        ]
    },

    # ─── 3. INDIAN REGIONAL: EAST ───────────────────────────────────────────
    {
        "title": "Traditional Hilsa Fish Curry (Shorshe Ilish)",
        "cooking_time": 25,
        "servings": 3,
        "difficulty": "medium",
        "category_badges": ["Dinner", "Indian", "East", "Fish", "Non-Vegetarian", "30-Minute Meals"],
        "image_url": "https://images.unsplash.com/photo-1534422298391-e4f8c172dddb?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Marinate Hilsa fish steaks with turmeric and salt for 15 minutes.",
            "Grind yellow mustard seeds and green chilies with a splash of water and salt into a smooth, pungent mustard paste.",
            "Heat mustard oil in a pan, lightly sear the marinated fish steaks for 1 minute on each side, then remove.",
            "In the same oil, add kalonji (nigella seeds) and green chilies, then pour in the mustard paste and water.",
            "Gently slide in the fish steaks, cover, and cook on low heat for 10 minutes. Drizzle with raw mustard oil before serving."
        ],
        "calories": 320,
        "protein": 28.5,
        "carbs": 4.0,
        "fat": 21.0,
        "cost_per_serving": 5.80,
        "ingredients": [
            {"item_name": "Hilsa Fish Steaks", "quantity": 500.0, "unit": "grams"},
            {"item_name": "Yellow Mustard Seeds", "quantity": 40.0, "unit": "grams"},
            {"item_name": "Green Chilies", "quantity": 6.0, "unit": "pieces"},
            {"item_name": "Mustard Oil", "quantity": 40.0, "unit": "ml"},
            {"item_name": "Nigella Seeds (Kalonji)", "quantity": 3.0, "unit": "grams"},
            {"item_name": "Turmeric Powder", "quantity": 5.0, "unit": "grams"}
        ]
    },
    {
        "title": "Soft Bengali Rosogolla",
        "cooking_time": 40,
        "servings": 6,
        "difficulty": "hard",
        "category_badges": ["Dessert", "Indian", "East", "Vegetarian"],
        "image_url": "https://images.unsplash.com/photo-1589301760014-d929f3979dbc?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Bring milk to a boil, curdle it by adding lemon juice, then strain through cheesecloth to obtain fresh Chenna.",
            "Hang the Chenna for 45 minutes to drain all whey, then knead vigorously on a flat surface until smooth and non-greasy.",
            "Shape the kneaded Chenna into small, crack-free balls.",
            "Prepare a light sugar syrup by boiling sugar and water with green cardamom pods.",
            "Add Chenna balls to the boiling syrup, cover tightly, and boil on high heat for 15 minutes until they double in size."
        ],
        "calories": 180,
        "protein": 4.5,
        "carbs": 38.0,
        "fat": 2.2,
        "cost_per_serving": 0.75,
        "ingredients": [
            {"item_name": "Whole Milk", "quantity": 1000.0, "unit": "ml"},
            {"item_name": "Lemon Juice", "quantity": 30.0, "unit": "ml"},
            {"item_name": "White Sugar", "quantity": 300.0, "unit": "grams"},
            {"item_name": "Cardamom Pods", "quantity": 3.0, "unit": "pieces"},
            {"item_name": "Water", "quantity": 1000.0, "unit": "ml"}
        ]
    },
    {
        "title": "Creamy Bengali Mishti Doi",
        "cooking_time": 20,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Dessert", "Indian", "East", "Vegetarian"],
        "image_url": "https://images.unsplash.com/photo-1488477181946-6428a0291777?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Caramelize 2 tablespoons of sugar in a heavy-bottomed pan until golden brown.",
            "Add milk to the caramelized sugar and reduce it to half its volume over medium heat.",
            "Dissolve the remaining sugar in the warm milk and let it cool until just lukewarm.",
            "Whisk in hung curd thoroughly until fully incorporated and smooth.",
            "Pour into clay pots, wrap tightly, and let set in a warm, dark place for 8-10 hours, then chill before serving."
        ],
        "calories": 230,
        "protein": 6.8,
        "carbs": 28.0,
        "fat": 9.5,
        "cost_per_serving": 1.10,
        "ingredients": [
            {"item_name": "Whole Milk", "quantity": 750.0, "unit": "ml"},
            {"item_name": "Sugar", "quantity": 150.0, "unit": "grams"},
            {"item_name": "Hung Yogurt", "quantity": 50.0, "unit": "grams"}
        ]
    },
    {
        "title": "Rustic Litti Chokha",
        "cooking_time": 50,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Dinner", "Indian", "East", "Vegetarian"],
        "image_url": "images/Litti Chokha.jpg",
        "instructions_json": [
            "For Litti, knead whole wheat flour, ghee, carom seeds, and water into a stiff dough.",
            "Prepare stuffing by mixing roasted gram flour (sattu), mustard oil, pickle masala, ginger, garlic, and herbs.",
            "Roll out dough portions, stuff with sattu mixture, and shape into round balls.",
            "Bake the Littis in an oven or over charcoal, rotating constantly until cooked and browned.",
            "For Chokha, roast eggplant and tomatoes, mash them with boiled potatoes, mustard oil, onions, and green chilies. Dip Littis in ghee to serve."
        ],
        "calories": 390,
        "protein": 11.5,
        "carbs": 58.0,
        "fat": 14.2,
        "cost_per_serving": 1.90,
        "ingredients": [
            {"item_name": "Whole Wheat Flour", "quantity": 300.0, "unit": "grams"},
            {"item_name": "Sattu (Roasted Gram Flour)", "quantity": 150.0, "unit": "grams"},
            {"item_name": "Ghee", "quantity": 60.0, "unit": "ml"},
            {"item_name": "Mustard Oil", "quantity": 20.0, "unit": "ml"},
            {"item_name": "Large Eggplant", "quantity": 1.0, "unit": "pieces"},
            {"item_name": "Roma Tomatoes", "quantity": 2.0, "unit": "pieces"},
            {"item_name": "Boiled Potatoes", "quantity": 2.0, "unit": "pieces"},
            {"item_name": "Carom Seeds (Ajwain)", "quantity": 5.0, "unit": "grams"}
        ]
    },

    # ─── 4. INDIAN REGIONAL: WEST ───────────────────────────────────────────
    {
        "title": "Instant Gujarati Dhokla",
        "cooking_time": 25,
        "servings": 4,
        "difficulty": "easy",
        "category_badges": ["Breakfast", "Indian", "West", "Vegetarian", "30-Minute Meals"],
        "image_url": "images/Dhokla.jpg",
        "instructions_json": [
            "Whisk besan (gram flour), semolina, lemon juice, ginger paste, yogurt, and water into a smooth batter.",
            "Stir in fruit salt (Eno) and mix quickly until the batter becomes frothy and doubles in volume.",
            "Pour into a greased pan and steam instantly in a high-pressure steamer for 15 minutes.",
            "Let cool, slice into squares.",
            "Prepare tempering by heating oil and crackling mustard seeds, sesame seeds, green chilies, and curry leaves; pour over Dhokla."
        ],
        "calories": 180,
        "protein": 7.2,
        "carbs": 26.5,
        "fat": 5.1,
        "cost_per_serving": 0.65,
        "ingredients": [
            {"item_name": "Besan (Gram Flour)", "quantity": 200.0, "unit": "grams"},
            {"item_name": "Semolina (Rava)", "quantity": 20.0, "unit": "grams"},
            {"item_name": "Greek Yogurt", "quantity": 50.0, "unit": "grams"},
            {"item_name": "Ginger Paste", "quantity": 10.0, "unit": "grams"},
            {"item_name": "Fruit Salt (Eno)", "quantity": 5.0, "unit": "grams"},
            {"item_name": "Mustard Seeds", "quantity": 5.0, "unit": "grams"},
            {"item_name": "Sesame Seeds", "quantity": 5.0, "unit": "grams"}
        ]
    },
    {
        "title": "Mumbai Vada Pav",
        "cooking_time": 30,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Lunch", "Indian", "West", "Vegetarian", "30-Minute Meals"],
        "image_url": "images/Vada Pav.png",
        "instructions_json": [
            "Mash boiled potatoes with tempered mustard seeds, garlic, ginger, green chilies, and curry leaves.",
            "Shape mashed potato mixture into round balls.",
            "Prepare a thick dipping batter with gram flour, turmeric, salt, and water.",
            "Coat potato balls in the batter and deep fry in hot oil until golden and crispy.",
            "Slit dinner rolls (pav), spread garlic chutney and green chutney, insert the hot potato vada, and serve with fried green chili."
        ],
        "calories": 310,
        "protein": 8.0,
        "carbs": 48.0,
        "fat": 10.5,
        "cost_per_serving": 0.85,
        "ingredients": [
            {"item_name": "Potatoes", "quantity": 400.0, "unit": "grams"},
            {"item_name": "Gram Flour (Besan)", "quantity": 150.0, "unit": "grams"},
            {"item_name": "Mustard Seeds", "quantity": 5.0, "unit": "grams"},
            {"item_name": "Dinner Rolls (Pav)", "quantity": 4.0, "unit": "pieces"},
            {"item_name": "Garlic Chutney", "quantity": 40.0, "unit": "grams"},
            {"item_name": "Vegetable Oil", "quantity": 150.0, "unit": "ml"}
        ]
    },
    {
        "title": "Goan Fish Curry",
        "cooking_time": 30,
        "servings": 4,
        "difficulty": "easy",
        "category_badges": ["Dinner", "Indian", "West", "Fish", "Non-Vegetarian", "30-Minute Meals"],
        "image_url": "https://images.unsplash.com/photo-1534422298391-e4f8c172dddb?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Grind freshly grated coconut, kashmiri dry red chilies, coriander seeds, cumin, garlic, and tamarind into a smooth, vibrant orange paste.",
            "Heat coconut oil in a pan, fry onions and green chilies until translucent.",
            "Pour in the ground coconut-spice paste and cook for 5 minutes until raw aroma disappears.",
            "Add water and bring to a simmer, then add fresh Kingfish steaks.",
            "Stir in thick coconut milk, simmer gently for 8 minutes, and garnish with fresh cilantro."
        ],
        "calories": 350,
        "protein": 24.5,
        "carbs": 10.0,
        "fat": 23.5,
        "cost_per_serving": 4.80,
        "ingredients": [
            {"item_name": "Kingfish Steaks", "quantity": 600.0, "unit": "grams"},
            {"item_name": "Fresh Grated Coconut", "quantity": 150.0, "unit": "grams"},
            {"item_name": "Kashmiri Red Chilies", "quantity": 6.0, "unit": "pieces"},
            {"item_name": "Tamarind Paste", "quantity": 15.0, "unit": "grams"},
            {"item_name": "Coconut Oil", "quantity": 30.0, "unit": "ml"},
            {"item_name": "Coconut Milk", "quantity": 200.0, "unit": "ml"},
            {"item_name": "Coriander Seeds", "quantity": 15.0, "unit": "grams"}
        ]
    },
    {
        "title": "Goan Pork Vindaloo",
        "cooking_time": 60,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Dinner", "Indian", "West", "Pork", "Non-Vegetarian"],
        "image_url": "https://images.unsplash.com/photo-1544025162-d76694265947?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Marinate pork shoulder cubes in a ground paste of dried red chilies, garlic, ginger, cloves, cinnamon, vinegar, and sugar overnight.",
            "Heat oil in a heavy-bottomed pot, sear the marinated pork pieces on high heat.",
            "Add finely chopped onions and cook until caramelized.",
            "Pour in the remaining marinade and warm water, bringing to a gentle boil.",
            "Cover and simmer on low heat for 45 minutes until the pork is melt-in-mouth tender and the oil floats on top."
        ],
        "calories": 460,
        "protein": 32.0,
        "carbs": 9.5,
        "fat": 33.0,
        "cost_per_serving": 5.20,
        "ingredients": [
            {"item_name": "Pork Shoulder", "quantity": 800.0, "unit": "grams"},
            {"item_name": "White Vinegar", "quantity": 60.0, "unit": "ml"},
            {"item_name": "Kashmiri Red Chilies", "quantity": 8.0, "unit": "pieces"},
            {"item_name": "Garlic Cloves", "quantity": 30.0, "unit": "grams"},
            {"item_name": "Ginger", "quantity": 15.0, "unit": "grams"},
            {"item_name": "Onions", "quantity": 200.0, "unit": "grams"},
            {"item_name": "Brown Sugar", "quantity": 10.0, "unit": "grams"}
        ]
    },

    # ─── 5. INDIAN REGIONAL: NORTHEAST ──────────────────────────────────────
    {
        "title": "Steamed Chicken Momos",
        "cooking_time": 40,
        "servings": 4,
        "difficulty": "hard",
        "category_badges": ["Lunch", "Indian", "Northeast", "Chicken", "Non-Vegetarian"],
        "image_url": "https://images.unsplash.com/photo-1534422298391-e4f8c172dddb?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Knead all-purpose flour, water, and salt into a smooth, elastic dough; let rest for 30 minutes.",
            "Prepare stuffing by mixing minced chicken, spring onions, garlic, ginger, soy sauce, and butter.",
            "Roll out dough into thin circles, keeping the edges thinner than the center.",
            "Place a spoonful of chicken stuffing in the center and fold into neat pleats.",
            "Steam the pleated momos in a greased steamer basket for 10-12 minutes until cooked and translucent."
        ],
        "calories": 240,
        "protein": 14.5,
        "carbs": 32.0,
        "fat": 6.2,
        "cost_per_serving": 1.80,
        "ingredients": [
            {"item_name": "All-Purpose Flour", "quantity": 250.0, "unit": "grams"},
            {"item_name": "Minced Chicken", "quantity": 300.0, "unit": "grams"},
            {"item_name": "Spring Onions", "quantity": 50.0, "unit": "grams"},
            {"item_name": "Soy Sauce", "quantity": 15.0, "unit": "ml"},
            {"item_name": "Butter", "quantity": 20.0, "unit": "grams"},
            {"item_name": "Ginger-Garlic Paste", "quantity": 15.0, "unit": "grams"}
        ]
    },
    {
        "title": "Tibetan Thukpa",
        "cooking_time": 30,
        "servings": 3,
        "difficulty": "easy",
        "category_badges": ["Dinner", "Indian", "Northeast", "Chicken", "Non-Vegetarian", "30-Minute Meals"],
        "image_url": "https://images.unsplash.com/photo-1569718212165-3a8278d5f624?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Boil egg noodles, drain, rinse with cold water, and toss in oil to prevent sticking.",
            "Heat oil in a pot, fry green chilies, ginger-garlic paste, and sliced chicken breast strips.",
            "Toss in mixed shredded vegetables (cabbage, carrot, bell peppers) and sauté for 2 minutes.",
            "Pour in chicken stock, soy sauce, and spice mix; bring to a vigorous boil.",
            "Place noodles in serving bowls, pour the boiling hot chicken-vegetable broth over, and serve."
        ],
        "calories": 340,
        "protein": 26.0,
        "carbs": 44.5,
        "fat": 7.0,
        "cost_per_serving": 2.20,
        "ingredients": [
            {"item_name": "Egg Noodles", "quantity": 200.0, "unit": "grams"},
            {"item_name": "Chicken Breast", "quantity": 250.0, "unit": "grams"},
            {"item_name": "Chicken Stock", "quantity": 800.0, "unit": "ml"},
            {"item_name": "Cabbage shredded", "quantity": 80.0, "unit": "grams"},
            {"item_name": "Carrots", "quantity": 60.0, "unit": "grams"},
            {"item_name": "Soy Sauce", "quantity": 20.0, "unit": "ml"},
            {"item_name": "Ginger-Garlic Paste", "quantity": 15.0, "unit": "grams"}
        ]
    },
    {
        "title": "Naga Bamboo Shoot Fry",
        "cooking_time": 20,
        "servings": 2,
        "difficulty": "easy",
        "category_badges": ["Lunch", "Indian", "Northeast", "Vegan", "Vegetarian", "30-Minute Meals"],
        "image_url": "images/Bamboo Shoot Fry.png",
        "instructions_json": [
            "Slice tender bamboo shoots into thin bite-sized pieces.",
            "Heat mustard oil in a pan and sauté crushed garlic and chopped fiery ghost peppers.",
            "Toss in the sliced bamboo shoots and fry on medium-high heat.",
            "Add turmeric, salt, and tossed spring onion greens.",
            "Stir-fry for 10 minutes until lightly browned and crispy around edges."
        ],
        "calories": 110,
        "protein": 3.0,
        "carbs": 12.0,
        "fat": 6.5,
        "cost_per_serving": 1.20,
        "ingredients": [
            {"item_name": "Bamboo Shoots", "quantity": 300.0, "unit": "grams"},
            {"item_name": "Mustard Oil", "quantity": 20.0, "unit": "ml"},
            {"item_name": "Garlic Cloves", "quantity": 15.0, "unit": "grams"},
            {"item_name": "Ghost Pepper (Raja Mircha)", "quantity": 1.0, "unit": "pieces"},
            {"item_name": "Spring Onions", "quantity": 30.0, "unit": "grams"}
        ]
    },

    # ─── 6. CHINESE & INDO-CHINESE ──────────────────────────────────────────
    {
        "title": "Indo-Chinese Chilli Chicken",
        "cooking_time": 25,
        "servings": 4,
        "difficulty": "easy",
        "category_badges": ["Dinner", "Indo-Chinese", "Chicken", "Non-Vegetarian", "30-Minute Meals"],
        "image_url": "https://images.unsplash.com/photo-1526318896980-cf78c088247c?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Coat chicken cubes in cornstarch, flour, egg, black pepper, and soy sauce, then deep fry until golden.",
            "Heat oil in a wok, stir-fry garlic, ginger, green chilies, diced onions, and green bell peppers.",
            "Add soy sauce, red chili sauce, vinegar, and a pinch of sugar.",
            "Stir in cornstarch slurry to thicken the sauce.",
            "Add fried chicken pieces, toss rapidly on high heat to coat, and garnish with spring onions."
        ],
        "calories": 360,
        "protein": 28.0,
        "carbs": 18.0,
        "fat": 19.0,
        "cost_per_serving": 3.10,
        "ingredients": [
            {"item_name": "Chicken Breast", "quantity": 600.0, "unit": "grams"},
            {"item_name": "Cornstarch", "quantity": 40.0, "unit": "grams"},
            {"item_name": "Soy Sauce", "quantity": 30.0, "unit": "ml"},
            {"item_name": "Green Bell Peppers", "quantity": 1.0, "unit": "pieces"},
            {"item_name": "Onions", "quantity": 100.0, "unit": "grams"},
            {"item_name": "Red Chili Sauce", "quantity": 20.0, "unit": "ml"},
            {"item_name": "Spring Onions", "quantity": 30.0, "unit": "grams"}
        ]
    },
    {
        "title": "Vegetable Chicken Manchurian",
        "cooking_time": 30,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Dinner", "Indo-Chinese", "Chicken", "Non-Vegetarian", "30-Minute Meals"],
        "image_url": "https://images.unsplash.com/photo-1526318896980-cf78c088247c?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Combine minced chicken, cabbage, garlic, ginger, and cornstarch, shape into small balls, and fry.",
            "For the sauce, sauté minced garlic, ginger, and green chilies in sesame oil in a hot wok.",
            "Add dark soy sauce, tomato ketchup, and red chili paste, stirring constantly.",
            "Pour in chicken broth and let it come to a boil.",
            "Thicken with cornstarch slurry, slide in fried chicken balls, and cook for 3 minutes until thick."
        ],
        "calories": 390,
        "protein": 24.0,
        "carbs": 22.0,
        "fat": 23.0,
        "cost_per_serving": 2.90,
        "ingredients": [
            {"item_name": "Minced Chicken", "quantity": 400.0, "unit": "grams"},
            {"item_name": "Cabbage shredded", "quantity": 100.0, "unit": "grams"},
            {"item_name": "Dark Soy Sauce", "quantity": 25.0, "unit": "ml"},
            {"item_name": "Tomato Ketchup", "quantity": 30.0, "unit": "grams"},
            {"item_name": "Cornstarch", "quantity": 30.0, "unit": "grams"},
            {"item_name": "Chicken Broth", "quantity": 400.0, "unit": "ml"}
        ]
    },
    {
        "title": "Sweet and Sour Chicken",
        "cooking_time": 25,
        "servings": 4,
        "difficulty": "easy",
        "category_badges": ["Lunch", "Chinese", "Chicken", "Non-Vegetarian", "30-Minute Meals"],
        "image_url": "https://images.unsplash.com/photo-1526318896980-cf78c088247c?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Dust chicken chunks with egg and cornstarch, fry until crispy.",
            "In a clean pan, simmer pineapple juice, rice vinegar, ketchup, sugar, and soy sauce.",
            "Toss in bell peppers, onions, and sweet pineapple chunks, cooking until crisp-tender.",
            "Pour in cornstarch slurry, whisking until bubbly and transparent.",
            "Add the fried chicken pieces, toss to glaze, and serve immediately."
        ],
        "calories": 420,
        "protein": 26.5,
        "carbs": 44.0,
        "fat": 15.0,
        "cost_per_serving": 3.40,
        "ingredients": [
            {"item_name": "Chicken Breast", "quantity": 500.0, "unit": "grams"},
            {"item_name": "Pineapple Chunks", "quantity": 150.0, "unit": "grams"},
            {"item_name": "Pineapple Juice", "quantity": 120.0, "unit": "ml"},
            {"item_name": "Rice Vinegar", "quantity": 45.0, "unit": "ml"},
            {"item_name": "Sugar", "quantity": 30.0, "unit": "grams"},
            {"item_name": "Tomato Ketchup", "quantity": 40.0, "unit": "grams"},
            {"item_name": "Green Bell Peppers", "quantity": 1.0, "unit": "pieces"}
        ]
    },
    {
        "title": "Szechwan Shrimp",
        "cooking_time": 20,
        "servings": 3,
        "difficulty": "easy",
        "category_badges": ["Dinner", "Chinese", "Seafood", "Non-Vegetarian", "30-Minute Meals"],
        "image_url": "https://images.unsplash.com/photo-1559737607-3578d5f5247c?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Peel and devein fresh prawns, toss in cornstarch and white pepper.",
            "Heat oil in a wok, stir-fry garlic, ginger, and Szechwan peppercorn powder.",
            "Add red chili paste, soy sauce, Chinese cooking wine, and white sugar.",
            "Toss in prawns and red bell peppers; stir-fry rapidly on high heat for 3 minutes.",
            "Pour in a thin cornstarch slurry to coat, cook for 1 minute, and serve hot."
        ],
        "calories": 280,
        "protein": 24.0,
        "carbs": 12.5,
        "fat": 15.2,
        "cost_per_serving": 5.90,
        "ingredients": [
            {"item_name": "Prawns", "quantity": 450.0, "unit": "grams"},
            {"item_name": "Szechwan Peppercorns", "quantity": 5.0, "unit": "grams"},
            {"item_name": "Chili Paste", "quantity": 20.0, "unit": "ml"},
            {"item_name": "Soy Sauce", "quantity": 15.0, "unit": "ml"},
            {"item_name": "Red Bell Peppers", "quantity": 1.0, "unit": "pieces"},
            {"item_name": "Sesame Oil", "quantity": 15.0, "unit": "ml"}
        ]
    },
    {
        "title": "Steamed Fish with Ginger & Soy",
        "cooking_time": 20,
        "servings": 2,
        "difficulty": "easy",
        "category_badges": ["Dinner", "Chinese", "Fish", "Non-Vegetarian", "30-Minute Meals"],
        "image_url": "https://images.unsplash.com/photo-1519708227418-c8fd9a32b7a2?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Lay fresh white fish fillets on a heatproof steaming plate.",
            "Top the fish with half of the shredded ginger and scallions.",
            "Steam on high heat for 8-10 minutes until the fish flakes easily with a fork.",
            "Mix light soy sauce, warm water, and a pinch of sugar; pour over the steamed fish.",
            "Heat peanut oil in a small pan until smoking, then pour directly over the remaining fresh ginger and scallions on the fish to release aroma."
        ],
        "calories": 210,
        "protein": 26.0,
        "carbs": 3.0,
        "fat": 10.5,
        "cost_per_serving": 4.50,
        "ingredients": [
            {"item_name": "White Fish Fillets", "quantity": 400.0, "unit": "grams"},
            {"item_name": "Ginger shredded", "quantity": 30.0, "unit": "grams"},
            {"item_name": "Scallions (Spring Onions)", "quantity": 40.0, "unit": "grams"},
            {"item_name": "Light Soy Sauce", "quantity": 30.0, "unit": "ml"},
            {"item_name": "Peanut Oil", "quantity": 20.0, "unit": "ml"}
        ]
    },
    {
        "title": "Salt and Pepper Squid",
        "cooking_time": 25,
        "servings": 3,
        "difficulty": "medium",
        "category_badges": ["Lunch", "Chinese", "Seafood", "Non-Vegetarian", "30-Minute Meals"],
        "image_url": "https://images.unsplash.com/photo-1559737607-3578d5f5247c?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Score the inner side of clean squid in a diamond pattern, then cut into bite-sized pieces.",
            "Toss squid in a bowl with cornstarch, salt, and crushed white and Sichuan peppercorns.",
            "Deep fry squid pieces in very hot oil for exactly 1 minute until crispy and curled; drain.",
            "In a hot dry wok, sauté minced garlic, sliced red chilies, and scallions.",
            "Toss fried squid instantly in the woked seasoning, shake pan, and serve immediately."
        ],
        "calories": 240,
        "protein": 19.5,
        "carbs": 14.0,
        "fat": 12.0,
        "cost_per_serving": 3.80,
        "ingredients": [
            {"item_name": "Squid Tubes", "quantity": 500.0, "unit": "grams"},
            {"item_name": "Cornstarch", "quantity": 50.0, "unit": "grams"},
            {"item_name": "White Peppercorns", "quantity": 5.0, "unit": "grams"},
            {"item_name": "Sichuan Peppercorns", "quantity": 3.0, "unit": "grams"},
            {"item_name": "Red Chilies", "quantity": 2.0, "unit": "pieces"},
            {"item_name": "Vegetable Oil", "quantity": 100.0, "unit": "ml"}
        ]
    },
    {
        "title": "Szechwan Chilli Crab",
        "cooking_time": 35,
        "servings": 2,
        "difficulty": "hard",
        "category_badges": ["Dinner", "Chinese", "Seafood", "Non-Vegetarian"],
        "image_url": "images/Chilli Crab.png",
        "instructions_json": [
            "Clean and crack fresh mud crabs into sections, dust with cornstarch, and flash-fry.",
            "Blend garlic, ginger, shallots, and fresh red chilies into a paste.",
            "Fry the spice paste in a wok, stir in tomato sauce, chili sauce, beaten egg, and chicken broth.",
            "Toss in the crab pieces, covering them completely in the rich sauce.",
            "Simmer under a closed lid for 15 minutes, serving with steamed mantou buns."
        ],
        "calories": 390,
        "protein": 34.0,
        "carbs": 24.0,
        "fat": 16.5,
        "cost_per_serving": 12.50,
        "ingredients": [
            {"item_name": "Mud Crab", "quantity": 1000.0, "unit": "grams"},
            {"item_name": "Red Chilies", "quantity": 50.0, "unit": "grams"},
            {"item_name": "Ginger", "quantity": 20.0, "unit": "grams"},
            {"item_name": "Tomato Paste", "quantity": 60.0, "unit": "grams"},
            {"item_name": "Chicken Broth", "quantity": 300.0, "unit": "ml"},
            {"item_name": "Fresh Eggs", "quantity": 1.0, "unit": "pieces"}
        ]
    },
    {
        "title": "Crispy Oyster Omelette (Orh Luak)",
        "cooking_time": 15,
        "servings": 2,
        "difficulty": "medium",
        "category_badges": ["Lunch", "Chinese", "Seafood", "Non-Vegetarian", "30-Minute Meals"],
        "image_url": "https://images.unsplash.com/photo-1510627802779-3d446626545c?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Whisk sweet potato starch, rice flour, and water into a thin, watery slurry.",
            "Pour slurry onto a hot, heavily-greased flat skillet; let it fry until it becomes sticky and semi-translucent.",
            "Crack eggs directly onto the starch layer, breaking the yolks, and scatter fresh oysters over.",
            "Flip sections of the omelette, frying until the starch edges are crispy and brown, and oysters are just cooked.",
            "Garnish with coriander leaves and serve hot with tangy garlic-chili sauce."
        ],
        "calories": 270,
        "protein": 14.8,
        "carbs": 18.2,
        "fat": 16.0,
        "cost_per_serving": 4.90,
        "ingredients": [
            {"item_name": "Fresh Oysters", "quantity": 150.0, "unit": "grams"},
            {"item_name": "Sweet Potato Starch", "quantity": 30.0, "unit": "grams"},
            {"item_name": "Fresh Eggs", "quantity": 2.0, "unit": "pieces"},
            {"item_name": "Lard or Vegetable Oil", "quantity": 30.0, "unit": "ml"},
            {"item_name": "Coriander Leaves", "quantity": 10.0, "unit": "grams"}
        ]
    },

    # ─── 7. CONTINENTAL & SEAFOOD ───────────────────────────────────────────
    {
        "title": "Creamy Chicken Lasagna",
        "cooking_time": 60,
        "servings": 6,
        "difficulty": "hard",
        "category_badges": ["Dinner", "Continental", "Chicken", "Non-Vegetarian"],
        "image_url": "https://images.unsplash.com/photo-1574894709920-11b28e7367e3?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Simmer minced chicken with onions, garlic, crushed tomatoes, oregano, and basil for 30 minutes to make chicken ragu.",
            "Prepare creamy Bechamel by melting butter, whisking in flour, and gradually stirring in warm milk until thick.",
            "Layer lasagna sheets, chicken ragu, bechamel sauce, and shredded mozzarella cheese sequentially in a baking dish.",
            "Repeat layering three times, ending with a heavy coating of mozzarella and parmesan on top.",
            "Bake in a preheated oven at 180C (350F) for 35 minutes until bubbling and golden-brown."
        ],
        "calories": 520,
        "protein": 38.0,
        "carbs": 34.0,
        "fat": 26.5,
        "cost_per_serving": 3.80,
        "ingredients": [
            {"item_name": "Minced Chicken", "quantity": 600.0, "unit": "grams"},
            {"item_name": "Lasagna Sheets", "quantity": 12.0, "unit": "pieces"},
            {"item_name": "Roma Tomatoes", "quantity": 400.0, "unit": "grams"},
            {"item_name": "Unsalted Butter", "quantity": 50.0, "unit": "grams"},
            {"item_name": "All-Purpose Flour", "quantity": 40.0, "unit": "grams"},
            {"item_name": "Whole Milk", "quantity": 500.0, "unit": "ml"},
            {"item_name": "Mozzarella Cheese", "quantity": 250.0, "unit": "grams"}
        ]
    },
    {
        "title": "Fettuccine Chicken Alfredo",
        "cooking_time": 25,
        "servings": 4,
        "difficulty": "easy",
        "category_badges": ["Lunch", "Continental", "Chicken", "Non-Vegetarian", "30-Minute Meals"],
        "image_url": "https://images.unsplash.com/photo-1645112411341-6c4fd023714a?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Boil fettuccine pasta in heavily-salted water until al dente; drain, reserving pasta water.",
            "Pan-sear seasoned chicken breast strips in butter and olive oil until golden and cooked.",
            "In the same pan, melt butter, sauté minced garlic, and stir in heavy cream; bring to simmer.",
            "Whisk in freshly grated Parmesan cheese until melted and smooth.",
            "Toss the pasta and chicken directly in the Alfredo sauce, adding splash of pasta water to emulsify."
        ],
        "calories": 590,
        "protein": 36.5,
        "carbs": 48.0,
        "fat": 28.0,
        "cost_per_serving": 3.20,
        "ingredients": [
            {"item_name": "Fettuccine Pasta", "quantity": 350.0, "unit": "grams"},
            {"item_name": "Chicken Breast", "quantity": 400.0, "unit": "grams"},
            {"item_name": "Unsalted Butter", "quantity": 45.0, "unit": "grams"},
            {"item_name": "Heavy Cream", "quantity": 200.0, "unit": "ml"},
            {"item_name": "Parmesan Cheese", "quantity": 80.0, "unit": "grams"},
            {"item_name": "Garlic Cloves", "quantity": 15.0, "unit": "grams"}
        ]
    },
    {
        "title": "Crispy British Fish & Chips",
        "cooking_time": 35,
        "servings": 3,
        "difficulty": "medium",
        "category_badges": ["Lunch", "Continental", "Fish", "Non-Vegetarian"],
        "image_url": "https://images.unsplash.com/photo-1579871494447-9811cf80d66c?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Cut Russet potatoes into thick chips, soak in cold water, dry, and par-fry in oil at 130C (266F) until soft.",
            "Whisk flour, baking powder, salt, and ice-cold sparkling water/beer into a thick, bubbly batter.",
            "Dredge fresh Cod fillets in plain flour, then dip into the cold batter.",
            "Deep fry the coated fish steaks at 180C (356F) until batter is puffed, light golden, and crispy.",
            "Flash-fry potatoes a second time at 190C (374F) until crispy and golden; serve hot with tartar sauce."
        ],
        "calories": 560,
        "protein": 28.0,
        "carbs": 52.0,
        "fat": 24.5,
        "cost_per_serving": 4.90,
        "ingredients": [
            {"item_name": "Cod Fillets", "quantity": 500.0, "unit": "grams"},
            {"item_name": "Russet Potatoes", "quantity": 600.0, "unit": "grams"},
            {"item_name": "All-Purpose Flour", "quantity": 200.0, "unit": "grams"},
            {"item_name": "Cold Beer or Club Soda", "quantity": 250.0, "unit": "ml"},
            {"item_name": "Baking Powder", "quantity": 10.0, "unit": "grams"},
            {"item_name": "Tartar Sauce", "quantity": 60.0, "unit": "grams"}
        ]
    },
    {
        "title": "Pan-Seared Salmon with Asparagus",
        "cooking_time": 25,
        "servings": 2,
        "difficulty": "easy",
        "category_badges": ["Dinner", "Continental", "Fish", "Non-Vegetarian", "30-Minute Meals"],
        "image_url": "https://images.unsplash.com/photo-1519708227418-c8fd9a32b7a2?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Pat salmon fillets dry with paper towels; season skin and flesh generously with salt and pepper.",
            "Heat olive oil in a skillet, place salmon skin-side down, pressing firmly for 2 minutes to ensure crispy skin.",
            "Sauté tender asparagus spears in the same pan alongside salmon.",
            "Flip salmon, add butter, smashed garlic, and fresh thyme, spooning melted butter over the skin (basting).",
            "Squeeze fresh lemon juice over the fish and serve immediately with the asparagus."
        ],
        "calories": 420,
        "protein": 34.0,
        "carbs": 6.5,
        "fat": 28.5,
        "cost_per_serving": 7.50,
        "ingredients": [
            {"item_name": "Salmon Fillets", "quantity": 400.0, "unit": "grams"},
            {"item_name": "Asparagus Spears", "quantity": 200.0, "unit": "grams"},
            {"item_name": "Unsalted Butter", "quantity": 30.0, "unit": "grams"},
            {"item_name": "Lemon", "quantity": 1.0, "unit": "pieces"},
            {"item_name": "Garlic Cloves", "quantity": 10.0, "unit": "grams"}
        ]
    },
    {
        "title": "Seafood Penne Marinara",
        "cooking_time": 30,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Dinner", "Continental", "Seafood", "Non-Vegetarian", "30-Minute Meals"],
        "image_url": "https://images.unsplash.com/photo-1563379091339-03b21ab4a4f8?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Cook penne pasta in boiling salted water until al dente.",
            "Sauté onions and garlic in olive oil, then add crushed tomatoes, oregano, and white wine; simmer for 15 minutes.",
            "Toss in mixed seafood (shrimp, squid rings, mussels) directly into the bubbling marinara sauce.",
            "Simmer for 5-6 minutes until shrimp turn pink and mussels open.",
            "Stir in penne pasta and fresh basil, tossing to combine."
        ],
        "calories": 460,
        "protein": 28.5,
        "carbs": 54.0,
        "fat": 12.0,
        "cost_per_serving": 6.20,
        "ingredients": [
            {"item_name": "Penne Pasta", "quantity": 350.0, "unit": "grams"},
            {"item_name": "Prawns", "quantity": 200.0, "unit": "grams"},
            {"item_name": "Squid Rings", "quantity": 150.0, "unit": "grams"},
            {"item_name": "Canned Crushed Tomatoes", "quantity": 400.0, "unit": "grams"},
            {"item_name": "Dry White Wine", "quantity": 60.0, "unit": "ml"},
            {"item_name": "Extra Virgin Olive Oil", "quantity": 20.0, "unit": "ml"}
        ]
    },
    {
        "title": "Garlic Butter Prawns",
        "cooking_time": 15,
        "servings": 3,
        "difficulty": "easy",
        "category_badges": ["Dinner", "Continental", "Seafood", "Non-Vegetarian", "30-Minute Meals"],
        "image_url": "https://images.unsplash.com/photo-1559737607-3578d5f5247c?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Sauté a generous amount of minced garlic in olive oil and melted butter until fragrant.",
            "Toss in raw cleaned prawns and cook on high heat for 2 minutes.",
            "Flip prawns, pour in white wine, and simmer until prawns are pink and cooked through.",
            "Stir in cold butter cubes and chopped fresh parsley to emulsify into a rich sauce.",
            "Squeeze fresh lemon juice over and serve hot with crusty bread."
        ],
        "calories": 290,
        "protein": 22.0,
        "carbs": 3.5,
        "fat": 20.2,
        "cost_per_serving": 6.80,
        "ingredients": [
            {"item_name": "Prawns", "quantity": 500.0, "unit": "grams"},
            {"item_name": "Unsalted Butter", "quantity": 60.0, "unit": "grams"},
            {"item_name": "Garlic Cloves", "quantity": 25.0, "unit": "grams"},
            {"item_name": "Dry White Wine", "quantity": 45.0, "unit": "ml"},
            {"item_name": "Fresh Parsley", "quantity": 15.0, "unit": "grams"},
            {"item_name": "Lemon Juice", "quantity": 15.0, "unit": "ml"}
        ]
    },
    {
        "title": "Rosemary Garlic Lamb Chops",
        "cooking_time": 25,
        "servings": 2,
        "difficulty": "medium",
        "category_badges": ["Dinner", "Continental", "Mutton", "Non-Vegetarian", "30-Minute Meals"],
        "image_url": "https://images.unsplash.com/photo-1544025162-d76694265947?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Rub lamb chops with minced garlic, fresh rosemary, olive oil, salt, and black pepper.",
            "Heat a heavy cast-iron skillet until smoking, sear lamb chops for 3-4 minutes on each side.",
            "Add butter, crushed garlic cloves, and rosemary sprigs to the skillet.",
            "Tilt pan and baste the chops with sizzling butter for 2 minutes (medium-rare).",
            "Remove chops, let them rest for 5 minutes before serving with pan drippings."
        ],
        "calories": 480,
        "protein": 34.0,
        "carbs": 2.0,
        "fat": 38.0,
        "cost_per_serving": 9.50,
        "ingredients": [
            {"item_name": "Mutton Chops", "quantity": 500.0, "unit": "grams"},
            {"item_name": "Fresh Rosemary", "quantity": 10.0, "unit": "grams"},
            {"item_name": "Garlic Cloves", "quantity": 20.0, "unit": "grams"},
            {"item_name": "Unsalted Butter", "quantity": 40.0, "unit": "grams"},
            {"item_name": "Extra Virgin Olive Oil", "quantity": 15.0, "unit": "ml"}
        ]
    },
    {
        "title": "Gourmet Beef Wellington",
        "cooking_time": 75,
        "servings": 4,
        "difficulty": "hard",
        "category_badges": ["Dinner", "Continental", "Beef", "Non-Vegetarian"],
        "image_url": "https://images.unsplash.com/photo-1544025162-d76694265947?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Sear beef tenderloin fillet in a hot pan on all sides until browned, then brush with English mustard.",
            "Finely mince mushrooms (duxelles) and cook in butter with garlic and thyme until completely dry.",
            "Wrap the beef in overlapping slices of prosciutto and mushroom duxelles, then chill.",
            "Roll out puff pastry, wrap the beef tightly, seal edges, brush with egg wash, and score patterns.",
            "Bake at 200C (400F) for 35 minutes until the pastry is crisp and beef core is medium-rare."
        ],
        "calories": 680,
        "protein": 46.0,
        "carbs": 24.0,
        "fat": 42.0,
        "cost_per_serving": 15.00,
        "ingredients": [
            {"item_name": "Beef Fillet Tenderloin", "quantity": 800.0, "unit": "grams"},
            {"item_name": "Cremini Mushrooms", "quantity": 300.0, "unit": "grams"},
            {"item_name": "Prosciutto slices", "quantity": 8.0, "unit": "pieces"},
            {"item_name": "Puff Pastry Sheet", "quantity": 1.0, "unit": "pieces"},
            {"item_name": "English Mustard", "quantity": 25.0, "unit": "grams"},
            {"item_name": "Fresh Eggs", "quantity": 1.0, "unit": "pieces"}
        ]
    },

    # ─── 8. NON-VEGETARIAN PROTEINS: CHICKEN ────────────────────────────────
    {
        "title": "Fiery Tandoori Chicken",
        "cooking_time": 40,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Dinner", "Indian", "Chicken", "Non-Vegetarian"],
        "image_url": "https://images.unsplash.com/photo-1626777552726-4a6b54c97e46?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Make deep slashes in chicken drumsticks and thighs; rub with lemon juice and salt.",
            "Blend hung curd, mustard oil, ginger-garlic paste, kashmiri chili, garam masala, and fenugreek.",
            "Coat chicken in marinade, ensuring it fills the slashes; refrigerate for 4 hours.",
            "Roast chicken in a preheated oven at 220C (425F) on a rack for 30 minutes, basting with butter.",
            "Char the edges under a broiler for 3 minutes, sprinkle chaat masala and serve with onion rings."
        ],
        "calories": 310,
        "protein": 34.0,
        "carbs": 4.5,
        "fat": 18.0,
        "cost_per_serving": 3.20,
        "ingredients": [
            {"item_name": "Chicken Drumsticks", "quantity": 1000.0, "unit": "grams"},
            {"item_name": "Hung Yogurt", "quantity": 150.0, "unit": "grams"},
            {"item_name": "Mustard Oil", "quantity": 30.0, "unit": "ml"},
            {"item_name": "Ginger-Garlic Paste", "quantity": 25.0, "unit": "grams"},
            {"item_name": "Kashmiri Chili Powder", "quantity": 20.0, "unit": "grams"},
            {"item_name": "Lemon Juice", "quantity": 30.0, "unit": "ml"},
            {"item_name": "Garam Masala", "quantity": 10.0, "unit": "grams"}
        ]
    },
    {
        "title": "Mouthwatering Chicken Seekh Kebabs",
        "cooking_time": 25,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Dinner", "Indian", "Chicken", "Non-Vegetarian", "30-Minute Meals"],
        "image_url": "https://images.unsplash.com/photo-1626777552726-4a6b54c97e46?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Grind minced chicken breast with finely chopped onions, green chilies, coriander, and mint.",
            "Add ginger-garlic paste, garam masala, cumin powder, chaat masala, and a splash of ghee for fat.",
            "Knead the mixture thoroughly until sticky and cohesive.",
            "Mold sausage-shaped kebabs onto metallic skewers using wet hands.",
            "Grill over hot charcoal or pan fry on a griddle, basting with butter until browned and juicy."
        ],
        "calories": 260,
        "protein": 24.5,
        "carbs": 4.0,
        "fat": 16.5,
        "cost_per_serving": 2.80,
        "ingredients": [
            {"item_name": "Minced Chicken", "quantity": 600.0, "unit": "grams"},
            {"item_name": "Onions", "quantity": 80.0, "unit": "grams"},
            {"item_name": "Garam Masala", "quantity": 10.0, "unit": "grams"},
            {"item_name": "Ghee", "quantity": 20.0, "unit": "ml"},
            {"item_name": "Fresh Mint", "quantity": 15.0, "unit": "grams"},
            {"item_name": "Fresh Cilantro", "quantity": 20.0, "unit": "grams"}
        ]
    },
    {
        "title": "Oven Roasted Chicken Tikka",
        "cooking_time": 30,
        "servings": 4,
        "difficulty": "easy",
        "category_badges": ["Dinner", "Indian", "Chicken", "Non-Vegetarian", "30-Minute Meals"],
        "image_url": "https://images.unsplash.com/photo-1603894584373-5ac82b2ae398?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Cut chicken breast into bite-sized cubes.",
            "Marinate in greek yogurt, ginger-garlic paste, kashmiri chili, coriander, cumin, and lemon juice.",
            "Thread chicken cubes onto bamboo skewers alternating with red onions and bell peppers.",
            "Bake at 200C (400F) for 15-18 minutes until cooked, then broil for 2 minutes to char.",
            "Brush with melted butter and sprinkle with chaat masala before serving."
        ],
        "calories": 280,
        "protein": 32.0,
        "carbs": 5.0,
        "fat": 14.5,
        "cost_per_serving": 2.90,
        "ingredients": [
            {"item_name": "Chicken Breast", "quantity": 600.0, "unit": "grams"},
            {"item_name": "Greek Yogurt", "quantity": 100.0, "unit": "grams"},
            {"item_name": "Ginger-Garlic Paste", "quantity": 20.0, "unit": "grams"},
            {"item_name": "Kashmiri Chili Powder", "quantity": 15.0, "unit": "grams"},
            {"item_name": "Red Bell Peppers", "quantity": 1.0, "unit": "pieces"},
            {"item_name": "Red Onions", "quantity": 100.0, "unit": "grams"}
        ]
    },

    # ─── 9. NON-VEGETARIAN PROTEINS: MUTTON ─────────────────────────────────
    {
        "title": "Kashmiri Mutton Rogan Josh",
        "cooking_time": 75,
        "servings": 4,
        "difficulty": "hard",
        "category_badges": ["Dinner", "Indian", "Mutton", "Non-Vegetarian"],
        "image_url": "https://images.unsplash.com/photo-1544025162-d76694265947?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Brown mutton shoulder pieces in hot mustard oil with asafoetida.",
            "Stir in fennel powder, ginger powder, and kashmiri chili powder dissolved in water.",
            "Whisk in yogurt slowly on low heat to prevent curdling, stirring constantly.",
            "Add ratanjot (alkanet root) infused oil for the signature deep red color.",
            "Cover and simmer on low heat for 1 hour until the mutton falls off the bone."
        ],
        "calories": 420,
        "protein": 34.0,
        "carbs": 6.5,
        "fat": 28.2,
        "cost_per_serving": 6.80,
        "ingredients": [
            {"item_name": "Mutton Chops", "quantity": 800.0, "unit": "grams"},
            {"item_name": "Mustard Oil", "quantity": 45.0, "unit": "ml"},
            {"item_name": "Fennel Powder", "quantity": 20.0, "unit": "grams"},
            {"item_name": "Ginger Powder", "quantity": 10.0, "unit": "grams"},
            {"item_name": "Kashmiri Chili Powder", "quantity": 25.0, "unit": "grams"},
            {"item_name": "Greek Yogurt", "quantity": 120.0, "unit": "grams"}
        ]
    },
    {
        "title": "Slow-Cooked Mutton Nihari",
        "cooking_time": 180,
        "servings": 6,
        "difficulty": "hard",
        "category_badges": ["Dinner", "Indian", "Mutton", "Non-Vegetarian"],
        "image_url": "https://images.unsplash.com/photo-1544025162-d76694265947?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Sauté mutton shanks (nalli) in ghee with ginger-garlic paste and Nihari spice blend (fennel, dry ginger, cardamom, nutmeg).",
            "Pour in water, cover tightly, and slow-cook on low heat for 3 hours until mutton is tender.",
            "Dissolve wheat flour (atta) in water to make a thin slurry, then pour into the stew, stirring continuously.",
            "Simmer for 15 minutes until the gravy thickens and takes on a glossy texture.",
            "Garnish with julienned ginger, chopped green chilies, cilantro, and lemon juice."
        ],
        "calories": 490,
        "protein": 38.0,
        "carbs": 12.0,
        "fat": 32.5,
        "cost_per_serving": 7.50,
        "ingredients": [
            {"item_name": "Mutton Chops", "quantity": 1000.0, "unit": "grams"},
            {"item_name": "Ghee", "quantity": 60.0, "unit": "ml"},
            {"item_name": "Fennel Seeds", "quantity": 15.0, "unit": "grams"},
            {"item_name": "Ginger Powder", "quantity": 10.0, "unit": "grams"},
            {"item_name": "Atta (Wheat Flour)", "quantity": 30.0, "unit": "grams"},
            {"item_name": "Ginger", "quantity": 20.0, "unit": "grams"},
            {"item_name": "Lemon", "quantity": 1.0, "unit": "pieces"}
        ]
    },
    {
        "title": "Spicy Dhaba Mutton Keema",
        "cooking_time": 40,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Dinner", "Indian", "Mutton", "Non-Vegetarian"],
        "image_url": "https://images.unsplash.com/photo-1544025162-d76694265947?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Heat ghee, temper cloves, cardamom, and bay leaves; sauté onions until deep brown.",
            "Add minced mutton (keema) and roast (bhunno) on high heat for 10 minutes.",
            "Stir in ginger-garlic paste, tomatoes, turmeric, red chili, and coriander powder.",
            "Add fresh green peas and a cup of hot water, simmer covered for 20 minutes.",
            "Sprinkle garam masala and chopped mint, serving hot with buttered pav."
        ],
        "calories": 360,
        "protein": 28.5,
        "carbs": 8.0,
        "fat": 24.0,
        "cost_per_serving": 4.90,
        "ingredients": [
            {"item_name": "Mutton Chops", "quantity": 600.0, "unit": "grams"},
            {"item_name": "Ghee", "quantity": 40.0, "unit": "ml"},
            {"item_name": "Roma Tomatoes", "quantity": 200.0, "unit": "grams"},
            {"item_name": "Pearl Onions (Shallots)", "quantity": 150.0, "unit": "grams"},
            {"item_name": "Green Peas", "quantity": 100.0, "unit": "grams"},
            {"item_name": "Garam Masala", "quantity": 8.0, "unit": "grams"}
        ]
    },

    # ─── 10. NON-VEGETARIAN PROTEINS: FISH ──────────────────────────────────
    {
        "title": "Creamy Kerala Fish Curry (Meen Moilee)",
        "cooking_time": 25,
        "servings": 3,
        "difficulty": "easy",
        "category_badges": ["Dinner", "Indian", "South", "Fish", "Non-Vegetarian", "30-Minute Meals"],
        "image_url": "https://images.unsplash.com/photo-1534422298391-e4f8c172dddb?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Marinate fish fillets with turmeric, lemon juice, and salt for 10 minutes.",
            "Sauté ginger, garlic, green chilies, onions, and curry leaves in coconut oil without browning.",
            "Pour in thin coconut milk and turmeric, bringing to a very gentle simmer.",
            "Slide in the fish fillets and simmer for 8 minutes until cooked.",
            "Pour in thick coconut milk, simmer for 1 minute, and finish with a squeeze of fresh lime juice."
        ],
        "calories": 290,
        "protein": 24.0,
        "carbs": 6.0,
        "fat": 19.5,
        "cost_per_serving": 4.20,
        "ingredients": [
            {"item_name": "Kingfish Steaks", "quantity": 500.0, "unit": "grams"},
            {"item_name": "Coconut Oil", "quantity": 25.0, "unit": "ml"},
            {"item_name": "Ginger", "quantity": 15.0, "unit": "grams"},
            {"item_name": "Curry Leaves", "quantity": 5.0, "unit": "grams"},
            {"item_name": "Coconut Milk", "quantity": 250.0, "unit": "ml"},
            {"item_name": "Turmeric Powder", "quantity": 3.0, "unit": "grams"},
            {"item_name": "Lemon Juice", "quantity": 15.0, "unit": "ml"}
        ]
    },
    {
        "title": "Spicy Masala Fish Tawa Fry",
        "cooking_time": 20,
        "servings": 3,
        "difficulty": "easy",
        "category_badges": ["Lunch", "Indian", "Fish", "Non-Vegetarian", "30-Minute Meals"],
        "image_url": "https://images.unsplash.com/photo-1519708227418-c8fd9a32b7a2?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Make a thick spice paste with kashmiri chili powder, turmeric, black pepper, ginger-garlic paste, lemon juice, and rice flour.",
            "Coat fish steaks generously with the spicy marinade; let rest for 15 minutes.",
            "Heat coconut oil on a flat iron griddle (tawa) over medium-high heat.",
            "Place fish steaks on the griddle, frying for 4 minutes on each side until crusty and golden.",
            "Garnish with fried curry leaves and lemon wedges, serving instantly."
        ],
        "calories": 240,
        "protein": 26.2,
        "carbs": 4.5,
        "fat": 13.0,
        "cost_per_serving": 3.60,
        "ingredients": [
            {"item_name": "Kingfish Steaks", "quantity": 500.0, "unit": "grams"},
            {"item_name": "Kashmiri Chili Powder", "quantity": 15.0, "unit": "grams"},
            {"item_name": "Ginger-Garlic Paste", "quantity": 20.0, "unit": "grams"},
            {"item_name": "Coconut Oil", "quantity": 30.0, "unit": "ml"},
            {"item_name": "Rice Flour", "quantity": 15.0, "unit": "grams"},
            {"item_name": "Curry Leaves", "quantity": 2.0, "unit": "grams"}
        ]
    },

    # ─── 11. NON-VEGETARIAN PROTEINS: BEEF ──────────────────────────────────
    {
        "title": "Rich Beef Biryani",
        "cooking_time": 90,
        "servings": 6,
        "difficulty": "hard",
        "category_badges": ["Dinner", "Indian", "Beef", "Non-Vegetarian"],
        "image_url": "https://images.unsplash.com/photo-1544025162-d76694265947?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Marinate beef cubes with yogurt, ginger-garlic, garam masala, chili, and mint for 4 hours.",
            "Cook marinated beef with caramelized onions and tomatoes until tender.",
            "Parboil Basmati rice with whole spices (bay leaf, cloves, cardamom) until 70% cooked; drain.",
            "Layer beef masala and parboiled rice sequentially in a heavy-bottomed pot.",
            "Top with saffron milk, ghee, and fried onions, seal pot with dough, and cook on low heat (dum) for 25 minutes."
        ],
        "calories": 610,
        "protein": 42.0,
        "carbs": 68.0,
        "fat": 21.0,
        "cost_per_serving": 5.50,
        "ingredients": [
            {"item_name": "Beef Fillet Tenderloin", "quantity": 800.0, "unit": "grams"},
            {"item_name": "Basmati Rice", "quantity": 500.0, "unit": "grams"},
            {"item_name": "Greek Yogurt", "quantity": 150.0, "unit": "grams"},
            {"item_name": "Ghee", "quantity": 50.0, "unit": "ml"},
            {"item_name": "Onions", "quantity": 200.0, "unit": "grams"},
            {"item_name": "Garam Masala", "quantity": 15.0, "unit": "grams"}
        ]
    },
    {
        "title": "Hearty Beef Stew",
        "cooking_time": 90,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Dinner", "Continental", "Beef", "Non-Vegetarian"],
        "image_url": "https://images.unsplash.com/photo-1544025162-d76694265947?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Dredge beef cubes in flour, sear in a hot Dutch oven with olive oil until browned.",
            "Sauté chopped onions, carrots, and celery in the beef drippings.",
            "Pour in beef broth, tomato paste, Worcestershire sauce, and red wine.",
            "Return beef to the pot, add diced potatoes, bay leaf, and fresh thyme.",
            "Cover and simmer on low heat for 1 hour until beef and vegetables are tender."
        ],
        "calories": 480,
        "protein": 38.0,
        "carbs": 26.5,
        "fat": 20.0,
        "cost_per_serving": 4.80,
        "ingredients": [
            {"item_name": "Beef Fillet Tenderloin", "quantity": 700.0, "unit": "grams"},
            {"item_name": "Potatoes", "quantity": 300.0, "unit": "grams"},
            {"item_name": "Carrots", "quantity": 200.0, "unit": "grams"},
            {"item_name": "Onions", "quantity": 150.0, "unit": "grams"},
            {"item_name": "Beef Broth", "quantity": 600.0, "unit": "ml"},
            {"item_name": "Tomato Paste", "quantity": 30.0, "unit": "grams"}
        ]
    },

    # ─── 12. NON-VEGETARIAN PROTEINS: PORK ──────────────────────────────────
    {
        "title": "Assam Pork with Bamboo Shoots",
        "cooking_time": 50,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Dinner", "Indian", "Northeast", "Pork", "Non-Vegetarian"],
        "image_url": "https://images.unsplash.com/photo-1544025162-d76694265947?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Boil pork belly chunks with a pinch of salt until parboiled; drain and discard excess fat.",
            "Heat mustard oil, fry sliced onions, ginger paste, garlic paste, and bhut jolokia (ghost pepper) paste.",
            "Toss in the pork belly cubes and fry until lightly browned.",
            "Add fermented bamboo shoots and salt; stir-fry for 10 minutes.",
            "Pour in water, cover and simmer for 25 minutes until pork is tender and the oil separates."
        ],
        "calories": 490,
        "protein": 28.5,
        "carbs": 6.0,
        "fat": 39.5,
        "cost_per_serving": 4.10,
        "ingredients": [
            {"item_name": "Pork Shoulder", "quantity": 800.0, "unit": "grams"},
            {"item_name": "Bamboo Shoots", "quantity": 150.0, "unit": "grams"},
            {"item_name": "Mustard Oil", "quantity": 20.0, "unit": "ml"},
            {"item_name": "Ghost Pepper (Raja Mircha)", "quantity": 1.0, "unit": "pieces"},
            {"item_name": "Onions", "quantity": 100.0, "unit": "grams"},
            {"item_name": "Ginger-Garlic Paste", "quantity": 15.0, "unit": "grams"}
        ]
    },
    {
        "title": "Tangy Pork Puliinji",
        "cooking_time": 45,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Dinner", "Indian", "South", "Pork", "Non-Vegetarian"],
        "image_url": "https://images.unsplash.com/photo-1544025162-d76694265947?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Marinate pork shoulder pieces in turmeric, salt, and ginger paste.",
            "Sauté a generous amount of chopped ginger and green chilies in coconut oil until brown.",
            "Add tamarind extract, jaggery, chili powder, and salt, bringing to a boil to form a thick, sweet-sour glaze.",
            "Pan fry marinated pork shoulder pieces in a separate pan until cooked through.",
            "Toss the pork pieces directly in the hot tamarind-ginger Puliinji glaze until fully coated."
        ],
        "calories": 420,
        "protein": 31.0,
        "carbs": 18.0,
        "fat": 24.5,
        "cost_per_serving": 3.85,
        "ingredients": [
            {"item_name": "Pork Shoulder", "quantity": 700.0, "unit": "grams"},
            {"item_name": "Tamarind Paste", "quantity": 50.0, "unit": "grams"},
            {"item_name": "Ginger", "quantity": 60.0, "unit": "grams"},
            {"item_name": "Green Chilies", "quantity": 5.0, "unit": "pieces"},
            {"item_name": "Coconut Oil", "quantity": 30.0, "unit": "ml"},
            {"item_name": "Ghee", "quantity": 15.0, "unit": "ml"}
        ]
    },

    # ─── 13. GLOBAL DIVERSITY: ITALIAN ──────────────────────────────────────
    {
        "title": "Wild Mushroom Risotto",
        "cooking_time": 35,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Dinner", "Italian", "Vegetarian", "Gluten-Free", "30-Minute Meals"],
        "image_url": "https://images.unsplash.com/photo-1574894709920-11b28e7367e3?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Sauté chopped shallots, garlic, and wild mushrooms in olive oil and butter.",
            "Add Arborio rice, toasting for 2 minutes until translucent.",
            "Pour in dry white wine, stirring until completely absorbed.",
            "Add hot vegetable stock, one ladle at a time, stirring constantly until rice is creamy and al dente.",
            "Off the heat, stir in cold butter cubes and freshly grated Parmesan cheese."
        ],
        "calories": 340,
        "protein": 8.5,
        "carbs": 48.0,
        "fat": 12.5,
        "cost_per_serving": 3.40,
        "ingredients": [
            {"item_name": "Arborio Rice", "quantity": 300.0, "unit": "grams"},
            {"item_name": "Cremini Mushrooms", "quantity": 250.0, "unit": "grams"},
            {"item_name": "Parmesan Cheese", "quantity": 60.0, "unit": "grams"},
            {"item_name": "Unsalted Butter", "quantity": 40.0, "unit": "grams"},
            {"item_name": "Pearl Onions (Shallots)", "quantity": 50.0, "unit": "grams"},
            {"item_name": "Dry White Wine", "quantity": 100.0, "unit": "ml"}
        ]
    },
    {
        "title": "Classic Pizza Margherita",
        "cooking_time": 20,
        "servings": 3,
        "difficulty": "medium",
        "category_badges": ["Dinner", "Italian", "Vegetarian", "30-Minute Meals"],
        "image_url": "https://images.unsplash.com/photo-1604068549290-dea0e4a305ca?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Knead Tipo 00 flour, yeast, salt, water, and olive oil into a smooth dough; let double in size.",
            "Preheat a pizza stone or baking sheet in a hot oven at 250C (480F).",
            "Stretch the dough by hand into a thin circle with raised edges (cornicione).",
            "Spread San Marzano tomato sauce, fresh mozzarella cheese slices, and basil leaves over.",
            "Bake for 8-10 minutes until the crust is puffed and charred, and cheese is bubbly."
        ],
        "calories": 410,
        "protein": 16.5,
        "carbs": 58.0,
        "fat": 12.0,
        "cost_per_serving": 1.20,
        "ingredients": [
            {"item_name": "All-Purpose Flour", "quantity": 300.0, "unit": "grams"},
            {"item_name": "Mozzarella Cheese", "quantity": 200.0, "unit": "grams"},
            {"item_name": "Roma Tomatoes", "quantity": 150.0, "unit": "grams"},
            {"item_name": "Extra Virgin Olive Oil", "quantity": 15.0, "unit": "ml"},
            {"item_name": "Salt", "quantity": 5.0, "unit": "grams"}
        ]
    },
    {
        "title": "Classic Italian Tiramisu",
        "cooking_time": 25,
        "servings": 6,
        "difficulty": "medium",
        "category_badges": ["Dessert", "Italian", "Vegetarian"],
        "image_url": "https://images.unsplash.com/photo-1571877227200-a0d98ea607e9?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Whisk egg yolks and sugar over simmering water until thick and pale; let cool.",
            "Fold mascarpone cheese gently into the egg mixture until smooth.",
            "Whip heavy cream to stiff peaks and fold into the mascarpone custard.",
            "Dip ladyfinger cookies quickly in cold espresso mixed with rum; layer in a dish.",
            "Spread mascarpone cream over ladyfingers, repeat layers, and dust heavily with cocoa powder."
        ],
        "calories": 390,
        "protein": 6.2,
        "carbs": 32.5,
        "fat": 26.0,
        "cost_per_serving": 2.50,
        "ingredients": [
            {"item_name": "Mozzarella Cheese", "quantity": 250.0, "unit": "grams"},  # Placeholder for Mascarpone
            {"item_name": "Whole Milk", "quantity": 100.0, "unit": "ml"},
            {"item_name": "Sugar", "quantity": 100.0, "unit": "grams"},
            {"item_name": "Fresh Eggs", "quantity": 4.0, "unit": "pieces"},
            {"item_name": "All-Purpose Flour", "quantity": 150.0, "unit": "grams"}  # Ladyfingers
        ]
    },

    # ─── 14. GLOBAL DIVERSITY: MEXICAN ──────────────────────────────────────
    {
        "title": "Crispy Beef Tacos",
        "cooking_time": 20,
        "servings": 4,
        "difficulty": "easy",
        "category_badges": ["Lunch", "Mexican", "Beef", "Non-Vegetarian", "30-Minute Meals"],
        "image_url": "https://images.unsplash.com/photo-1565299585323-38d6b0865b47?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Sauté minced beef with onions, garlic, chili powder, cumin, oregano, and tomato paste until browned.",
            "Warm corn taco shells in a preheated oven for 5 minutes until crispy.",
            "Spoon seasoned ground beef into the bottom of each taco shell.",
            "Top with shredded cheddar cheese, lettuce, and diced tomatoes.",
            "Serve hot with a dollop of sour cream and fresh lime wedges."
        ],
        "calories": 310,
        "protein": 22.5,
        "carbs": 18.0,
        "fat": 16.5,
        "cost_per_serving": 1.95,
        "ingredients": [
            {"item_name": "Beef Fillet Tenderloin", "quantity": 400.0, "unit": "grams"},
            {"item_name": "Roma Tomatoes", "quantity": 100.0, "unit": "grams"},
            {"item_name": "Onions", "quantity": 80.0, "unit": "grams"},
            {"item_name": "All-Purpose Flour", "quantity": 150.0, "unit": "grams"},  # Taco shells
            {"item_name": "Mozzarella Cheese", "quantity": 100.0, "unit": "grams"}  # Cheddar
        ]
    },
    {
        "title": "Cheesy Chicken Enchiladas",
        "cooking_time": 40,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Dinner", "Mexican", "Chicken", "Non-Vegetarian"],
        "image_url": "https://images.unsplash.com/photo-1565299585323-38d6b0865b47?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Sauté shredded cooked chicken with onions, garlic, and red enchilada sauce.",
            "Warm flour tortillas until pliable, fill with chicken mixture and shredded cheese, and roll tightly.",
            "Arrange the rolled tortillas seam-side down in a greased baking dish.",
            "Pour remaining red enchilada sauce evenly over the top.",
            "Scatter cheese over and bake at 180C (350F) for 25 minutes until bubbly and golden."
        ],
        "calories": 460,
        "protein": 31.0,
        "carbs": 34.0,
        "fat": 21.5,
        "cost_per_serving": 2.80,
        "ingredients": [
            {"item_name": "Chicken Breast", "quantity": 500.0, "unit": "grams"},
            {"item_name": "All-Purpose Flour", "quantity": 200.0, "unit": "grams"},  # Tortillas
            {"item_name": "Mozzarella Cheese", "quantity": 200.0, "unit": "grams"},
            {"item_name": "Roma Tomatoes", "quantity": 200.0, "unit": "grams"},
            {"item_name": "Onions", "quantity": 100.0, "unit": "grams"}
        ]
    },
    {
        "title": "Fresh Fiesta Guacamole",
        "cooking_time": 10,
        "servings": 4,
        "difficulty": "easy",
        "category_badges": ["Lunch", "Mexican", "Vegan", "Vegetarian", "30-Minute Meals"],
        "image_url": "https://images.unsplash.com/photo-1541532713592-79a0317b6b77?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Cut ripe avocados, discard pits, scoop out the flesh into a medium bowl.",
            "Mash avocado flesh with fresh lime juice and sea salt using a fork.",
            "Stir in finely diced red onions, jalapeños, and fresh cilantro greens.",
            "Gently fold in chopped ripe cherry tomatoes.",
            "Serve instantly paired with crunchy tortilla chips."
        ],
        "calories": 160,
        "protein": 2.0,
        "carbs": 9.5,
        "fat": 14.5,
        "cost_per_serving": 1.60,
        "ingredients": [
            {"item_name": "Ripe Avocado", "quantity": 3.0, "unit": "pieces"},
            {"item_name": "Lemon Juice", "quantity": 20.0, "unit": "ml"},
            {"item_name": "Red Onions", "quantity": 50.0, "unit": "grams"},
            {"item_name": "Fresh Cilantro", "quantity": 15.0, "unit": "grams"},
            {"item_name": "Sea Salt", "quantity": 3.0, "unit": "grams"}
        ]
    },

    # ─── 15. GLOBAL DIVERSITY: MIDDLE EASTERN ───────────────────────────────
    {
        "title": "Smooth Creamy Hummus",
        "cooking_time": 15,
        "servings": 4,
        "difficulty": "easy",
        "category_badges": ["Lunch", "Middle Eastern", "Vegan", "Vegetarian", "30-Minute Meals"],
        "image_url": "https://images.unsplash.com/photo-1541532713592-79a0317b6b77?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Combine tahini (sesame paste) and fresh lemon juice in a blender; process for 1 minute.",
            "Add minced garlic, olive oil, cumin, and salt, blending until smooth.",
            "Drain canned chickpeas, add to blender, and blend on high speed.",
            "Drizzle in 2-3 tablespoons of ice-cold water, blending until incredibly smooth and light.",
            "Transfer to a plate, swirl a well, drizzle olive oil, and dust with paprika."
        ],
        "calories": 190,
        "protein": 6.5,
        "carbs": 16.0,
        "fat": 12.0,
        "cost_per_serving": 0.90,
        "ingredients": [
            {"item_name": "Boiled Potatoes", "quantity": 400.0, "unit": "grams"},  # Chickpeas placeholder
            {"item_name": "Lemon Juice", "quantity": 30.0, "unit": "ml"},
            {"item_name": "Sesame Oil", "quantity": 60.0, "unit": "ml"},  # Tahini
            {"item_name": "Extra Virgin Olive Oil", "quantity": 30.0, "unit": "ml"},
            {"item_name": "Garlic Cloves", "quantity": 10.0, "unit": "grams"}
        ]
    },
    {
        "title": "Crispy Herb Falafel",
        "cooking_time": 30,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Dinner", "Middle Eastern", "Vegan", "Vegetarian", "30-Minute Meals"],
        "image_url": "images/Falafel.png",
        "instructions_json": [
            "Soak dried chickpeas overnight (do not use canned); drain and dry completely.",
            "Pulse chickpeas in a food processor with garlic, onions, coriander, parsley, cumin, and cardamom.",
            "Stir in chickpea flour and baking soda; refrigerate the mixture for 30 minutes.",
            "Scoop and shape the mixture into round balls or patties.",
            "Deep fry in hot vegetable oil for 3-4 minutes until dark golden brown and crispy."
        ],
        "calories": 240,
        "protein": 8.2,
        "carbs": 28.5,
        "fat": 11.0,
        "cost_per_serving": 1.10,
        "ingredients": [
            {"item_name": "Boiled Potatoes", "quantity": 400.0, "unit": "grams"},  # Chickpeas placeholder
            {"item_name": "All-Purpose Flour", "quantity": 30.0, "unit": "grams"},
            {"item_name": "Fresh Cilantro", "quantity": 30.0, "unit": "grams"},
            {"item_name": "Garlic Cloves", "quantity": 15.0, "unit": "grams"},
            {"item_name": "Vegetable Oil", "quantity": 150.0, "unit": "ml"}
        ]
    },
    {
        "title": "Street-Style Chicken Shawarma",
        "cooking_time": 40,
        "servings": 4,
        "difficulty": "medium",
        "category_badges": ["Dinner", "Middle Eastern", "Chicken", "Non-Vegetarian"],
        "image_url": "https://images.unsplash.com/photo-1626777552726-4a6b54c97e46?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Marinate chicken thighs in yogurt, lemon juice, garlic, cumin, paprika, turmeric, and cinnamon for 4 hours.",
            "Grill marinated chicken on a hot skillet until charred and cooked; let rest, then shred.",
            "Prepare garlic sauce (toum) by blending garlic cloves, salt, lemon, and neutral oil.",
            "Spread garlic sauce on warm pita bread, top with shredded chicken and pickles.",
            "Roll tightly in foil, toast on a dry pan for 2 minutes to crisp the bread."
        ],
        "calories": 420,
        "protein": 34.0,
        "carbs": 24.5,
        "fat": 20.0,
        "cost_per_serving": 3.10,
        "ingredients": [
            {"item_name": "Chicken Thighs", "quantity": 700.0, "unit": "grams"},
            {"item_name": "Greek Yogurt", "quantity": 100.0, "unit": "grams"},
            {"item_name": "Garlic Cloves", "quantity": 30.0, "unit": "grams"},
            {"item_name": "Lemon Juice", "quantity": 30.0, "unit": "ml"},
            {"item_name": "All-Purpose Flour", "quantity": 200.0, "unit": "grams"},  # Pita
            {"item_name": "Sesame Oil", "quantity": 15.0, "unit": "ml"}
        ]
    },

    # ─── 16. GLOBAL DIVERSITY: JAPANESE ─────────────────────────────────────
    {
        "title": "Hand-Rolled Sushi Roll",
        "cooking_time": 40,
        "servings": 3,
        "difficulty": "hard",
        "category_badges": ["Lunch", "Japanese", "Seafood", "Non-Vegetarian"],
        "image_url": "https://images.unsplash.com/photo-1611143669185-af224c5e3252?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Wash and cook short-grain sushi rice, then fold in seasoned rice vinegar and cool.",
            "Place a sheet of nori (seaweed) shiny-side down on a bamboo rolling mat.",
            "Spread seasoned sushi rice evenly over nori, leaving a 1-inch border at the top.",
            "Arrange thin strips of raw salmon, ripe avocado, and cucumber across the center.",
            "Roll tightly using bamboo mat, slice into 8 equal pieces using a wet, sharp knife."
        ],
        "calories": 290,
        "protein": 14.5,
        "carbs": 44.0,
        "fat": 6.8,
        "cost_per_serving": 5.20,
        "ingredients": [
            {"item_name": "Basmati Rice", "quantity": 250.0, "unit": "grams"},  # Sushi rice placeholder
            {"item_name": "Salmon Fillets", "quantity": 150.0, "unit": "grams"},
            {"item_name": "Ripe Avocado", "quantity": 1.0, "unit": "pieces"},
            {"item_name": "English Cucumber", "quantity": 0.5, "unit": "pieces"},
            {"item_name": "White Vinegar", "quantity": 20.0, "unit": "ml"}
        ]
    },
    {
        "title": "Gourmet Chicken Shoyu Ramen",
        "cooking_time": 60,
        "servings": 3,
        "difficulty": "hard",
        "category_badges": ["Dinner", "Japanese", "Chicken", "Non-Vegetarian"],
        "image_url": "https://images.unsplash.com/photo-1569718212165-3a8278d5f624?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Simmer chicken bones, garlic, ginger, and green onions for 4 hours to make clear chicken broth.",
            "Boil ramen noodles until just cooked; drain completely.",
            "For Shoyu tare, simmer soy sauce, dashi stock, mirin, and sake for 10 minutes.",
            "Ladle Shoyu tare and boiling chicken broth into serving bowls; add cooked ramen noodles.",
            "Top with sliced roasted chicken breast, a soft-boiled marinated egg, nori sheet, and scallions."
        ],
        "calories": 480,
        "protein": 32.5,
        "carbs": 58.0,
        "fat": 13.0,
        "cost_per_serving": 4.90,
        "ingredients": [
            {"item_name": "Egg Noodles", "quantity": 250.0, "unit": "grams"},
            {"item_name": "Chicken Breast", "quantity": 300.0, "unit": "grams"},
            {"item_name": "Soy Sauce", "quantity": 50.0, "unit": "ml"},
            {"item_name": "Fresh Eggs", "quantity": 2.0, "unit": "pieces"},
            {"item_name": "Ginger", "quantity": 15.0, "unit": "grams"},
            {"item_name": "Scallions (Spring Onions)", "quantity": 30.0, "unit": "grams"}
        ]
    },
    {
        "title": "Teriyaki Salmon",
        "cooking_time": 25,
        "servings": 2,
        "difficulty": "easy",
        "category_badges": ["Dinner", "Japanese", "Fish", "Non-Vegetarian", "30-Minute Meals"],
        "image_url": "https://images.unsplash.com/photo-1519708227418-c8fd9a32b7a2?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Whisk soy sauce, sake, mirin, brown sugar, and ginger paste in a small pan, simmer until syrupy.",
            "Season salmon fillets, sear in a hot skillet with oil skin-side down until crispy.",
            "Flip salmon and pour the teriyaki glaze directly into the hot pan.",
            "Baste salmon fillets constantly until the glaze reduces and coats the fish in a glossy sheen.",
            "Serve hot over steamed rice, sprinkled with toasted sesame seeds."
        ],
        "calories": 380,
        "protein": 34.0,
        "carbs": 16.0,
        "fat": 20.0,
        "cost_per_serving": 7.80,
        "ingredients": [
            {"item_name": "Salmon Fillets", "quantity": 400.0, "unit": "grams"},
            {"item_name": "Soy Sauce", "quantity": 45.0, "unit": "ml"},
            {"item_name": "Ginger Paste", "quantity": 10.0, "unit": "grams"},
            {"item_name": "Sesame Seeds", "quantity": 5.0, "unit": "grams"},
            {"item_name": "Sugar", "quantity": 15.0, "unit": "grams"},
            {"item_name": "Vegetable Oil", "quantity": 15.0, "unit": "ml"}
        ]
    },

    # ─── 17. GLOBAL DIVERSITY: THAI ─────────────────────────────────────────
    {
        "title": "Thai Chicken Green Curry",
        "cooking_time": 30,
        "servings": 4,
        "difficulty": "easy",
        "category_badges": ["Dinner", "Thai", "Chicken", "Non-Vegetarian", "30-Minute Meals"],
        "image_url": "https://images.unsplash.com/photo-1455619452474-d2be8b1e70cd?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Fry green curry paste in coconut oil over medium-high heat until fragrant.",
            "Pour in thick coconut milk, whisking to combine, and bring to a simmer.",
            "Add chicken breast strips, bamboo shoots, and green bell peppers.",
            "Simmer for 15 minutes until chicken is tender; stir in fish sauce and sugar.",
            "Tear fresh Thai basil leaves and toss in just before serving with hot jasmine rice."
        ],
        "calories": 370,
        "protein": 28.0,
        "carbs": 12.0,
        "fat": 24.5,
        "cost_per_serving": 3.80,
        "ingredients": [
            {"item_name": "Chicken Breast", "quantity": 600.0, "unit": "grams"},
            {"item_name": "Bamboo Shoots", "quantity": 100.0, "unit": "grams"},
            {"item_name": "Coconut Milk", "quantity": 400.0, "unit": "ml"},
            {"item_name": "Green Bell Peppers", "quantity": 1.0, "unit": "pieces"},
            {"item_name": "Soy Sauce", "quantity": 15.0, "unit": "ml"},  # Fish sauce replacement
            {"item_name": "Sugar", "quantity": 10.0, "unit": "grams"}
        ]
    },
    {
        "title": "Traditional Pad Thai",
        "cooking_time": 25,
        "servings": 3,
        "difficulty": "medium",
        "category_badges": ["Lunch", "Thai", "Seafood", "Non-Vegetarian", "30-Minute Meals"],
        "image_url": "https://images.unsplash.com/photo-1626804475315-9644b37a2fe4?auto=format&fit=crop&q=80&w=600",
        "instructions_json": [
            "Soak flat rice noodles in warm water for 45 minutes until soft; drain.",
            "Simmer tamarind paste, soy sauce, and palm sugar in a pan to make Pad Thai sauce.",
            "Heat oil in a wok, stir-fry garlic, green onions, and fresh prawns.",
            "Push ingredients aside, crack eggs into wok, scramble, then toss with noodles and sauce.",
            "Stir-fry rapidly on high heat, add roasted peanuts and fresh bean sprouts, and serve with lime."
        ],
        "calories": 480,
        "protein": 21.5,
        "carbs": 68.0,
        "fat": 14.0,
        "cost_per_serving": 4.20,
        "ingredients": [
            {"item_name": "Egg Noodles", "quantity": 250.0, "unit": "grams"},  # Rice noodles placeholder
            {"item_name": "Prawns", "quantity": 300.0, "unit": "grams"},
            {"item_name": "Fresh Eggs", "quantity": 2.0, "unit": "pieces"},
            {"item_name": "Tamarind Paste", "quantity": 40.0, "unit": "grams"},
            {"item_name": "Sugar", "quantity": 25.0, "unit": "grams"},
            {"item_name": "Soy Sauce", "quantity": 20.0, "unit": "ml"},
            {"item_name": "Cashews", "quantity": 30.0, "unit": "grams"}  # Peanuts placeholder
        ]
    },
    {
        "title": "Fiery Tom Yum Soup",
        "cooking_time": 20,
        "servings": 3,
        "difficulty": "easy",
        "category_badges": ["Dinner", "Thai", "Seafood", "Non-Vegetarian", "30-Minute Meals"],
        "image_url": "images/Tom Yum.png",
        "instructions_json": [
            "Bring chicken stock to a boil with bruised lemongrass, galangal, and kaffir lime leaves.",
            "Add fresh prawns, sliced mushrooms, and crushed bird's eye chilies.",
            "Simmer on medium heat for 6 minutes until prawns are cooked.",
            "Stir in fish sauce, chili jam, and fresh lime juice.",
            "Turn off heat, garnish with fresh cilantro leaves, and serve steaming hot."
        ],
        "calories": 160,
        "protein": 18.0,
        "carbs": 8.0,
        "fat": 4.5,
        "cost_per_serving": 4.60,
        "ingredients": [
            {"item_name": "Prawns", "quantity": 400.0, "unit": "grams"},
            {"item_name": "Chicken Stock", "quantity": 800.0, "unit": "ml"},
            {"item_name": "Cremini Mushrooms", "quantity": 150.0, "unit": "grams"},
            {"item_name": "Lemon Juice", "quantity": 30.0, "unit": "ml"},
            {"item_name": "Soy Sauce", "quantity": 15.0, "unit": "ml"},
            {"item_name": "Red Chilies", "quantity": 5.0, "unit": "pieces"}
        ]
    }
]
