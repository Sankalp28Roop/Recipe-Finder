/**
 * app.js — RuSank Labs SPA Engine
 * =================================
 * Responsibilities
 *   1. API client  — fetch() wrappers with automatic JWT injection,
 *                    401 interception, and unified error normalisation.
 *   2. Alpine stores — auth · router · search · recipe · ui · shopping · chatbot
 *   3. Virtual router — history.pushState + popstate-based client routing.
 *   4. Utility helpers — exposed on window so Alpine templates can call them.
 *   5. Bootstrap — router init wired to alpine:initialized event.
 *
 * Load order: app.js (this file) → Alpine.js (deferred)
 *   Stores are registered inside the 'alpine:init' event so they are available
 *   before Alpine scans the DOM and binds directives.
 */
'use strict';

/* ═══════════════════════════════════════════════════════════════════
   § 1  API Client
   ═══════════════════════════════════════════════════════════════════ */
const API = {
  BASE: `http://${window.location.hostname}:8000`,

  /** Return headers object, injecting Bearer token when stored. */
  _headers(isJson = true) {
    const h = {};
    if (isJson) h['Content-Type'] = 'application/json';
    const token = localStorage.getItem('rusank_jwt');
    if (token) h['Authorization'] = `Bearer ${token}`;
    return h;
  },

  /**
   * Normalise a Response into data or throw a structured error.
   * 401 → auto-logout and re-throw (auth store clears credentials).
   */
  async _parse(res) {
    if (res.status === 401) {
      try { Alpine.store('auth').logout(true); } catch (_) {}
      throw { status: 401, message: 'Session expired. Please sign in again.' };
    }
    let data = {};
    try { data = await res.json(); } catch (_) {}
    if (!res.ok) {
      throw {
        status: res.status,
        message: (Array.isArray(data.detail)
          ? data.detail.map(d => d.msg).join('; ')
          : data.detail) || `HTTP ${res.status}`,
      };
    }
    return data;
  },

  async get(path) {
    const res = await fetch(`${this.BASE}${path}`, { headers: this._headers() });
    return this._parse(res);
  },

  async post(path, body) {
    const res = await fetch(`${this.BASE}${path}`, {
      method: 'POST',
      headers: this._headers(),
      body: JSON.stringify(body),
    });
    return this._parse(res);
  },

  /** POST with FormData (OAuth2 login form). */
  async postForm(path, formData) {
    const h = {};
    const token = localStorage.getItem('rusank_jwt');
    if (token) h['Authorization'] = `Bearer ${token}`;
    const res = await fetch(`${this.BASE}${path}`, {
      method: 'POST', headers: h, body: formData,
    });
    return this._parse(res);
  },
};

/* ═══════════════════════════════════════════════════════════════════
   § 2  Virtual Router
   ═══════════════════════════════════════════════════════════════════ */
const Router = {
  _routes: [
    { re: /^\/$|^\/home$/,         view: 'home'   },
    { re: /^\/search$/,            view: 'search' },
    { re: /^\/recipe\/(\d+)$/,     view: 'modal',  param: 'id' },
    { re: /^\/dashboard$/,         view: 'dashboard' },
    { re: /^\/profile$/,           view: 'profile' },
  ],

  resolve(path) {
    const rs = Alpine.store('router');
    for (const route of this._routes) {
      const m = path.match(route.re);
      if (m) {
        rs.view   = route.view;
        rs.params = route.param ? { [route.param]: m[1] } : {};
        if (route.view === 'modal') {
          const currentDetail = Alpine.store('recipe').detail;
          const targetId = parseInt(m[1], 10);
          if (!currentDetail || currentDetail.id !== targetId) {
            Alpine.store('recipe').open(targetId);
          }
        }
        return;
      }
    }
    // Unmatched → home
    rs.view   = 'home';
    rs.params = {};
  },

  navigate(path, replace = false) {
    if (replace) history.replaceState({}, '', path);
    else         history.pushState({}, '', path);
    this.resolve(path);
  },

  init() {
    window.addEventListener('popstate', () => this.resolve(location.pathname));
    this.resolve(location.pathname);
  },
};

/* ═══════════════════════════════════════════════════════════════════
   § 3  Alpine Store Definitions (registered on 'alpine:init')
   ═══════════════════════════════════════════════════════════════════ */
document.addEventListener('alpine:init', () => {

  /* ── Theme ───────────────────────────────────────────────────────── */
  Alpine.store('theme', {
    isDark: document.documentElement.classList.contains('dark'),
    toggle() {
      this.isDark = !this.isDark;
      if (this.isDark) {
        document.documentElement.classList.add('dark');
        localStorage.setItem('rusank_theme', 'dark');
      } else {
        document.documentElement.classList.remove('dark');
        localStorage.setItem('rusank_theme', 'light');
      }
    }
  });

  /* ── Auth ────────────────────────────────────────────────────────── */
  Alpine.store('auth', {
    token : localStorage.getItem('rusank_jwt'),
    user  : (() => {
      try { return JSON.parse(localStorage.getItem('rusank_user')); }
      catch { return null; }
    })(),
    error  : null,
    loading: false,

    get isLoggedIn() { return !!this.token; },
    get isAdmin()    { return this.user?.role === 'admin'; },
    get displayName(){ return this.user?.name ?? 'Guest'; },

    async login(email, password) {
      this.loading = true; this.error = null;
      try {
        const fd = new FormData();
        fd.append('username', email);
        fd.append('password', password);
        const data = await API.postForm('/api/auth/login', fd);
        this._persist(data);
        Alpine.store('ui').closeAuth();
        Alpine.store('ui').toast(`Welcome back, ${data.user.name}! 👋`, 'success');
      } catch (e) {
        this.error = e.message || 'Login failed.';
      } finally { this.loading = false; }
    },

    async signup(name, email, password) {
      this.loading = true; this.error = null;
      try {
        const data = await API.post('/api/auth/signup', { name, email, password });
        this._persist(data);
        Alpine.store('ui').closeAuth();
        Alpine.store('ui').toast(`Account created! Welcome, ${data.user.name}! 🎉`, 'success');
      } catch (e) {
        this.error = e.message || 'Signup failed.';
      } finally { this.loading = false; }
    },

    _persist(data) {
      this.token = data.access_token;
      this.user  = data.user;
      localStorage.setItem('rusank_jwt',  data.access_token);
      localStorage.setItem('rusank_user', JSON.stringify(data.user));
      // Load bookmarks on login
      setTimeout(() => Alpine.store('recipe').loadBookmarks(), 100);
    },

    logout(silent = false) {
      this.token = null; this.user = null;
      localStorage.removeItem('rusank_jwt');
      localStorage.removeItem('rusank_user');
      // Clear bookmarks on logout
      Alpine.store('recipe').bookmarks = [];
      Router.navigate('/');
      if (!silent) Alpine.store('ui').toast('You have been signed out.', 'info');
    },
  });

  /* ── Router ──────────────────────────────────────────────────────── */
  Alpine.store('router', {
    view  : 'home',
    params: {},
    go(path) { Router.navigate(path); },
  });

  /* ── Search ──────────────────────────────────────────────────────── */
  Alpine.store('search', {
    chips     : [],
    results   : [],
    loading   : false,
    performed : false,
    scanned   : 0,
    exactCount: 0,
    activeCategory: null,
    filters   : {
      minMatchPct: 0,
      dietary    : [],          // badge names toggled
      maxTime    : null,        // minutes (null = any)
      difficulty : null,        // 'easy'|'medium'|'hard'|null
    },

    addChip(raw) {
      this.activeCategory = null;
      const val = raw.trim().toLowerCase().replace(/,+$/, '');
      if (val && val.length >= 2 && !this.chips.includes(val)) {
        this.chips.push(val);
      }
    },
    removeChip(chip) { this.chips = this.chips.filter(c => c !== chip); },
    clearAll()        { this.chips = []; this.results = []; this.performed = false; this.activeCategory = null; },

    toggleDietary(badge) {
      const i = this.filters.dietary.indexOf(badge);
      if (i === -1) this.filters.dietary.push(badge);
      else          this.filters.dietary.splice(i, 1);
    },
    hasDietary(badge) { return this.filters.dietary.includes(badge); },

    async execute() {
      if (!this.chips.length) {
        Alpine.store('ui').toast('Add at least one ingredient first.', 'warning');
        return;
      }
      this.loading = true; this.results = []; this.performed = false;
      Router.navigate('/search');
      try {
        const data = await API.post('/api/search/', {
          available_ingredients: this.chips,
          min_match_pct: this.filters.minMatchPct,
        });

        let results = data.results || [];

        // Client-side dietary filter (badge intersection)
        if (this.filters.dietary.length) {
          results = results.filter(r =>
            this.filters.dietary.every(d =>
              (r.category_badges || [])
                .map(b => b.toLowerCase())
                .includes(d.toLowerCase())
            )
          );
        }
        // Client-side time filter
        if (this.filters.maxTime) {
          results = results.filter(r => r.cooking_time <= this.filters.maxTime);
        }
        // Client-side difficulty filter
        if (this.filters.difficulty) {
          results = results.filter(r => r.difficulty === this.filters.difficulty);
        }

        this.results    = results;
        this.scanned    = data.total_recipes_scanned || 0;
        this.exactCount = results.filter(r => r.can_cook_now).length;
        this.performed  = true;

        // Populate shopping drawer with aggregated missing ingredients
        Alpine.store('shopping').buildFromResults(results);

      } catch (e) {
        Alpine.store('ui').toast(e.message || 'Search failed.', 'error');
      } finally { this.loading = false; }
    },

    async fetchByCategory(category) {
      this.activeCategory = category;
      this.chips = [];
      this.loading = true; this.results = []; this.performed = false;
      Router.navigate('/search');
      
      try {
        const res = await API.get(`/api/recipes/?category=${encodeURIComponent(category)}&page_size=100`);
        const recipes = res.results || [];
        
        // Map RecipeListItem to RecipeMatchResult structure for UI compatibility
        const mapped = recipes.map(r => ({
          recipe_id: r.id,
          title: r.title,
          cooking_time: r.cooking_time,
          servings: r.servings,
          difficulty: r.difficulty,
          category_badges: r.category_badges || [],
          image_url: r.image_url,
          total_ingredients: r.ingredient_count,
          matched_count: r.ingredient_count, // Since this is category browsing, fake a 100% match
          missing_count: 0,
          match_percentage: 100.0,
          matched_ingredients: [],
          missing_ingredients: [],
          can_cook_now: true, // Hide missing ingredient UI
          all_ingredients: []
        }));

        this.results = mapped;
        this.scanned = res.total || 0;
        this.exactCount = mapped.length;
        this.performed = true;
        
        // Clear shopping list since this isn't an ingredient search
        Alpine.store('shopping').buildFromResults([]);
        
      } catch (e) {
        Alpine.store('ui').toast(e.message || 'Failed to load category.', 'error');
      } finally { this.loading = false; }
    },
  });

  /* ── Recipe detail ───────────────────────────────────────────────── */
  Alpine.store('recipe', {
    detail        : null,
    loading       : false,
    origServings  : 1,
    userServings  : 1,
    checkedSteps  : [],   // set of step indices the user has ticked
    bookmarks     : [],

    get scaleFactor() {
      return this.origServings > 0 ? this.userServings / this.origServings : 1;
    },

    isBookmarked(id) { return this.bookmarks.some(b => b.id === id); },
    async loadBookmarks() {
      if (!Alpine.store('auth').isLoggedIn) return;
      try {
        const data = await API.get('/api/bookmarks/');
        this.bookmarks = data;
      } catch (e) {
        console.error('Failed to load bookmarks', e);
      }
    },
    async toggleBookmark(id) {
      if (!Alpine.store('auth').isLoggedIn) {
        Alpine.store('ui').toast('Please log in to save bookmarks.', 'info');
        return;
      }
      
      const isSaving = !this.isBookmarked(id);
      
      try {
        if (isSaving) {
          await API.post(`/api/bookmarks/${id}`);
          Alpine.store('ui').toast('Bookmarked!', 'success');
        } else {
          await API.delete(`/api/bookmarks/${id}`);
          Alpine.store('ui').toast('Removed bookmark!', 'success');
        }
        await this.loadBookmarks();
      } catch (e) {
        Alpine.store('ui').toast('Failed to update bookmark.', 'error');
      }
    },

    scaleQty(qty) {
      const v = qty * this.scaleFactor;
      return v % 1 === 0 ? v : parseFloat(v.toFixed(2));
    },

    async open(id) {
      this.loading = true;
      this.checkedSteps = [];
      Alpine.store('ui').showModal = true;
      document.body.style.overflow = 'hidden';
      try {
        const data = await API.get(`/api/recipes/${id}`);
        this.detail       = data;
        this.origServings = data.servings || 1;
        this.userServings = data.servings || 1;
        if (location.pathname !== `/recipe/${id}`) {
          Router.navigate(`/recipe/${id}`, false);
        }
      } catch (e) {
        Alpine.store('ui').toast(e.message || 'Could not load recipe.', 'error');
        this.close();
      } finally { this.loading = false; }
    },

    close() {
      Alpine.store('ui').showModal = false;
      document.body.style.overflow = '';
      this.detail = null;
      const prev = Alpine.store('router').view === 'modal' ? '/search' : '/';
      Router.navigate(prev, true);
    },

    adjustServings(delta) {
      this.userServings = Math.max(1, this.userServings + delta);
    },

    toggleStep(i) {
      const idx = this.checkedSteps.indexOf(i);
      if (idx === -1) this.checkedSteps.push(i);
      else            this.checkedSteps.splice(idx, 1);
    },

    isStepDone(i) { return this.checkedSteps.includes(i); },

    print() { window.print(); },

    async askSubstitution(ingredientName) {
      if (!Alpine.store('auth').isLoggedIn) {
        Alpine.store('ui').openAuth('login');
        return;
      }
      Alpine.store('chatbot').isOpen = true;
      await Alpine.store('chatbot').sendMessage(
        `What can I substitute for "${ingredientName}" in this recipe?`
      );
    },
  });

  /* ── UI (modals, toasts, auth panel) ─────────────────────────────── */
  Alpine.store('ui', {
    showModal      : false,
    showDrawer     : false,
    showChatbot    : false,
    showAuthModal  : false,
    authMode       : 'login',   // 'login' | 'signup'
    toasts         : [],
    mobileMenuOpen : false,     // category sidebar on mobile
    filterSheetOpen: false,     // filter bottom sheet on mobile

    openAuth(mode = 'login') {
      this.authMode     = mode;
      this.showAuthModal = true;
      Alpine.store('auth').error = null;
    },
    closeAuth() { this.showAuthModal = false; },

    openDrawer()  { this.showDrawer = true;  document.body.style.overflow = 'hidden'; },
    closeDrawer() { this.showDrawer = false; document.body.style.overflow = '';       },

    openMobileMenu()  { this.mobileMenuOpen = true;  document.body.style.overflow = 'hidden'; },
    closeMobileMenu() { this.mobileMenuOpen = false; document.body.style.overflow = '';       },

    openFilterSheet()  { this.filterSheetOpen = true;  document.body.style.overflow = 'hidden'; },
    closeFilterSheet() { this.filterSheetOpen = false; document.body.style.overflow = '';       },

    toggleChatbot() { this.showChatbot = !this.showChatbot; },

    toast(message, type = 'info', ms = 4000) {
      const id = Date.now() + Math.random();
      this.toasts.push({ id, message, type });
      setTimeout(() => this.toasts = this.toasts.filter(t => t.id !== id), ms);
    },
  });

  /* ── Shopping list (missing ingredients drawer) ───────────────────── */
  Alpine.store('shopping', {
    items: [],

    buildFromResults(results) {
      const seen = new Set();
      const fresh = [];
      for (const recipe of results) {
        for (const name of (recipe.missing_ingredients || [])) {
          const key = name.toLowerCase();
          if (!seen.has(key)) {
            seen.add(key);
            // Preserve checked state if item already exists
            const existing = this.items.find(i => i.name.toLowerCase() === key);
            fresh.push({ name, checked: existing?.checked ?? false, from: recipe.title });
          }
        }
      }
      this.items = fresh;
    },

    toggle(item)      { item.checked = !item.checked; },
    clearChecked()    { this.items = this.items.filter(i => !i.checked); },
    clearAll()        { this.items = []; },
    addManual(name)   {
      const key = name.trim().toLowerCase();
      if (key && !this.items.find(i => i.name.toLowerCase() === key)) {
        this.items.push({ name: name.trim(), checked: false, from: 'Manual' });
      }
    },

    get uncheckedCount() { return this.items.filter(i => !i.checked).length; },
    get totalCount()     { return this.items.length; },
  });

  /* ── Chatbot ─────────────────────────────────────────────────────── */
  Alpine.store('chatbot', {
    messages: [],
    input   : '',
    loading : false,
    isOpen  : false,

    toggle() { this.isOpen = !this.isOpen; },

    async sendMessage(forcedText) {
      const content = (forcedText ?? this.input).trim();
      if (!content) return;
      if (!Alpine.store('auth').isLoggedIn) {
        Alpine.store('ui').openAuth('login');
        Alpine.store('ui').toast('Please sign in to use the AI assistant.', 'info');
        return;
      }
      this.input = '';
      this.messages.push({ role: 'user', content, ts: Date.now() });
      this.loading = true;
      this.isOpen  = true;

      try {
        const payload = this.messages.map(m => ({ role: m.role, content: m.content }));
        const reqBody = { messages: payload };
        
        const recipeDetail = Alpine.store('recipe').detail;
        if (recipeDetail) {
            reqBody.recipe_context = `Recipe: ${recipeDetail.title}
Badges: ${(recipeDetail.category_badges || []).join(', ')}
Ingredients: ${(recipeDetail.ingredients || []).map(i => i.quantity + ' ' + i.unit + ' ' + i.item_name).join(', ')}
Instructions: ${(recipeDetail.instructions_json || []).join(' ')}`;
        }

        const data    = await API.post('/api/ai/chat', reqBody);
        this.messages.push({ role: 'assistant', content: data.reply, ts: Date.now() });
      } catch (e) {
        this.messages.push({
          role: 'assistant',
          content: `⚠️ ${e.message || 'AI service unavailable.'}`,
          ts: Date.now(),
        });
      } finally {
        this.loading = false;
        // Scroll to bottom of message list
        this._scrollBottom();
      }
    },

    _scrollBottom() {
      setTimeout(() => {
        const el = document.getElementById('chat-messages');
        if (el) el.scrollTop = el.scrollHeight;
      }, 50);
    },

    clear() { this.messages = []; },
  });

}); // end alpine:init

/* ═══════════════════════════════════════════════════════════════════
   § 4  Window Utilities (callable in Alpine templates)
   ═══════════════════════════════════════════════════════════════════ */

/**
 * Format cooking time in minutes → "25 min" / "1 h 10 m"
 */
window.fmtTime = function(mins) {
  if (!mins && mins !== 0) return '—';
  if (mins < 60) return `${mins} min`;
  const h = Math.floor(mins / 60), m = mins % 60;
  return m ? `${h} h ${m} m` : `${h} h`;
};

/**
 * CSS class for a match percentage badge.
 */
window.matchClass = function(pct) {
  if (pct >= 100) return 'match-exact';
  if (pct >= 75)  return 'match-high';
  if (pct >= 40)  return 'match-mid';
  return 'match-low';
};

/**
 * CSS class for a difficulty badge.
 */
window.diffClass = function(d) {
  if (!d) return '';
  return { easy: 'diff-easy', medium: 'diff-medium', hard: 'diff-hard' }[d.toLowerCase()] || '';
};

/**
 * A food emoji picked by (id % 5) to decorate recipe image placeholders.
 */
window.recipeEmoji = function(r) {
  const badges = (r.category_badges || []).map(b => b.toLowerCase()).join(' ');
  if (badges.includes('breakfast'))  return '🍳';
  if (badges.includes('snacks')) return '🍿';
  if (badges.includes('dessert') || badges.includes('sweet')) return '🍰';
  if (badges.includes('italian') || badges.includes('pasta')) return '🍝';
  if (badges.includes('salad') || badges.includes('vegan'))   return '🥗';
  if (badges.includes('soup'))    return '🍲';
  if (badges.includes('chicken')) return '🍗';
  if (badges.includes('pizza'))   return '🍕';
  if (badges.includes('burger'))  return '🍔';
  if (badges.includes('sushi') || badges.includes('japanese')) return '🍣';
  if (badges.includes('bread') || badges.includes('bakery'))  return '🍞';
  const pool = ['🍽️','🥘','🫕','🥩','🌮','🌯','🥪'];
  return pool[(r.id || 0) % pool.length];
};

/**
 * Image-placeholder gradient class (cycles through 5 variants).
 */
window.imgPhClass = function(id) { return `img-ph-${(id || 0) % 5}`; };

/**
 * Capitalise a difficulty label for display.
 */
window.capFirst = function(s) {
  if (!s) return '';
  return s.charAt(0).toUpperCase() + s.slice(1);
};

/* ═══════════════════════════════════════════════════════════════════
   § 5  Bootstrap
   ═══════════════════════════════════════════════════════════════════ */
document.addEventListener('alpine:initialized', () => {
  Router.init();
  Alpine.store('recipe').loadBookmarks();
});
