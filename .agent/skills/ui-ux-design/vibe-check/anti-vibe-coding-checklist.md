# Anti-Vibe Coding Checklist

> **Purpose:** Comprehensive reference for identifying and avoiding common vibe coding pitfalls in UI/UX design and development.

---

## Executive Summary

"Vibe coding" enables rapid prototyping and creative freedom, but often introduces predictable anti-patterns. This checklist synthesizes research from multiple sources to help you maintain quality while preserving creative flow.

**Use this when:**

- Building new UI components or features
- Reviewing existing interfaces for quality
- Onboarding new team members to design standards
- Conducting design/code reviews

---

## Quick Reference Checklist

### Technical Foundation

- [ ] Using established libraries instead of reinventing the wheel

### Design Consistency

- [ ] Design system or style guide exists and is followed
- [ ] Visual rules are locked (spacing, colors, typography, components)
- [ ] Design created before code implementation
- [ ] All UI states considered (empty, error, loading, success)
- [ ] Consistent component behavior across the application

### User Experience

- [ ] User research conducted (not designing on assumptions)
- [ ] Clear visual hierarchy guides user attention
- [ ] Interface is not cluttered or overwhelming
- [ ] Onboarding is engaging and customizable
- [ ] Interactive feedback provided for all user actions
- [ ] Accessible to users with disabilities (WCAG compliance)
- [ ] Responsive across all device sizes
- [ ] Performance is optimized (fast loading times)

### Content & Launch Hygiene

- [ ] Copy states what the product does, not what it aspires to
- [ ] Testimonials, logos, and stats are real and attributable
- [ ] Every link, button, and social icon goes somewhere real
- [ ] Every interactive component actually works (tabs, accordions, carousels, modals, theme toggle)
- [ ] Page title, meta description, OG image, and favicon are set per route

### Code Vibe & Maintainability

- [ ] Variable names are human-readable (no `data`, `obj`, `item`)
- [ ] Comments explain "why", not "what" (no robotic redundancy)
- [ ] Code has vertical breathing room (logical paragraphs)
- [ ] No premature optimization ("clever" code)
- [ ] Respects existing file context/style
- [ ] No stubs, pseudocode, or mock data left in paths that read as complete

---

## Part 1: Technical Anti-Patterns

### 1.1 Reinventing the Wheel

**The Problem:** Building everything from scratch instead of using libraries.

**Why It Matters:**

- Wastes development time
- Introduces bugs in solved problems
- Harder to maintain custom solutions

**The Fix:**

- **Authentication:** Use NextAuth, Clerk, or Supabase Auth
- **Payments:** Use Stripe, PayPal, or Paddle SDKs
- **API Calls:** Use Axios or native fetch with proper error handling
- **Forms:** Use React Hook Form or Formik
- **UI Components:** Use shadcn/ui, Radix UI, or Material UI

**When to Build Custom:**

- Core differentiating features
- Unique business logic
- Performance-critical components

---

## Part 2: Design Anti-Patterns

### 2.1 Starting with Code Before Design

**The Problem:** Jumping into code without a design blueprint.

**Why It Matters:**

- Results in messy, generic-looking apps
- Harder to maintain visual consistency
- Requires expensive refactoring later

**The Fix:**

1. **Design-first workflow:**
   - Sketch wireframes (Figma, Excalidraw, or paper)
   - Define visual rules (colors, spacing, typography)
   - Create component library
   - Then start coding

2. **Lock down visual rules early:**

   The shape below is the point — a named token per decision, defined before any
   component is written. The *values* are an example, not a recommendation.

   ```css
   /* Example only — values come from the project's authority (see note below) */
   :root {
     --color-primary: #3b82f6;
     --color-secondary: #8b5cf6; /* Sparks dialect accent — opted in, not a default */
     --spacing-unit: 8px;
     --font-heading: "Inter", sans-serif;
     --font-body: "Inter", sans-serif;
     --radius-sm: 4px;
     --radius-md: 8px;
   }
   ```

   > **Why this does not contradict §2.5.** These values are a legal outcome of
   > the decision hierarchy in
   > [design-governance](../design-governance/SKILL.md) — specifically the
   > opted-in personal dialect in
   > [sparks_design_system.md](../../../personas/sparks_design_system.md), which
   > permits indigo/muted-purple accents and familiar sans faces *when chosen
   > deliberately*. §2.5 flags the same hues when they arrive as an
   > unexamined default, carry the primary brand weight as a gradient, and
   > co-occur with the rest of the template cluster. Declared intent is the
   > difference — record it in the project brief or design system so a later
   > audit can tell the two apart.

3. **Consider all UI states:**
   - Empty state (no data yet)
   - Loading state (fetching data)
   - Error state (something went wrong)
   - Success state (ideal scenario)

---

### 2.2 Inconsistent Design Language

**The Problem:** Every screen looks different - mismatched fonts, colors, spacing, components.

**Why It Matters:**

- Breaks user trust and professionalism
- Increases cognitive load
- Makes app harder to navigate
- Signals lack of attention to detail

**The Fix:**

**Create a Design System:**

```typescript
// components/ui/Button.tsx
const buttonVariants = {
  primary: 'bg-primary text-white hover:bg-primary-dark',
  secondary: 'bg-secondary text-white hover:bg-secondary-dark',
  outline: 'border-2 border-primary text-primary hover:bg-primary hover:text-white'
};

const buttonSizes = {
  sm: 'px-3 py-1.5 text-sm',
  md: 'px-4 py-2 text-base',
  lg: 'px-6 py-3 text-lg'
};

export function Button({ variant = 'primary', size = 'md', children }) {
  return (
    <button className={`${buttonVariants[variant]} ${buttonSizes[size]} rounded-md transition`}>
      {children}
    </button>
  );
}
```

**Consistency Checklist:**

- [ ] All buttons use the same component
- [ ] Spacing follows 8px grid system
- [ ] Colors come from defined palette
- [ ] Typography uses max 2-3 font families
- [ ] Icons are from a single icon set
- [ ] Component behavior is predictable

---

### 2.3 Poor Visual Hierarchy

**The Problem:** All elements demand equal attention, critical features get lost.

**Why It Matters:**

- Users can't quickly scan the interface
- Important actions are missed
- Increases time to complete tasks

**The Fix:**

**Use Size, Color, and Contrast Strategically:**

```tsx
// Primary action stands out
<div className="flex gap-3">
  <Button variant="primary" size="lg">
    Save Changes
  </Button>
  <Button variant="outline" size="md">
    Cancel
  </Button>
  <Button variant="ghost" size="sm">
    Reset
  </Button>
</div>
```

**Hierarchy Principles:**

1. **Size:** Larger = more important
2. **Color:** Vibrant colors for primary actions, muted for secondary
3. **Position:** Top-left gets most attention (F-pattern reading)
4. **Whitespace:** More space around important elements
5. **Typography:** Heading hierarchy (H1 > H2 > H3 > body)

---

### 2.4 Copying Styles Without Intent

**The Problem:** Mimicking popular designs without understanding why they work.

**Why It Matters:**

- Results in generic, soulless interfaces
- Doesn't serve your specific users
- Misses opportunities for differentiation

**The Fix:**

1. **Understand the "why" behind design choices:**
   - Why does Linear use dark mode? (Focus, reduced eye strain for developers)
   - Why does Stripe use lots of whitespace? (Clarity, trust, professionalism)
   - Why does Notion use subtle animations? (Delight, feedback, polish)

2. **Adapt, don't copy:**
   - Identify principles (e.g., "clear hierarchy")
   - Apply to your context (e.g., "our users need quick scanning")
   - Create your own implementation

---

### 2.5 "AI Slop" Aesthetics (The Template Clone)

**The Problem:** Defaulting to omnipresent purple/neon gradients, glowing borders, and generic bento-box layouts just because AI generated them easily.

**Why It Matters:**

- Strips your application of unique brand identity
- Users instantly recognize the "AI template" look, damaging credibility
- Makes the product feel homogeneous and cheap

**Detection Signals** — *flag when 3+ co-occur, not on any single one:*

- Violet/indigo gradient (roughly `#6366f1`–`#8b5cf6`) carrying the primary brand weight
- Three-column feature grid with icons sitting in colored circles
- Centered text in more than ~60% of containers
- One large border-radius (16px+) applied uniformly, with no size hierarchy between cards, inputs, and buttons
- Generic hero copy — "Unlock the power of…", "Your all-in-one solution for…"
- Emoji standing in for iconography
- Decorative floating blobs or gradient orbs with no compositional purpose
- A sparkle motif (✨ or a sparkle glyph) used as the marker for "AI", "new", or "premium" — in hero text, buttons, pricing tiers, and footer alike
- **Radius entropy** — the mirror image of the uniform-radius tell: four or more unrelated radii across one surface (`4px` input, `12px` card, `32px` pill button, square image), with no rule explaining which gets which
- Inverted icon-to-text scale — a 48px+ icon paired with body text small enough to read as a caption, so the decoration outranks the content
- Semi-transparent blurred header where the blur is doing the work a border or contrast step should do, leaving nav text below 4.5:1 over some scroll positions

Any one of these can be a deliberate, correct choice. The tell is the *cluster* — it means the design was accepted as generated rather than authored. Before flagging a palette or type choice, check whether the project has *declared* it (brief, design system, or opted-in dialect); a recorded decision is authorship, not slop.

**The Fix:**

- **Be an Author, not an Editor:** Provide the LLM with a highly opinionated design system upfront (specific color palette, non-standard typography)
- **Ban AI Defaults:** Avoid the standard "dark mode with purple accents" unless it strictly aligns with your defined brand
- **Custom Assets:** Use dedicated SVG icons (e.g., Lucide, Radix) instead of relying on default system emojis

---

## Part 3: UX Anti-Patterns

### 3.1 Designing on Assumptions, Not User Research

**The Problem:** Building features based on what you think users need.

**Why It Matters:**

- Features miss the mark
- Wastes development resources
- Users abandon the product

**The Fix:**

**Conduct User Research:**

1. **User Interviews (5-10 users):**
   - What problems are you trying to solve?
   - How do you currently solve them?
   - What frustrates you about existing solutions?

2. **Surveys (broader audience):**
   - Validate assumptions at scale
   - Prioritize features by demand
   - Identify user segments

3. **Usability Testing:**
   - Watch users interact with prototypes
   - Identify friction points
   - Iterate based on observations

**Continuous Feedback Loop:**

- In-app feedback widgets
- Analytics to track behavior
- Regular user interviews
- A/B testing for major changes

---

### 3.2 Poor or Non-Existent Onboarding

**The Problem:** Assuming users will figure it out, or forcing everyone through the same rigid flow.

**Why It Matters:**

- High churn in first session
- Users never see product value
- First impressions are everything

**The Fix:**

**Modular, Adaptive Onboarding:**

```tsx
// Allow users to skip what they know
<Onboarding>
  <Step id="welcome" skippable={false}>
    <WelcomeMessage />
  </Step>
  <Step id="profile-setup" skippable={true}>
    <ProfileForm />
  </Step>
  <Step id="tutorial" skippable={true}>
    <InteractiveTutorial />
  </Step>
</Onboarding>
```

**Best Practices:**

- **Time to First Value:** Get users to their first "win" in < 2 minutes
- **Contextual Tooltips:** Teach features when users need them, not upfront
- **Progress Indicators:** Show how far through onboarding they are
- **Role-Based Flows:** Different onboarding for different user types
- **Empty States:** Guide users on what to do when there's no data yet

---

### 3.3 Lack of Interactive Feedback

**The Problem:** Users don't know if their actions succeeded or failed.

**Why It Matters:**

- Creates uncertainty and frustration
- Users repeat actions unnecessarily
- Breaks trust in the system

**The Fix:**

**Provide Immediate Feedback:**

```tsx
// Button states
<Button
  onClick={handleSave}
  disabled={isSaving}
  className={isSaving ? "opacity-50 cursor-not-allowed" : ""}
>
  {isSaving ? (
    <>
      <Spinner className="mr-2" />
      Saving...
    </>
  ) : (
    "Save Changes"
  )}
</Button>;

// Toast notifications
toast.success("Changes saved successfully!");
toast.error("Failed to save. Please try again.");

// Form validation
<Input
  error={errors.email}
  helperText={errors.email ? "Please enter a valid email" : ""}
/>;
```

**Feedback Types:**

- **Hover states:** Show elements are interactive
- **Loading states:** Indicate processing
- **Success states:** Confirm completion
- **Error states:** Explain what went wrong
- **Disabled states:** Show why action is unavailable

---

### 3.4 Neglecting Accessibility

**The Problem:** Designing only for able-bodied users with perfect vision.

**Why It Matters:**

- Excludes 15-20% of potential users
- Legal compliance issues (WCAG)
- Reduces overall usability for everyone

**The Fix:**

**Accessibility Checklist:**

```tsx
// Semantic HTML
<nav aria-label="Main navigation">
  <ul>
    <li><a href="/dashboard">Dashboard</a></li>
  </ul>
</nav>

// Keyboard navigation
<button
  onClick={handleClick}
  onKeyDown={(e) => e.key === 'Enter' && handleClick()}
  tabIndex={0}
>
  Action
</button>

// Color contrast (minimum 4.5:1 for text)
<p className="text-gray-900 bg-white"> {/* Good contrast */}
  Readable text
</p>

// Alt text for images
<img src="/chart.png" alt="Revenue growth chart showing 25% increase" />

// Form labels
<label htmlFor="email">Email Address</label>
<input id="email" type="email" required />
```

**WCAG Quick Wins:**

- [ ] All interactive elements are keyboard accessible
- [ ] Color is not the only way to convey information
- [ ] Text has sufficient contrast (4.5:1 minimum)
- [ ] Images have descriptive alt text
- [ ] Forms have proper labels
- [ ] Focus indicators are visible
- [ ] Screen reader tested

---

### 3.5 Ignoring Mobile Responsiveness

**The Problem:** Designing only for desktop, or treating mobile as an afterthought.

**Why It Matters:**

- 60%+ of web traffic is mobile
- Poor mobile experience = high bounce rate
- Google penalizes non-responsive sites

**The Fix:**

**Mobile-First Approach:**

```css
/* Start with mobile styles */
.container {
  padding: 1rem;
  font-size: 14px;
}

/* Add desktop enhancements */
@media (min-width: 768px) {
  .container {
    padding: 2rem;
    font-size: 16px;
  }
}

@media (min-width: 1024px) {
  .container {
    padding: 3rem;
    max-width: 1200px;
    margin: 0 auto;
  }
}
```

**Responsive Checklist:**

- [ ] Touch targets are at least 44x44px
- [ ] Text is readable without zooming (16px minimum)
- [ ] Navigation works on small screens (hamburger menu)
- [ ] Forms are easy to fill on mobile
- [ ] Images scale appropriately
- [ ] No horizontal scrolling
- [ ] Tested on real devices (not just browser resize)

---

### 3.6 Hostile "AI-Generated" Interactions (Hovers & Scroll-Jacking)

**The Problem:** Accepting complex, forced animations (like "molasses scrolling") and "dumb hover effects" (menus fading out, non-clickable elements moving like buttons) just because the AI built them for free.

**Why It Matters:**

- **Scroll-jacking** frustrates users and hides content if they scroll too fast
- Hiding core functionality behind hover effects completely breaks mobile usability
- **"Head fakes"** (elements that look clickable but aren't) destroy user trust

**The Fix:**

- **Respect the Scroll:** Never hijack the native browser scroll. Use micro-animations _only_ to reinforce product value, never to show off CSS capabilities
- **The Hover Rule:** Hover effects should _only_ indicate clickability (e.g., subtle glow or 1-shade color shift). Never hide functionality behind hovers
- **Manual QA:** Rigorously test the generated UI to find and remove "head fakes" and confusing layout shifts on hover

---

## Part 4: SaaS-Specific Best Practices

### 4.1 Performance Optimization

**Why It Matters:**

- Every 100ms delay = 1% conversion loss
- Slow apps feel broken
- Google ranks faster sites higher

**The Fix:**

```typescript
// Code splitting
const HeavyComponent = lazy(() => import('./HeavyComponent'));

// Image optimization
<Image
  src="/hero.jpg"
  alt="Hero image"
  width={1200}
  height={600}
  priority // for above-the-fold images
  loading="lazy" // for below-the-fold
/>

// API response caching
export const revalidate = 3600; // Cache for 1 hour

// Database query optimization
const users = await db.user.findMany({
  select: { id: true, name: true }, // Only fetch needed fields
  take: 20, // Pagination
  where: { active: true } // Filter at DB level
});
```

---

## Part 5: Code Vibe & Maintainability (The Human Element)

### 5.1 The "Robotic" Feel

**The Problem:** Code that feels like it was generated by a machine—sterile, redundant, and lacking soul.

**Why It Matters:**

- Harder for humans to intuitively grasp
- Increases cognitive load with noise
- "Generic" variable names hide intent

**The Fix:**

- **Idiomatic Naming:** Use `userProfile` instead of `data`. Use `isValid` instead of `flag`.
- **Delete Redundant Comments:**
  - _Bad:_ `// const i = 0; // Initialize i`
  - _Good:_ `// Reset the retry counter for the new attempt`
- **Vertical Breathing Room:** Group logical steps with blank lines. Don't write 50-line blocks of dense code.

---

### 5.2 Premature Optimization vs. Intuition

**The Problem:** "Clever" one-liners, regex golf, or obscure performance tweaks that save 0.01ms but cost 1 hour of reading time.

**Why It Matters:**

- Maintenance nightmare
- "Clever" often means "Brittle"
- Intuition and flow are more valuable than micro-optimizations

**The Fix:**

- **Dumb Code is Better:** If it takes >10s to understand, rewrite it.
- **Flow > Cycle Count:** Prioritize how the code _reads_ over how fast it _runs_ (unless it's a proven bottleneck).
- **Match the Room:** Don't introduce `async/await` in a file full of `Promises` just because it's newer. Respect the existing patterns.

---

## Part 6: Content, Copy & Launch Hygiene

> The cheapest tells to fix and the ones users hit first. Everything here is
> **verifiable** — a link either resolves or it does not, a tag either exists or
> it does not. Unlike the stylistic signals, report these per instance and state
> them as fact, not judgment.

### 6.1 Aspirational Copy (The Empty Promise)

**The Problem:** Headlines that describe a feeling instead of a product — "Build
your dreams", "Launch faster", "Create without limits", "Where ideas become
reality", "The future of *something*".

**Threshold:** flag the hero and any section header that survives the swap test.

**The test:** substitute a competitor's name, or a product from an unrelated
industry. If the line still reads fine, it says nothing. A real headline breaks
when you swap the subject.

**Why It Matters:**

- The hero is the one block guaranteed to be read; spending it on nothing is the
  most expensive copy mistake available
- Buzzword stacking ("AI-powered platform for modern teams") signals the author
  could not name the value either
- It is the fastest read available on whether a page was authored or generated

**The Fix:**

- One concrete promise: what it does, for whom, and what changes as a result
- Name the mechanism, not the category — "turns X into Y" beats "leverages Z"
- Cut adjective pairs to one; cut hedges entirely
- If the value proposition cannot be written in a sentence, the problem is the
  product definition, not the copy

---

### 6.2 Fabricated Social Proof

**The Problem:** Testimonials, logos, ratings, or usage stats that were invented
to fill a section.

**Threshold:** report every instance. This is a factual and reputational defect,
not a style call.

**What to look for:**

- Generic quotes with nothing product-specific in them — "Helped me so much",
  "A total game changer"
- First name plus initial ("Sarah P."), no role, no company, no link
- Avatars from an AI face generator or a stock set — or the same face reused
  under two names
- Several quotes sharing one sentence rhythm, because one model wrote all of them
- Round, unsourced numbers — "10,000+ happy customers" on a pre-launch site
- Company logos used without permission as implied customers

**Why It Matters:** Fabricated proof is the one item on this list that carries
legal and reputational risk, not just polish. It is also trivially detectable by
a user who clicks once.

**The Fix:**

- Ship with no testimonial section rather than a fake one. An empty slot reads as
  early; a fake one reads as dishonest
- Real quotes carry a full name, role, company, and a link
- Replace unearned proof with something true: a changelog, a live demo, an open
  roadmap, a specific outcome from your own use
- If a section is a design placeholder, mark it visibly as such and make it
  impossible to ship by accident

---

### 6.3 Dead Ends (Links, Buttons & Controls That Do Nothing)

**The Problem:** Interactive elements that exist visually but not functionally.

**Threshold:** report every instance. This is a smoke test with a binary result.

**What to look for:**

| Kind | The tell |
| --- | --- |
| **Placeholder href** | `href="#"`, `href=""`, or `href="javascript:void(0)"` on anything presented as a real link |
| **Platform-root social link** | Icon points at `twitter.com` or `instagram.com` rather than the actual account — or at a 404'd handle |
| **Inert control** | A carousel that does not slide, tabs that do not switch, an accordion that does not open, a modal with no working close, a theme toggle wired to nothing |
| **Orphan CTA** | A button with no handler, or a handler that is an empty function or a lone `console.log` |
| **Missing route** | An internal link to a path that was never created |

**Why It Matters:** A dead control is worse than an absent one — it converts
interest into a failed action. Footer social icons are the most-shipped instance
because they are added as a set and verified as a set, which is to say never.

**The Fix:**

- Enumerate every `href`, `onClick`, and interactive component, then actuate each
  one. No visual inspection substitutes for a click
- Delete the icon rather than pointing it at `#`. An absent platform reads as a
  choice; a dead icon reads as abandonment
- Internal links: check each path resolves against the router
- Any control that is intentionally not-yet-wired must be disabled with a visible
  reason, never left live

---

### 6.4 Missing Launch Metadata

**The Problem:** Shipping without the tags that determine how the page appears
everywhere it is not the page.

**Threshold:** report every missing item, per route.

**Checklist:**

- [ ] `<title>` is route-specific — not "Home", not the framework default, not
      the repo name
- [ ] Meta description exists and is written for a human, not stuffed
- [ ] OG image exists, is the right aspect ratio, and renders legibly at
      thumbnail size
- [ ] `og:title`, `og:description`, `og:url`, and Twitter card tags set
- [ ] Favicon present in the sizes the target platforms request — and not the
      framework's stock icon
- [ ] `lang` attribute set on `<html>`
- [ ] Canonical URL set where duplicates are possible
- [ ] No `noindex` left over from staging on a page meant to be indexed

**Why It Matters:** These are invisible in local development and unavoidable in
production — the first link anyone shares exposes all of them at once. `Home` in
a browser tab, or a blank rectangle in a Slack unfurl, is the most public
possible statement that the project was never launched, only deployed.

**The Fix:** Treat metadata as part of the route definition, not a pre-launch
chore. Any framework worth using supports per-route metadata co-located with the
page; use it, and make a missing OG image a build warning.

---

### 6.5 Copy That Was Never Proofread

**The Problem:** Small text errors in the low-attention regions — footer, legal
line, empty states, error messages.

**Threshold:** report every instance; these are unambiguous.

**What to look for:**

- Mangled boilerplate — "All right reversed", or "All Rights Reserved" with the
  year hardcoded to a past year
- Unfilled template variables shipped literally — "Copyright 2024 YourSiteName",
  "Made by Me", "Created by yourbrand"
- Lorem ipsum, "TODO", or "Lorem" surviving into a live view
- Placeholder contact details — `hello@example.com`, `+1 234 567 890`
- Error and empty states left at framework defaults, or written in stack-trace
  voice

**Why It Matters:** Footer text is where a reader looks to decide whether anyone
is home. It is also the region no one re-reads, which is exactly why an error
there gets read as representative of the whole build.

**The Fix:**

- Derive the year (`new Date().getFullYear()`), never hardcode it
- Grep the built output for `example.com`, `Lorem`, `TODO`, `YourSite`,
  `placeholder`, and the framework's default strings before every release
- Write empty and error states in the same voice as the rest of the product; they
  are the states users hit while already frustrated

---

### Quick Reference: Content & Launch Checklist

- [ ] Hero copy fails the swap test — it could not describe another product
- [ ] No fabricated testimonials, logos, ratings, or usage numbers
- [ ] Every `href` and `onClick` actuated by hand; no `#` links, no inert controls
- [ ] Every interactive component operated once in a browser, at mobile width too
- [ ] Per-route title, description, OG image, and favicon present and legible
- [ ] Built output grepped for placeholder strings and stale years
- [ ] Empty and error states written, not defaulted

---

## Usage Guidelines

### When to Use This Checklist

**During Development:**

- Before starting a new feature (review relevant sections)
- During code reviews (spot-check against checklist)
- When stuck or unsure (reference best practices)

**During Audits:**

- Post-launch quality review
- Before major releases
- When onboarding new team members

**Continuous Improvement:**

- Monthly review of one section
- Update based on new learnings
- Share findings with team

### How to Integrate

1. **Lightweight Awareness** (Optional)
   - Add brief reminder to `designing-ui` skill
   - Don't enforce during creative phase

2. **QA Workflow** (Optional)
   - Create `/vibe-check` command
   - Run after UI implementation
   - Generate actionable reports

---

## 🤖 AI Slop Signals

> These are lightweight structural checks for code that *works* but carries signs of uncurated AI generation. The goal is not to auto-fix — it is to surface patterns that will quietly hurt the project later and hand the decision to you.
>
> **Audit posture**: Flag and explain. Never silently change. Human decides.

### How to run these without drowning in false positives

Every signal below is written as *structure*, not as a keyword match. Read the code and judge the shape; do not grep for a string and report the hit.

Three rules keep this useful:

1. **Threshold over instance.** A single match is noise. Report a signal when it clusters — 3+ occurrences in a file, or 2+ independent indicators pointing the same way. Each signal states its own threshold.
2. **Intent beats pattern.** A deliberate choice that happens to match a pattern is not slop. If the surrounding code shows the author knew what they were doing, don't flag it.
3. **Confidence is part of the finding.** Phantom imports and missing modules are verifiable facts — state them plainly. Stylistic tells are judgment — mark them as such and keep them out of the "Major Vibe Killers" section.

If a check would produce more than ~5 findings of the same signal, report the pattern once with a count instead of enumerating every instance.

---

### Signal 1: Phantom Dependencies

**The question**: Does everything this code references actually exist?

**Threshold**: report every instance. These are verifiable facts, not judgment calls.

**What to look for** — four distinct failures, in increasing order of difficulty to spot:

| Kind | The tell |
| --- | --- |
| **Phantom dependency** | `import` of a package not listed in `package.json` / `requirements.txt` / `pyproject.toml` — or one that resolves only because it's a transitive dep, and would break on a fresh install |
| **Phantom module** | An internal path that was never created — `from .utils.helpers import format_data` where `utils/helpers` doesn't exist on disk |
| **Phantom symbol** | A real module, but the specific function/class/export doesn't exist in it |
| **Signature mismatch** | A real function called with the wrong argument count, order, or types |

**Why it matters**: AI generators confidently hallucinate library names, invent plausible file paths, and call functions that were described but never written. This is a silent time bomb — everything works on your machine until it doesn't. The last two are the dangerous ones: they survive a cursory read because the import line itself looks fine.

**Flag format**:
```
⚠️ Phantom Ref: `[name]` is referenced in [file:line] but [does not exist in <manifest/module/disk>].
   → Install/create it, or remove the reference if it was hallucinated.
   → Your call.
```

---

### Signal 2: Clone Clusters (Copy-Paste Logic)

**The question**: Is the same logic appearing in 3+ places?

**Threshold**: 3+ near-identical blocks. Two is a coincidence; three is a pattern that will diverge.

**What to look for**:
- Near-identical functions or components with only minor variable name differences
- The same conditional logic (e.g., a null check, a date formatter) repeated across files
- Identical CSS class patterns duplicated across multiple component files

**Why it matters**: AI generation loves to be "complete" by duplicating. Each clone is a future bug waiting to diverge. When one gets fixed, the others won't.

**Flag format**:
```
⚠️ Clone Cluster: [logic description] appears ~[N] times in [files].
   → Worth abstracting into a shared util/hook/component if this area will change.
   → Your call — only worth the effort if this logic is likely to evolve.
```

---

### Signal 3: Over-Abstraction (Single-Use Utilities)

**The question**: Does this file or function exist *only* to be called once — or not at all?

**Threshold**: report per-item, but only where the abstraction has no stated reuse plan.

**What to look for**:
- A dedicated `utils/` file for a helper that is imported exactly once
- A wrapper component that adds no logic — just re-renders one child
- An interface or type that is defined and used only in one file
- **Orphan code**: a new file that *nothing* references. Exclude the legitimate cases — tests, entry points, and filesystem-routed files (Next.js `app/**/page.*`, `route.*`, and similar) are referenced by convention, not by import

**Why it matters**: AI generators love to feel "architectural." They create structure for its own sake. Single-use abstractions add file count, cognitive overhead, and import chains — without providing any reuse benefit.

**Flag format**:
```
⚠️ Over-Abstraction: `[function/file name]` is only called in one place ([file]).
   → Is it likely to be reused? If not, inline it to reduce indirection.
   → Your call.
```

---

### Signal 4: Stylometric Predictability ("AI Tell")

**The question**: Does the code read like it was written by the same robot?

**Threshold**: 3+ instances in one file, or a pattern holding across 3+ files. One templated function is not a finding.

#### 4a. Structural tells

- Every function follows the exact same naming pattern (`handleX`, `processX`, `manageX` for everything)
- Every component has an identical structure: props → state → effect → return JSX, with no variation
- Hyper-symmetrical code — every branch returns the same shape, every list has the same length
- Section-divider comments carving one file into labelled zones (`// ===== HELPERS =====`)
- A single file past ~300 lines holding 3+ unrelated responsibilities

#### 4b. Prose tells (comments and docstrings only)

- **Narrative comments** restating the line below them — `// Loop through items` above `items.forEach(...)`. This is the highest-signal tell in the whole section
- Docstrings that open with "This function…" and then restate the signature
- Parameter docs that restate the parameter name ("`userId` — The user ID")
- **Register mismatch**: essay vocabulary in code comments — *delve, robust, leverage, seamlessly, paramount, foster, meticulously, comprehensive, crucial*. Flag at 3+ across a file's comments, or 2+ inside a single comment

> The word list is a starting point, not a ban list. These words are perfectly good English and legitimate in real prose — the signal is *density in comments*, where they almost never appear in human-written code. Never flag them in UI copy, docs, or strings.

#### 4c. Unfinished work — *escalate these*

Unlike 4a and 4b, these are defects, not style. Route them to **Major Vibe Killers**, not the AI Slop Signals section:

- Stub markers left in a delivered path: `raise NotImplementedError`, `pass  # placeholder`, `// implement`, `// TODO: handle this`
- Pseudocode standing in for implementation — `FOREACH` / `ENDFOR` / `ENDIF`, or a comment like `// do something here` where logic belongs
- Hardcoded mock data returned from something presented as real — `return [{ id: 1, name: "John Doe" }]`
- Swallowed errors: empty `catch {}`, bare `except:`, `console.log` used as the error handler, a `return` inside `finally`

**Why it matters**: 4a and 4b signal low curation, not broken code — but they make a codebase feel machine-authored and harder to extend without the AI. 4c is different: it is unfinished work that reads as finished, which is the single most expensive thing an AI agent produces.

**Flag format**:
```
ℹ️ AI Tell: [specific pattern] in [files], ~[N] instances.
   → No immediate action needed. Flag for style review if this area grows.
   → Your call.

🚫 Unfinished: [stub/pseudocode/mock/swallowed error] at [file:line] sits in a path that reads as complete.
   → Implement it or mark it explicitly as unimplemented.
```

---

### Quick Reference: Slop Signal Checklist

- [ ] No phantom references — every import, module, symbol, and call signature resolves
- [ ] No 3+ near-identical logic blocks that should be shared
- [ ] No single-use utility files with no reuse plan, and no orphan files nothing references
- [ ] Code reads like a human wrote it, not a completion engine
- [ ] Comments say *why*, and none of them carry essay vocabulary
- [ ] **No stubs, pseudocode, mock data, or swallowed errors in any path that reads as complete**
- [ ] UI shows fewer than 3 template-clone indicators (see §2.5)

---

### Provenance

The concrete detection criteria in this section and in §2.5 are adapted from two open-source AI-slop detectors, both MIT-licensed:

- [`qinnovates/vibecheck-slop-stopper`](https://github.com/qinnovates/vibecheck-slop-stopper) — the phantom-reference taxonomy, the visual-slop indicator set, and the co-occurrence threshold method
- [`scanaislop/aislop`](https://github.com/scanaislop/aislop) — the narrative-comment tell, the unfinished-work grouping, and the scan → triage → human-decides posture

Neither tool is a dependency here. The rules were harvested as *criteria* and rewritten as structural judgment, because a regex reports a string match while an agent can read intent — and intent is what separates a deliberate choice from slop. Treat the specifics as a starting point that should drift toward whatever this project actually keeps getting wrong.

---