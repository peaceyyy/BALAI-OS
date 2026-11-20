---
name: photograph
description: Automated UI photoshoot and screen traversal for web and mobile apps. Prepares apps for agent navigation, adapts viewports for desktop web or framed mobile, traverses all key screens/states, and captures high-res portfolio mockups into docs/screenshots/.
---

# Photograph — Automated UI Photoshoot & Mockup Traversal

> **Role**: Visual Verification, UI Showcase, Portfolio Mockup Capture  
> **Persona**: **Sparks (Designer)**  
> **Slash Command**: `/photograph`  
> **Canonical Output**: `docs/screenshots/`

---

## 🎯 Purpose & Philosophy

A portfolio or documentation showcase requires more than static code—it needs high-fidelity visual evidence of real, interactive UI states.

The **Photograph** workflow automates the end-to-end process of:
1. **Detecting the App Archetype** (Responsive Web App, SaaS Dashboard, Marketing Landing Page, or Mobile App).
2. **Preparing the Viewport & Navigation** (Natural desktop viewports, responsive multi-device matrices, or centered mobile frames).
3. **Traversing the Route Tree** (Direct URL routes, navigation stacks, interactive modals, tabs, and filter states).
4. **Capturing & Packaging** sequentially indexed, device-scaled mockups and full-page scrolls ready for portfolio showcases, case studies, and READMEs.

---

## 🛠️ When to Use This Skill

- User runs `/photograph`.
- User asks for "screenshots of the app", "mockups for my portfolio", "responsive web captures", or "capture all screens".
- Preparing marketing collateral, README media, design portfolios, or design handoff artifacts.
- Visual regression checks across responsive breakpoints (Desktop, Tablet, Mobile).

---

## 🧭 The 4-Phase Protocol

```
Phase 1: Archetype & Preflight  -->  Phase 2: Route & State Map  -->  Phase 3: Traversal & Shoot  -->  Phase 4: Packaging
(Detect Web vs Mobile frame)        (Next.js, React Router, Stack)   (Multi-viewport, Playwright)      (docs/screenshots/ & gallery)
```

---

### Phase 1: Archetype & Viewport Preflight

Before capturing, determine whether the application is a **Desktop/Responsive Web App** or a **Mobile App running on Web**:

#### 1. App Archetype Detection

| Archetype | Indicators | Viewport Strategy | Framing Strategy |
| :--- | :--- | :--- | :--- |
| **A. Mobile-First / Native Port** | Expo Web, React Native Web, Capacitor, mobile navigation stacks (`@react-navigation`) | Fixed mobile aspect ratio (`390x844` or `412x915`) | **Framed**: Render inside centered mobile device chassis with dark backdrop (`MobileFrame`). |
| **B. SaaS / Dashboard Web App** | Next.js, Vite React, Vue, Svelte, Tailwind, dashboard sidebars, data tables | Desktop primary (`1440x900` or `1920x1080`) + Mobile (`390x844`) | **Native Edge-to-Edge**: No phone bezel. Renders naturally in full desktop browser viewport. |
| **C. Marketing / Landing Page** | Public marketing site, hero sections, feature grids, pricing tables | Desktop (`1440x900`) + Full-Page Scroll (`fullPage: true`) + Mobile | **Dual Capture**: Viewport hero shot + full vertical page scroll. |

#### 2. Dev Server Preflight
- Identify target local port (`http://localhost:3000`, `5173`, `8080`, `8081`).
- If inactive, prompt the user to start the development server.

#### 3. Viewport Configuration Matrix (The Responsive Trinity)
For web applications, capture at least the **Desktop** and **Mobile Responsive** viewports to demonstrate responsiveness:

```json
// Desktop (Standard Laptop / Web View)
{ "width": 1440, "height": 900 }

// Tablet (Optional iPad Breakpoint)
{ "width": 834, "height": 1194 }

// Mobile Viewport (Direct Responsive Test)
{ "width": 390, "height": 844 }
```

---

### Phase 2: Route & State Discovery

Map all screens and states based on the project's routing architecture:

#### A. Web Applications (File-System & Client Routers)
- **Next.js (App Router)**: Inspect `app/**/page.tsx` -> direct URL paths (`/`, `/dashboard`, `/analytics`, `/settings`, `/pricing`).
- **Next.js (Pages Router)**: Inspect `pages/**/*.tsx`.
- **Vite / React Router / TanStack Router**: Inspect `<Route path="..." element="...">` or route tree definitions.
- **Vue / Nuxt / SvelteKit**: Inspect `src/routes/` or `pages/`.

> [!TIP]
> **Direct URL Traversal**: Unlike mobile stacks that require simulated clicks, web applications can be directly navigated via URL:
> `await page.goto('http://localhost:3000/dashboard')`

#### B. Mobile Applications (React Navigation / Expo)
- Parse `AppNavigator.tsx` or `app/(tabs)/` route trees.
- If deep screens are locked behind state or auth, use `initialRouteName` temporary bypass or dev navigation refs.

#### C. Interactive State Catalog
For each page, identify sub-states to showcase:
- **Default / Loaded State**: Clean view with pre-seeded data.
- **Interactive Micro-states**: Opened dropdowns, active search filters, filter modal popovers, expanded accordion items.
- **Theme Variations**: Light mode vs. Dark mode (if the app supports theme switching).
- **Transactional / Feedback States**: Success banners, form validations, locked/in-progress badges.

---

### Phase 3: Automated Traversal & Photoshoot

Use browser automation tools (`playwright` or `chrome-devtools-mcp`) to walk through the app.

#### 1. Setting Viewports
```json
// Tool: playwright -> browser_resize
{ "width": 1440, "height": 900 }
```

#### 2. Waiting for Asset Readiness
- Wait for web fonts, icons (`@expo/vector-icons`, Lucide, FontAwesome), and hero images to settle.
- Ensure loading spinners and hydration flashes have completed.

#### 3. Capture Protocol & Settings
- **Resolution Scale**: Always use `scale: "device"` for crisp retina/high-DPI images.
- **Landing Pages**: Use `fullPage: true` to capture the entire vertical scroll for marketing pages.
- **Directory**: Output sequentially into canonical `docs/screenshots/`.
- **Naming Convention**:
  - Web Apps: `[00-index]-[route]-[viewport]-[optional-state].png`
    - `01-landing-desktop.png`
    - `01-landing-fullpage.png`
    - `01-landing-mobile.png`
    - `02-dashboard-desktop.png`
    - `02-dashboard-dark.png`
    - `03-analytics-filters.png`
    - `04-settings-profile.png`
  - Mobile Apps: `[00-index]-[slug].png`
    - `01-home-feed.png`
    - `02-current-quest-expanded.png`
    - `03-filter-popover.png`

#### 4. Interaction Simulation (Playwright Snippets)

**Toggle Dark Mode or Themes**:
```javascript
() => {
  const themeBtn = document.querySelector('[data-theme-toggle]') || 
    [...document.querySelectorAll('button')].find(b => b.textContent?.includes('Theme') || b.querySelector('svg'));
  themeBtn?.click();
}
```

**Full-Page Scroll Capture**:
```json
// Tool: playwright -> browser_take_screenshot
{
  "filename": "docs/screenshots/01-landing-fullpage.png",
  "fullPage": true,
  "scale": "device"
}
```

**Click Coordinates**:
```javascript
() => {
  const el = document.elementFromPoint(x, y);
  if (el) {
    el.dispatchEvent(new MouseEvent('pointerdown', { bubbles: true }));
    el.dispatchEvent(new MouseEvent('pointerup', { bubbles: true }));
    el.dispatchEvent(new MouseEvent('click', { bubbles: true }));
  }
}
```

---

### Phase 4: Packaging & Portfolio Handoff

Once all shots are taken:

1. **Restore Navigation / State**: Revert any temporary router adjustments or test seed data.
2. **Generate Gallery Catalog**: Create or update `docs/screenshots/README.md` cataloging each screenshot with:
   - Image filename and clickable link (`file:///...`).
   - Route path / component name.
   - Viewport (`Desktop 1440px`, `Mobile 390px`, `Full-page`).
   - Key UI patterns highlighted (e.g., Responsive navbar, data table, modal popover).
   - Portfolio placement recommendation (e.g., Hero image, Feature grid, Case study carousel).
3. **Provide Operator Commands**: Present clear PowerShell/Terminal commands for the human operator to view the folder in Explorer or copy files to `assets/screenshots/`.
