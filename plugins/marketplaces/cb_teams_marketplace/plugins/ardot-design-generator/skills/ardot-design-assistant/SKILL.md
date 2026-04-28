---
name: ardot-design-assistant
description: "This skill should be used for any design-related tasks involving creating, editing, or modifying visual designs, UI screens, pages, layouts, or components, as well as converting designs to frontend code. Trigger phrases include: generate/create/design a page, design a screen, create a landing page, make a dashboard, design a login screen, modify the design, update the layout, change colors, add a component, edit design file, create wireframe, design a form, build a UI, generate homepage, create slides, design a presentation, generate style guide, create design system from website, extract design tokens, convert design to code, design to HTML, export as webpage, pixel-perfect reproduction, implement slide transitions, 生成设计指南, 提取设计风格, 网站风格转设计稿, 设计稿转代码, 转为前端代码, 生成HTML, 导出为网页, 一比一还原, 复刻设计稿, 设计稿出码, 切图, 幻灯片转网页, or Chinese equivalents like 生成页面, 设计页面, 创建界面, 修改设计稿, 调整布局, 修改样式, 生成设计, 做一个页面, 画一个页面. Routes all design work through the ardot MCP server."
allowed-tools: 
---

# Ardot Design Assistant

This skill provides the standard workflow for completing design tasks using the ardot MCP server. All design work must be executed through ardot MCP tools for direct canvas manipulation of .ardot files.

**Reference files** (load as needed):
- `references/design-rules.md` — Flexbox layout, text nodes, components, tables, images, effects, property reference, troubleshooting
- `references/ardot-workflow.md` — Ardot workflow: generate design, Update design, analyze design etc.
- `references/slides-workflow.md` — **Slides creation workflow**: 5-phase process (Preparation → Planning → Canvas Setup → Slide Generation → Final Review) plus mandatory design rules (typography ≥22px, rich gradient backgrounds, decorative elements, SVG data charts)
- `references/extract-style-guide-from-web.md` — Website-to-design-guide extraction workflow: analyzing websites, creating color palettes, typography systems, component libraries, spacing tokens, and design principles
- `references/design-to-code-workflow.md` — Design-to-frontend-code conversion workflow: analyzing .ardot designs, exporting image/SVG assets, generating HTML/CSS/JS with pixel-perfect fidelity, slide transitions, responsive scaling
- `references/style_guide.md` — Visual style guide: typography, color, layout, surface treatment, design variance levels, forbidden AI patterns, creative inspiration arsenal, bento grid paradigm

## Trigger Detection

Activate this skill when the user request matches ANY of the following patterns:

- **Page generation**: "generate/create/make/build ... page" — landing page, login page, settings page, dashboard, homepage, product page, profile page, checkout page, about page, etc.
- **Screen design**: "design/create ... screen" — mobile screen, app screen, onboarding screen, splash screen, etc.
- **Layout creation**: "create/make/build ... layout" — dashboard layout, grid layout, sidebar layout, responsive layout, etc.
- **Component design**: "design/create/add ... component" — card, button, navigation bar, header, footer, modal, form, table, sidebar, hero section, banner, etc.
- **Design modification**: "modify/update/change/edit/fix/adjust the design" — change colors, update typography, fix alignment, adjust spacing, resize elements, reorder sections, etc.
- **Design system work**: "create/update a design system", "define design tokens", "set up variables/themes"
- **Presentation design**: "create/design slides", "make a presentation", "design a deck"
- **Wireframing**: "create a wireframe", "sketch a layout", "prototype a screen"
- **Style changes**: "change the style", "update the look", "restyle", "apply a new theme"
- **Multi-screen/multi-page designs**: "design a complete app", "create all screens", "build an entire website", "设计整个应用", "创建所有页面"
- **Style guide / Design system extraction**: "generate style guide from website", "extract design style", "create design system from URL", "convert website to design guide", "analyze website design", "生成设计指南", "提取设计风格", "网站风格转设计稿", "将网站设计转为设计指南", "分析网站设计风格"
- **Design-to-code conversion**: "convert design to code", "design to HTML", "export as webpage", "generate frontend code", "pixel-perfect code", "implement slide transitions", "设计稿转代码", "转为前端代码", "生成HTML", "导出为网页", "一比一还原", "复刻设计稿", "出码", "切图", "幻灯片转网页", "PPT翻页效果"
- **Chinese equivalents**: "生成...页面", "设计...页面", "创建...界面", "修改设计稿", "调整布局", "修改样式", "生成...设计", "做一个...页面", "画一个...页面", "改一下设计", "设计一个...组件"

## Standard Workflow

### Step 1: Get Editor State

Call `fetch_editor_state` to understand the current canvas, active file, user selection, and available components.

### Step 2: Creative vs. Compositional

**A) Creative tasks** (new screens, pages, dashboards, restyling):
→ Proceed to Steps 3–4

**B) Compositional tasks** ("add a button", "move this element"):
→ Skip to Step 5, read `references/design-rules.md` for details

### Step 3: Build Design Guide (Interactive)

This step gathers the scenario and the desired design-system structure from the user via two questions, then generates a `DESIGN.md` file in the current workspace root to serve as the authoritative design guide for subsequent design work.

#### Step 3.0: Check for Existing `DESIGN.md` (MUST run first)

Before asking any questions, check whether a `DESIGN.md` already exists at the current workspace root.

- If `DESIGN.md` **exists**: skip the entire Step 3 (do NOT ask the scenario/structure questions, do NOT call `fetch_style_guide_tags` / `fetch_style_guide`, do NOT overwrite the file, but still call `fetch_guidelines`). Briefly notify the user that the existing `DESIGN.md` will be used as the authoritative design guide, then proceed directly to **Step 4**. All subsequent design work (Steps 4–7) MUST follow the tokens, components, and rules defined in the existing `DESIGN.md`.
- If `DESIGN.md` **does NOT exist**: continue with Step 3.1 below.

#### Step 3.1: Ask for the target scenario (single-select)

Use `ask_followup_question` with one question `scenario` (single-select, `multiSelect: false`). The four options MUST map one-to-one to `fetch_guidelines` topics:

| Option label              | `fetch_guidelines` topic |
|---------------------------|--------------------------|
| Landing Page (落地页)     | `landing-page`           |
| Web App (Web 应用)        | `web-app`                |
| Mobile App (移动端应用)   | `mobile-app`             |
| Slides (幻灯片/演示稿)    | `slides`                 |

After the user answers, immediately call `fetch_guidelines` with the corresponding topic, get the result, and as reference for creating the below `DESIGN.md` file.

#### Step 3.2: Ask for design-system structure (multi-select)

Use `ask_followup_question` with one question `structure` (multi-select, `multiSelect: true`). Present the five options below; the user MUST pick at least one. Map each picked option to one `DESIGN.md` section exactly as listed:

| Option label              | `DESIGN.md` section heading |
|---------------------------|-----------------------------|
| 颜色系统 (Color System)   | `## 颜色系统`               |
| 字体设计和层级 (Typography & Hierarchy) | `## 字体设计和层级` |
| 基础组件 (Base Components) | `## 基础组件`              |
| 间距圆角 (Spacing & Radius) | `## 间距圆角`             |
| 布局系统 (Layout System)     | `## 布局系统`                 |
| 图标库 (Icon Library)     | `## 图标库`                 |

after question, immediately call `fetch_style_guide_tags` and selected tags, then call `fetch_style_guide` with the selected tags to get the style guide as reference for creating the below `DESIGN.md` file.

#### Step 3.3: Generate `DESIGN.md`

Write a single file at the workspace root named `DESIGN.md`. Use `write_to_file` (overwrite if it exists). The file MUST contain:

1. A top-level `# <Scenario> Design Guide` heading (use the selected scenario label).
2. A short `## 场景` section recording the chosen scenario and the mapped `fetch_guidelines` topic.
3. One `##` section per selected structure option, in the order listed in the table above. Each section must include:
   - A brief description of the section's purpose (2–4 sentences).
   - A `### 规范` subsection with concrete design tokens / specs derived from the `fetch_guidelines` result and any extracted style inspiration. Examples:
     - 颜色系统: primary / accent / neutral / text / background / status tokens with hex + usage notes
     - 字体设计和层级: font families (EN/CJK), type scale (Display/H1/H2/H3/Body/Caption) with size / weight / line-height / usage
     - 基础组件: button (primary/outline/ghost), input, card, navbar — each with structure + key style props
     - 间距圆角: spacing scale (4/8/16/24/32/48/64), corner-radius scale (none/sm/md/lg/pill)
     - 图标库: icon style (line/solid/duotone), grid size, stroke width, recommended set
   - A `### 示例` subsection with a minimal code/JSON snippet showing how to apply the tokens in ardot `batch_edit` form when relevant.
4. Sections NOT selected by the user MUST be omitted entirely — do not emit empty placeholders.

After writing `DESIGN.md`, briefly confirm to the user which sections were generated and continue with the remaining steps using `DESIGN.md` as the source of truth for all subsequent design decisions.

### Step 4: Inspect Existing Design

- `fetch_variables` — read design tokens
- `batch_read` — find nodes by pattern/ID; inspect component structure (`readDepth: 3`)
- `capture_layout` — check layout and detect problems
- `capture_screenshot` — visually verify current state

### Step 5: Find Canvas Space

For new top-level screens, call `locate_available_space`. Never overlap existing content.

### Step 6: Execute Design

Always reference `DESIGN.md` for guidance.
Use `batch_edit` with ≤ 25 operations per call. Build order: **structure → content → style → verify**.
Operations: **I()** Insert, **U()** Update, **C()** Copy, **M()** Move, **D()** Delete, **G()** Image.

For detailed design details, load `references/design-rules.md`.

### Step 7: Validate

Call `capture_screenshot`and`capture_layout` after each batch. Check layout, text visibility, colors, spacing. Fix issues and re-validate.

## Slides / Presentation Creation Workflow

When the user asks to create slides, a presentation, or a deck, **load `references/slides-workflow.md` and follow its 5 phases strictly in order**. Do NOT skip phases or start creating slides before Phase 0 is complete.

**Phase summary**:
- **Phase 0 — Preparation**: Read `references/design-rules.md` + `references/ardot-workflow.md`, call `fetch_editor_state`, `fetch_guidelines("slides")`, and `fetch_style_guide_tags` → `fetch_style_guide`
- **Phase 1 — Planning**: Decide slide count N, per-slide role/outline, identify data slides needing SVG charts, plan grid layout (max 5 per row, 100px gaps)
- **Phase 2 — Canvas Setup**: `locate_available_space` for `totalWidth × totalHeight`, then `batch_edit` to create all N empty 1920×1080 frames up front (no content yet)
- **Phase 3 — Slide Generation**: For each slide sequentially: generate content (background → structure → text → decoration → charts) → `capture_screenshot` → `capture_layout` → fix & re-verify before moving on
- **Phase 4 — Final Review**: Deck-level cross-slide screenshot comparison; fix any palette/typography inconsistency

**Mandatory design rules** (enforced in every phase — full details in `references/slides-workflow.md`):
1. **Large typography**: Title ≥56px, heading ≥40px, body ≥28px, caption ≥22px, data numbers 56–96px. No text below 22px. Text should fill container width.
2. **Unified rich backgrounds**: No flat solid-color backgrounds on content slides. Use gradient backgrounds + subtle decorative patterns (0.03–0.08 opacity). Maintain consistent palette across all slides with 1–2 dark accent slides for rhythm.
3. **Decorative elements & SVG charts**: Every slide includes 2–3 decorative elements (icons, dividers, accent bars, badges). Data/statistics must be visualized as inline SVG charts (line, bar, pie, donut, timeline, progress bars) rather than plain text numbers.

## Extract Style Guide From Web Workflow

When the user asks to extract a design style guide from a website, follow the dedicated workflow in `references/extract-style-guide-from-web.md`. This covers:

1. **Website analysis** — Fetch HTML/CSS, take screenshots, extract CSS variables, color values, font families, spacing patterns
2. **Design token creation** — `apply_variables` to create reusable COLOR, FLOAT, STRING tokens
3. **Design guide assembly** — Build a structured design guide frame with sections for:
   - Color Palette (primary, accent, neutral, gray scale)
   - Typography System (font families, type scale table, text samples)
   - Component Library (buttons, cards, inputs, navigation patterns)
   - Spacing & Radius (spacing scale visualization, corner radius examples)
   - Design Principles (core visual philosophy and rules)
   - Layout & Motion (page structure, animation specifications)
4. **Visual verification** — `capture_screenshot` each section to confirm correctness

**Key decision**: If the task is website-to-style-guide extraction → load `references/extract-style-guide-from-web.md` for the full procedure.

## Design-to-Code Conversion Workflow

When the user asks to convert an .ardot design file to frontend HTML/CSS/JS code, follow the dedicated workflow in `references/design-to-code-workflow.md`. This covers:

1. **Design analysis** — `fetch_editor_state`, `batch_read` (structure + fullData), `capture_screenshot` for all pages
2. **Resource export** — `scan_exportable_resources` to identify image/SVG nodes, `export_nodes` to export them (images as PNG, decorations as SVG). **Critical**: Only export image nodes within slides, NOT the slides themselves as images.
3. **Code generation** — Map design properties to HTML structure, CSS styles (colors, layout, typography, gradients, opacity), and JS interactions (page transitions, keyboard/wheel/touch navigation, responsive scaling)
4. **Verification** — Start local server, `preview_url` to compare with design screenshots

**Key decisions**:
- If the task is design-to-code → load `references/design-to-code-workflow.md` for the full procedure
- If the design contains multiple pages/slides → implement page transition effects (fade, slide, scale)
- If the design is 1920×1080 (presentation) → implement responsive scaling with aspect ratio preservation

**Parallel execution strategy** (critical for efficiency):
- Read all pages' structure data in parallel (`batch_read` × N)
- Screenshot all pages in parallel (`capture_screenshot` × N)
- Read text styles and frame styles in parallel
- Export images and SVGs in parallel batches (max 10 nodes per call, recommend 5)

## Essential Constraints

These rules must be followed at all times. For the full rule set and troubleshooting, load `references/design-rules.md`.

- **Every node needs a `name`** — assign meaningful names to all created nodes
- **Keep float colors to 2 decimals** — avoid long floating-point values
- **Text is invisible by default** — always set `fill` on text nodes
- **Use `fill` for all colors** — never use `textColor`, `backgroundColor`, `color`, or `fillColor`
- **Use `cornerRadius`** — not `borderRadius`
- **Font weight must be numeric strings** — `"400"`, `"700"`, not `"bold"`
- **Alignment uses uppercase enums** — `counterAxisAlignItems: "CENTER"`, not `alignItems: "center"`
- **Prefer flexbox layout** — always set `width` and `height` on new frames explicitly
- **Layout default sizing is FIXED** — when setting `layout` to `horizontal`/`vertical`, must explicitly set `width`/`height` for dynamic sizing
- **x/y are ignored in flexbox** — if you need set x/y on children of flexbox parents, please set `layoutPositioning: "ABSOLUTE"` the same time
- **`fill_container` requires flexbox parent** — only valid when parent has layout
- **`hug_contents` requires own flexbox layout** — only valid on a node that itself has flexbox layout
- **Default frame has white background** — set `fills: []` to remove
- **Max 25 ops per batch_edit** — split by logical sections
- **Every I/C/R needs a binding name** — `document` is predefined for root only
- **No U() on copied descendants** — copied nodes get new IDs; use `descendants` in C() instead
- **No image node type** — images are fills on frames; use G() with `"stock"` preferred
- **Icon frames must set `layout: "none"`** — and always `capture_screenshot()` to verify
- **Create icons as components** — then use `I(parentId, {type: "ref", ref: "iconId"})` to insert instances
- **Variable binding uses `$` prefix** — `fill: "$primary-color"`, `gap: "$spacing-small"`
- **Favor copying + updating** over generating from scratch
- **Validate with `capture_screenshot` and `capture_layout`** after every batch_edit call
- **Text wrapping needs both** — `textAutoResize: "HEIGHT"` AND `width: "fill_container"` (or fixed width)
- **`lineHeight`** — set `lineHeight: 22` for explicit spacing or `lineHeight: "AUTO"` for automatic

## Variables

- `fetch_variables` — read existing tokens
- `apply_variables` — create/update variable sets (COLOR, FLOAT, BOOLEAN, STRING; multi-mode)

## Batch Property Updates

- `scan_all_unique_properties` — audit existing styles
- `substitute_all_matching_properties` — bulk-replace property values
