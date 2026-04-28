# Slides Creation Workflow

This is the end-to-end workflow for creating presentation decks on the ardot canvas. Follow the phases in order — do NOT skip phases or reorder steps.

## Table of Contents

- [Mandatory Design Rules](#mandatory-design-rules) — visual quality rules enforced throughout
- [Phase 0: Preparation](#phase-0-preparation) — read references, fetch state, guidelines, style guide
- [Phase 1: Planning](#phase-1-planning) — slide count, outline, canvas grid
- [Phase 2: Canvas Setup](#phase-2-canvas-setup) — locate space, create all slide frames
- [Phase 3: Slide Generation](#phase-3-slide-generation) — per-slide generate → screenshot → layout check → fix
- [Phase 4: Final Review](#phase-4-final-review) — holistic visual pass

---

## Mandatory Design Rules

These rules govern the visual quality of every slide and must be followed throughout all phases. Violating any of them will produce slides that look amateurish on a projector or large screen.

### Rule 1: Large Typography — Fill the Container

Slides are viewed on large screens, often from a distance. Small text is unreadable. Every text element must be sized generously and fill its container space rather than floating in emptiness.

| Text Level | Minimum Size | Recommended Range | Usage |
|------------|-------------|-------------------|-------|
| Slide Title | 56px | 56–80px | Main heading per slide |
| Section Heading | 40px | 40–56px | Sub-sections, card titles |
| Body / Description | 28px | 28–36px | Paragraph text, bullet points |
| Caption / Label | 22px | 22–28px | Axis labels, footnotes, tags |
| Large Data Number | 56px | 56–96px | KPI, statistics, hero numbers |

Enforcement:
- No text node may have `fontSize` below 22px — if content requires finer text, summarize or split across slides instead
- Titles should occupy at least 60% of the horizontal width of the slide
- Body text containers should use `width: "fill_container"` to stretch across available space
- Data/KPI numbers should be the visual anchor of their slide — make them dramatically large (72–96px)
- When in doubt, go bigger — oversized text on slides is always better than undersized

### Rule 2: Unified Visual Style — Rich Backgrounds

Every content slide (excluding cover and closing) must share a cohesive visual language. Pure solid-color backgrounds look flat and unprofessional on presentation screens.

Background treatment requirements:
- **Gradient backgrounds**: Use subtle linear or radial gradients as the base layer for content slides. The gradient should be gentle (e.g., a 5–10% brightness shift across the slide) to add depth without distraction
- **Decorative background layer**: Add at least one subtle decorative pattern on every content slide — dot grids, geometric shapes, soft wave lines, diagonal hash, or concentric circles at very low opacity (0.03–0.08)
- **Consistent palette**: All slides must pull from the same color palette obtained via `fetch_style_guide`. Background gradients should use light/tint colors from the style guide
- **Dark accent slides**: 1–2 slides per deck should use a dark/inverted background for rhythm and emphasis (e.g., section breaks, key data reveals)
- **Card surfaces**: When using cards on slides, give them a distinct surface color with subtle shadows to lift them from the background

Forbidden:
- Pure white (`#FFFFFF`) or pure black (`#000000`) backgrounds on content slides
- Each slide using a completely different color scheme from its neighbors
- Overly busy or high-contrast patterns that compete with content for attention

### Rule 3: Decorative Elements & SVG Data Visualization

Slides should feel visually rich and layered, not like text pasted on rectangles. Decorative elements add polish, and SVG charts communicate data far more effectively than text or numbers alone.

**Decorative elements** — every slide should include at least 2–3 of these:
- SVG icons in styled containers (circles, rounded rectangles, hexagons) with background tint fills
- Decorative divider lines, accent bars, or geometric separators between sections
- Subtle background shapes — large circles, rectangles, or blobs at very low opacity as depth elements
- Tag/badge elements for categories, labels, or status indicators
- Numbered step indicators for sequential content
- Accent border or sidebar stripes using the Primary or Accent color

**SVG data visualization** — whenever the slide content involves data, statistics, trends, comparisons, or timelines, generate inline SVG charts rather than just showing numbers:

| Data Type | Recommended Chart | When to Use |
|-----------|------------------|-------------|
| Trends over time | Line chart | Revenue growth, user adoption, progress |
| Part-of-whole | Pie / Donut chart | Market share, budget allocation, composition |
| Category comparison | Bar / Column chart | Feature comparison, survey results |
| Sequential process | Timeline | Project roadmap, history, milestones |
| Distribution | Horizontal bar chart | Rankings, score distributions |
| Relationship | Scatter / Bubble | Correlation, multi-dimensional data |
| Progress | Progress bars / Radial | Completion %, KPI progress |

SVG chart construction rules:
- Build charts as frame nodes containing SVG path/line/rect/circle children — not as images
- Use the style guide's color palette for chart colors (Primary, Accent 1, Accent 2)
- Include axis labels (≥22px), data labels on key points, and a clear legend
- Charts should occupy at least 40% of the slide area when they are the main content element
- Keep SVGs clean: use `strokeWidth: 2–3`, rounded line joins, and adequate spacing between elements
- For pie/donut charts, use distinct colors from the palette and label each segment
- For line/bar charts, include gridlines at low opacity (0.1) for readability

---

## Phase 0: Preparation

Before doing anything on the canvas, load all required knowledge and context. This phase is non-negotiable — skipping it will produce low-quality slides that violate design rules.

### 0.1 Load Reference Knowledge (read these files if not already loaded)

- `references/design-rules.md` — ardot design constraints (flexbox, text, components, property reference)
- `references/ardot-workflow.md` — `batch_edit` operation syntax, binding rules, full tool parameters

### 0.2 Fetch Editor State

Call `fetch_editor_state` with `includeSchema: false` to get:
- Current page ID
- Active selection
- Available components in the file

### 0.3 Fetch Slide Design Guidelines

Call `fetch_guidelines` with topic `"slides"` to obtain slide-specific design rules from the ardot server.

### 0.4 Fetch Visual Style Inspiration

1. Call `fetch_style_guide_tags` to list available tags
2. Select 5–10 tags that match the deck's topic and tone
3. Call `fetch_style_guide` with those tags to receive a palette, typography, spacing tokens, and decorative patterns
4. If the returned style guide does not fit the topic, discard it and call again with different tags

**Output of Phase 0**: a concrete color palette, type scale, spacing tokens, and decorative motif to apply consistently across all slides.

---

## Phase 1: Planning

Plan the deck before touching the canvas. Do NOT start creating frames until planning is complete.

### 1.1 Determine Slide Count & Outline

Based on the user's request, decide:
- Total slide count N (typical decks: 6–15 slides)
- Slide roles: Cover → Agenda → Content × M → Section dividers → Data/KPI → Closing
- Per-slide purpose: one clear message per slide
- At least 1–2 dark accent slides for visual rhythm (see Rule 2)
- Which slides contain data that warrant SVG charts (see Rule 3)

### 1.2 Plan Canvas Grid Layout

Each slide frame is **1920 × 1080** px. Lay slides out on the canvas in a grid:
- **Max 5 slides per row**
- Horizontal gap between slides: **100px**
- Vertical gap between rows: **100px**

For N slides:
- `rows = ceil(N / 5)`
- `totalWidth = min(N, 5) × 1920 + (min(N, 5) - 1) × 100`
- `totalHeight = rows × 1080 + (rows - 1) × 100`

---

## Phase 2: Canvas Setup

### 2.1 Locate Available Space

Call `locate_available_space` with `totalWidth` and `totalHeight` from Phase 1.2. Record the returned `space.x` and `space.y` as the grid origin.

### 2.2 Create All Slide Frames in One Batch

Use `batch_edit` (≤25 ops per call; split into multiple calls if N > 25) to create all slide frames up front.

For slide at grid position `(row, col)` where `row = floor(i / 5)` and `col = i % 5`:
- `x = space.x + col × (1920 + 100)`
- `y = space.y + row × (1080 + 100)`

Each frame must set:
- `width: 1920, height: 1080`
- `clipsContent: true`
- Meaningful `name` (e.g., `"Slide 3 - Market Size"`)
- Base `fill` from the style guide (avoid pure white/black — see Rule 2)

Example:
```javascript
slide1=I(document, {type: "frame", name: "Slide 1 - Cover", width: 1920, height: 1080, clipsContent: true, x: X1, y: Y1, fills: [/* gradient from style guide */]})
slide2=I(document, {type: "frame", name: "Slide 2 - Agenda", width: 1920, height: 1080, clipsContent: true, x: X2, y: Y2, fills: [/* gradient from style guide */]})
// ... continue for all N slides
```

**Do NOT populate slide content in this phase.** Only create the empty frames.

---

## Phase 3: Slide Generation

Generate slides **one at a time, sequentially**. For each slide `i` from 1 to N, run this sub-loop:

### 3.1 Generate Slide Content

Call `batch_edit` (≤25 ops) to add content into slide `i`'s frame. Build order:
1. **Background layer** — gradient fill + decorative pattern (Rule 2)
2. **Structure** — title area, content area, footer/page number
3. **Content** — titles, body text, data elements (with font sizes from Rule 1)
4. **Decoration** — 2–3 decorative elements per slide (Rule 3)
5. **Charts** — if data is present, inline SVG chart (Rule 3)

If a single slide needs more than 25 ops, split into multiple sequential `batch_edit` calls on the same frame.

### 3.2 Screenshot & Verify

Call `capture_screenshot` on slide `i` (use the workspace temp path as output). Visually inspect for:
- Text readability (font sizes meet Rule 1 minimums)
- Background richness (meets Rule 2 — no flat white/black)
- Decorative polish (meets Rule 3 — ≥2 decorative elements)
- Color consistency with the style guide

### 3.3 Layout Check

Call `capture_layout` on slide `i` with `problemsOnly: true` to detect:
- Overlapping elements
- Content clipped outside the 1920×1080 frame
- Misaligned or oversized nodes

### 3.4 Fix & Re-verify

If Step 3.2 or 3.3 reveals issues, issue corrective `batch_edit` operations, then repeat 3.2 + 3.3 until the slide passes both checks. Only then advance to slide `i+1`.

---

## Phase 4: Final Review

After all N slides have passed their per-slide checks:

### 4.1 Deck-Level Screenshot

Screenshot each slide one more time to compare neighbors side-by-side. Verify:
- Consistent palette across all slides (Rule 2)
- Dark accent slides appear at planned positions
- Typography hierarchy is uniform (same title/body sizes across similar slide types)

### 4.2 Final Fixes

For any cross-slide inconsistencies, issue fix-up `batch_edit` calls and re-screenshot. Stop only when the full deck is visually cohesive.
