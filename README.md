# 🍳 RuSank Labs: Intelligent Recipe Discovery & Pantry Management Platform

### Main Dashboard & Pantry Search
![Dashboard](docs/dashboard.png)

An enterprise-grade, 100% data-driven full-stack web application designed for high-performance meal discovery, relational inventory matching, and real-time culinary AI context processing. Built with a minimalist, high-contrast structural aesthetic following modern application design system tokens.

---

## 🎨 Design System Blueprint

The user interface adheres to a precise, intentional visual style guide to provide clean readability, screen-adaptive layout grids, and low-fatigue user experiences across all target viewports.

### 🌓 Multi-Theme Color Tokens Matrix
| Token Element | Light Mode Attributes | True AMOLED Dark Mode | Application Layer |
| :--- | :--- | :--- | :--- |
| **Primary Accent** | `#FF6B00` | `#FF6B00` | Interactive Buttons, Active Navigation Badges, Timers |
| **Secondary Anchor**| `#000000` | `#000000` | Dark Boundaries, High-Contrast Highlighting Blocks |
| **Canvas Canvas** | `#FFFFFF` | `#000000` (Pure Ink Black) | Primary Root Document Layout Base Wrap Background |
| **Text Primary** | `#111111` | `#F8FAFC` (Ice White) | Dominant Header Grid Titles, Functional Button Text |
| **Text Secondary** | `#666666` | `#94A3B8` (Silver-Grey) | Informational Sub-labels, Ingredient Unit Metrics |
| **Structural Borders**| `#E2E8F0` | `#222222` (Obsidian Dark)| Card Outlines, Input Row Fences, Separator Tracks |

### 🧱 Component Geometry Standards
- **Interface Corner Radius:** Generous 16px soft roundness (`rounded-2xl`) on all primary product card grids, sliding drawers, and center-adaptive popup modal elements.
- **Action Targets:** Fully pill-shaped (`rounded-full`) focus button assets with a minimum tactile surface region mapping to 44x44 pixels for seamless touch mechanics across tablets and mobile interfaces.
- **Motion Frame Performance:** Hardware-accelerated transitions (`transition-all duration-300 ease-out`) configured globally to guarantee fluid 60fps interaction responses.

---

### SousAI Culinary Assistant
![SousAI](docs/sousai.png)

## 🧠 System Functional Architecture

![System Architecture Map](frontend/images/architecture_map.png)

### ⚙️ Deep Feature Modules Implementation
1. **Dynamic Active Navigation States:** Category filtration tags (**Breakfast, Lunch, Dinner, Snacks, Dessert**) utilize reactive state checking. Selecting a path wraps the button inside a solid Vibrant Orange badge with a soft glowing ambient drop-shadow, keeping navigation paths instantly clear.
2. **Fractional Set Search Engine:** Backend search routers calculate intersecting matrix arrays. Exact matches display first, followed by fractional balances displaying precisely calculated missing item offsets.
3. **Smart Sliding Shopping List Drawer:** Automatically aggregates missing culinary checklist parts into a side container. Features zero-light black containers and an obsidian "Add item manually..." field tool layout.
4. **Context-Aware Gemini AI Integration:** When triggering the interactive chatbot from an open recipe page, the frontend automatically bundles the recipe JSON metadata blueprint (precise ingredients, volumes, and instruction arrays) into the background prompt payload. This allows the AI model to maintain contextual awareness of the active dish even while the backdrop UI layout remains blurred.
5. **Native CSS Print Media Engine:** Implements specialized print-layout rules that isolate and reformat only the primary recipe steps, systematically hiding nav bars, floating panels, backdrop filters, and chatbot frames during hard-copy output execution.

---

## 🚀 Local Installation & Deployment Guide

Follow these quick operational procedures to launch the full-stack system inside your local terminal execution layer:

### 1. Configure System Environment Credentials
Before booting the background microservice network, export your active Gemini API key token inside your development console terminal session:
```bash
export GEMINI_API_KEY="your_secure_gemini_api_key_here"
```

### 2. Boot Up the Application Stack
Execute the orchestration bash script to instantly install local dependencies, build the virtual environment, compile the database, and spin up the live backend server socket:
```bash
chmod +x run_local.sh
./run_local.sh
```

---

## 📸 Application Screenshots

### Breakfast Navigation
![Breakfast Category](docs/breakfast.png)

### Lunch Navigation
![Lunch Category](docs/lunch.png)

### Dinner Navigation
![Dinner Category](docs/dinner.png)

### Snacks Navigation
![Snacks Category](docs/snack.png)

### Dessert Navigation
![Dessert Category](docs/dessert.png)
