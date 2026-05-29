# 圆桌报告 HTML 视觉规范

> Anthropic 浅色高级风 × 《经济学人》投研专题。产出单文件 HTML，所有 CSS 内联。

---

## 一、配色系统（CSS 变量，必须原样使用）

```css
:root {
  /* 背景 - 米白暖调 */
  --bg-primary: #F7F5F3;
  --bg-secondary: #FFFFFF;
  --bg-card: #FFFFFF;
  --bg-elevated: #FAFAF9;
  --bg-warm: #F5F2EE;
  --bg-dark: #2D2926;        /* 深色快照面板 / footer */

  /* 文字 - 暖灰 */
  --text-primary: #2D2926;
  --text-secondary: #5C5652;
  --text-muted: #8A8480;
  --text-light: #A8A29E;

  /* 强调色 - 陶土橙 */
  --accent: #D97706;
  --accent-light: #FEF3C7;
  --accent-hover: #B45309;

  /* 边框 */
  --border: #E5E2DE;
  --border-light: #F0EEEC;

  /* 语义色 - 遵循中国股市习惯：涨红跌绿 */
  --red: #DC2626;    /* 上涨 / 警示 / 关键风险位 */
  --green: #059669;  /* 下跌 / 安全 / 积极派 */
  --gold: #D97706;   /* 谨慎派 / 中性 */
  --blue: #2563EB;   /* 短线 / 技术派 */
}
```

---

## 二、字体规范（核心铁律）

**全站中文内容必须使用衬线宋体**，不使用无衬线字体（这是与普通 AI 生成 HTML 最大的区分点之一）：

```css
@import url('https://fonts.googleapis.com/css2?family=Noto+Serif+SC:wght@400;500;600;700&display=swap');

body, h1, h2, h3, h4 {
  font-family: 'Noto Serif SC', 'Source Han Serif SC', 'Songti SC', Georgia, serif;
}

body {
  line-height: 1.8;           /* 宋体需要更大行距 */
  font-size: 16px;
  -webkit-font-smoothing: antialiased;
}

h1, h2, h3, h4 {
  font-weight: 600;
  letter-spacing: 0.02em;     /* 宋体加一点字距，不要用负字距 */
}
```

---

## 三、版式基线（布局铁律）

**所有主要区块的左右边缘必须对齐**——这一条决定了页面是"专业刊物"还是"业余拼贴"：

```css
/* 所有外层容器统一宽度和内边距 */
.container,
.container-wide,
.hero,
.participants,
.snapshot,
.consensus-panel,
.section-divider {
  max-width: 1100px;
  margin: 0 auto;
  padding: 0 48px;
}

/* 纯文字段落用 .prose 限宽到 760px，保证阅读舒适 */
.prose {
  max-width: 760px;
  margin: 0 auto;
}
.prose p {
  font-size: 1.05rem;
  line-height: 1.9;
  margin-bottom: 20px;
  color: var(--text-primary);
}

/* 章节标题区限宽，防止在宽屏下被拉散 */
.section-head {
  max-width: 900px;
  display: grid;
  grid-template-columns: 120px 1fr;  /* 左侧是 "01 · 开场" 的章节编号 */
  gap: 32px;
  align-items: baseline;
  margin-bottom: 48px;
}

/* 响应式：小屏统一压到 24px padding */
@media (max-width: 900px) {
  .container, .container-wide, .hero, .participants,
  .snapshot, .consensus-panel, .section-divider,
  .voice-grid, .voice-stack {
    padding-left: 24px;
    padding-right: 24px;
  }
}
```

**对齐口诀**：主要区块一律 `max-width: 1100px + padding: 0 48px`；正文用 `.prose` 760px 限宽；收口（conclusion）和 footer 可刻意居中，其它区块统一左对齐。

---

## 四、圆角、阴影、留白

- 卡片圆角：`border-radius: 16px` 或 `20px`
- 小元素圆角：`10-12px`
- 阴影尽量克制，用 border 而非 shadow 做分隔：`border: 1px solid var(--border)`
- 需要悬浮感时：`box-shadow: 0 4px 20px rgba(0,0,0,0.04)`
- 章节之间 `padding: 72px 0`
- 卡片内部 `padding: 28px` 以上
- 段落之间 `margin-bottom: 20px`

---

## 五、圆桌报告专用组件

按圆桌报告 Markdown 的段落结构 1:1 对应，以下组件**按需出现**（报告里没对应内容就省略）：

### 5.1 顶部导航（固定）

半透明毛玻璃背景，高度 64px，只放 logo 和几个章节锚点。

```html
<nav>
  <a class="nav-logo">📰 <主题>·圆桌</a>
  <div class="nav-links">
    <a href="#snapshot">快照</a>
    <a href="#voices">成员发言</a>
    <a href="#debate">争议</a>
    <a href="#conclusion">收口</a>
  </div>
</nav>
```

### 5.2 Hero 封面区

- 超大 serif 标题（2.5-3.5rem），内容就是标的名（例如"腾讯能买吗"）
- 橙色 kicker 小标："ROUND TABLE · YYYY-MM-DD"
- 副标题（hero-dek）用 `.prose` 760px 限宽，写一两句圆桌主题
- 投研主编署名带头像：`avatars/stock-partner-lead.png`

### 5.3 实时快照面板（Snapshot Panel）

**深色背景**（`--bg-dark`）+ **金色强调数字**（`--accent-light`）+ 脉动状态灯。

用于展示圆桌报告开头那一行 `**实时快照** | 股价：… | 成交额：… | PE(TTM)：…` 的 3-4 个关键指标。

**这是整页唯一的深色区域（除 footer 外）**，形成对比。涨用 `--red`，跌用 `--green`，严格遵循涨红跌绿。

### 5.4 参与者条（Participants Strip）

圆桌开场展示本次**上场的成员**，每人一张卡片：**头像（圆形 56×56）+ 头衔 + 独特增量区一句话**（例如"产业趋势猎手 · 自上而下拆产业链"）。

让读者一开始就能对上脸。没上场的成员**不要**放。

### 5.5 成员发言卡

核心组件——圆桌报告里每个 `### 🌊 产业策略师` 块对应一张卡。**voice-card body 是开放容器**，**完整承接成员小节里的所有内容**——不只是"依据→判断"两条要点。

#### 短打模式（body 短、无表格）

```
┌──────────────────────────────────────┐
│ [头像] 🌊 产业策略师        🔴看多   │   ← 卡片顶条：头像 + 头衔 + 色标态度徽章
├──────────────────────────────────────┤
│ 1) **[依据]** → 所以 [判断]          │
│ 2) **[依据]** → 所以 [判断]          │
│                                      │
│ 【态度】一句话结论                    │
└──────────────────────────────────────┘
```

可以放进 voice-grid 两栏布局。

#### 全开模式（body 长、有表格、有子标题）—— **常见情况**

```
┌──────────────────────────────────────┐
│ [头像] 🌊 产业策略师        🔴看多   │
├──────────────────────────────────────┤
│ #### 产业链卡位                       │
│ 段落、要点 list...                    │
│                                      │
│ #### 重点标的清单                     │
│ <table>...完整保留...</table>         │
│                                      │
│ #### 风险点                           │
│ ...                                  │
│                                      │
│ 【态度】一句话结论                    │
└──────────────────────────────────────┘
```

**这种 voice-card 必须用 `voice-card full-width` 放进 `voice-stack` 单列容器**，不要硬塞 voice-grid 两栏挤——见下方"容器选择"。

#### 容器选择（铁律）

voice-card 有**两个互斥**的父容器，必须二选一，**不能混用**：

| 场景 | 容器 | 子卡 |
|---|---|---|
| 全部成员都是短打、统一 2 栏排布 | `<div class="voice-grid">` | `<article class="voice-card">` × N |
| **任何**一位成员是 full-width（有表/有子标题/字数 > 300） | `<div class="voice-stack">` | `<article class="voice-card full-width">` × N |

> ⚠️ **anti-pattern**：在 `voice-grid`（双列 grid）里放 `voice-card.full-width` 用 `grid-column: 1 / -1` 跨列。这是 CSS Grid 已知 quirk——所有 item 都跨满列时，`1fr` 列宽会基于每张 item 的 min-content 启发式估算，**导致同样类名的卡片实际宽度不一致**（尤其是各卡内嵌表格列数/wrapper 不同时）。一旦有一张 full-width，全部走 `voice-stack`。

```css
.voice-grid {
  max-width: 1100px; margin: 0 auto; padding: 0 48px;
  display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 24px;
}

.voice-stack {
  max-width: 1100px; margin: 0 auto; padding: 0 48px;
  display: flex; flex-direction: column; gap: 24px;
}

@media (max-width: 900px) {
  .voice-grid, .voice-stack { padding-left: 24px; padding-right: 24px; }
  .voice-grid { grid-template-columns: 1fr; }
}
```

#### CSS 约定

- 卡片边框 `1px solid var(--border)`、圆角 16px
- `voice-card`（短打）：`padding: 28px`
- `voice-card.full-width`（全开）：`padding: 32px 36px`
- **必须**给 `voice-card` 加 `min-width: 0`——否则在 grid/flex 容器里被内嵌表格撑出去
- 头像圆形 48×48
- 色标态度徽章用对应颜色做小圆点 + 文字（见 `avatar-mapping.md` 的色标表）
- 依据的关键词用 `<strong>` 加粗，数字用 `font-variant-numeric: tabular-nums` 等宽对齐
- **body 内允许出现的所有 markdown 元素**：`<h4>`、`<p>`、`<ul>`/`<ol>`、`<table>`、`<blockquote>` —— 都按 `passage-card` 的内排版规则渲染（见下方 5.11）

```css
.voice-card {
  background: var(--bg-card); border: 1px solid var(--border);
  border-radius: 16px; padding: 28px;
  min-width: 0;  /* flex/grid item 不被表格撑爆 */
}
.voice-card.full-width { padding: 32px 36px; }

.voice-card table {
  width: 100%; border-collapse: collapse;
  font-variant-numeric: tabular-nums; font-size: 0.95rem;
  margin: 16px 0;
}
.voice-card th, .voice-card td {
  padding: 10px 12px; text-align: left;
  border-bottom: 1px solid var(--border-light);
}
.voice-card th {
  color: var(--text-muted); font-weight: 500;
  background: var(--bg-elevated);
}
.voice-card h4 {
  margin: 20px 0 10px; font-size: 1.05rem;
  color: var(--text-primary);
}
.voice-card .table-scroll { overflow-x: auto; margin: 16px 0; }
.voice-card .table-scroll table { margin: 0; }
```

#### 选择标准

| MD 小节里 | 卡片样式 | 父容器 |
|---|---|---|
| 全员都只有 2-3 条要点 + 一句结论，无表格 | `voice-card`（短打） | `voice-grid`（两栏） |
| 任一成员有 1 张表 / 1 个 h4 子标题 / 字数 > 300 | **全部成员**改用 `voice-card full-width` | `voice-stack`（单列） |
| 任一成员字数 > 1500 或表格 ≥ 2 张 | `voice-card full-width`，加锚点目录 | `voice-stack` |

> 同一份 HTML 里**不要混用** voice-grid 和 voice-stack 两个容器——选定一种，全员一致。

### 5.6 争议辩论卡（Debate Card，按需）

**仅当主理人在 MD 收口段写出了方向性分歧、圆桌报告里出现了多派对立时才出现。** 每个争议一张卡，内部按派别数 N 排布：

- 每方一栏：头像 + 头衔 + 代表发言（`.pull-quote` 左竖线样式）+ 关键论据要点
- 卡片底部一行小字："需要看到什么证据才会改变观点"

#### N 派的 grid 切换

```css
.debate-cols { display: grid; gap: 32px; }
.debate-cols.cols-2 { grid-template-columns: 1fr 1fr; }       /* 两派 */
.debate-cols.cols-3 { grid-template-columns: repeat(3, 1fr); } /* 三派 */
.debate-cols.cols-stacked { grid-template-columns: 1fr; }      /* 四派+ 改纵向堆叠 */

@media (max-width: 900px) {
  .debate-cols.cols-2,
  .debate-cols.cols-3 { grid-template-columns: 1fr; }
}
```

**禁止**：MD 里写了 3-4 派分歧时硬塞进 `cols-2` 把后面的派砍掉。多于 3 派直接走 `cols-stacked` 纵向堆叠。

每栏的 `.debate-col` 可以加方向标签：`.bull`（红边） / `.bear`（绿边） / `.wait`（金边） / `.neutral`（灰边）等，按 MD 实际方向选。

### 5.7 收口矩阵（总结一下）

对应圆桌报告的 `**【总结一下】**` 表格——用网格或两列表格汇总所有成员态度：

```
成员            态度         一句话
产业策略师      🔴看多        ...
信号派首席      🟡观望        ...
...
```

第一列加头像，第二列用色标徽章，第三列是 serif 一句话。

### 5.8 路径卡（Paths A/B/C/...）

对应圆桌报告的 `**【操作路线图】**`——用大写字母做锚点（圆形徽章，`var(--accent)`），每条路径三段式：

- 适用人群（"如果你更看重 XX / 更担心 YY"）
- 仓位结构 / 价位 / 信号
- 止损 / 前置检查

**路径数量 = MD 实际给的条数，不是固定 3 张**：

```css
.paths { display: grid; gap: 24px; }
.paths.cols-2 { grid-template-columns: repeat(2, 1fr); } /* 2 条路径 */
.paths.cols-3 { grid-template-columns: repeat(3, 1fr); } /* 3 条路径 */
.paths.cols-4 { grid-template-columns: repeat(2, 1fr); } /* 4 条路径走 2x2 */
.paths.cols-many { grid-template-columns: 1fr; }         /* 5 条以上纵向 */

@media (max-width: 900px) { .paths { grid-template-columns: 1fr !important; } }
```

**禁止**：MD 给了 4 条参考动作就要 4 张 path-card，给了 2 条就 2 张。**绝不允许为了对齐 grid 砍掉多余路径或编造路径凑数**。

### 5.9 Footer

深色背景（`--bg-dark`），居中，放免责声明全文：

> ⚠️ 以上内容由 AI 基于公开信息整理生成，仅供参考，不构成任何投资建议或个股推荐。投资有风险，决策需谨慎。

下面一行小字：`stock-partner-team · Generated at <时间戳>`。

### 5.10 通用承接卡（Passage Card）—— **兜底必备**

> 当 MD 里出现"组件清单不覆盖的小节"——例如 `## 关键变量表`、`## 历史教训对照`、`## 自我对照 check`、`## 主持人札记`、`## 成员补充观察`、`## 风险提示矩阵`、`## 跨成员综合表`等——**必须**用 passage-card 承接，**不允许**因为"找不到对口组件"就跳过这块 MD。

#### 用法

```html
<section>
  <div class="section-head">
    <div class="section-num">0X · 札记</div>
    <div>
      <div class="section-title">{{MD 小节标题}}</div>
      <div class="section-lede">{{可选副标}}</div>
    </div>
  </div>
  <div class="container">
    <div class="passage-card">
      <!-- 直接把 MD 小节里的 h3/h4/p/table/ul/ol 转成 HTML 塞进来，按 markdown 原结构 -->
    </div>
  </div>
</section>
```

#### CSS

```css
.passage-card {
  background: var(--bg-card);
  border: 1px solid var(--border);
  border-radius: 16px;
  padding: 36px 40px;
  max-width: 1100px;
  margin: 0 auto;
}
.passage-card h3 {
  font-size: 1.3rem;
  margin-bottom: 16px;
  color: var(--text-primary);
}
.passage-card h4 {
  font-size: 1.05rem;
  margin: 24px 0 10px;
  color: var(--text-primary);
}
.passage-card p {
  font-size: 1rem;
  line-height: 1.9;
  margin-bottom: 16px;
  color: var(--text-secondary);
}
.passage-card ul, .passage-card ol {
  padding-left: 22px;
  margin-bottom: 16px;
}
.passage-card li {
  margin-bottom: 8px;
  line-height: 1.85;
  color: var(--text-secondary);
}
.passage-card table {
  width: 100%;
  border-collapse: collapse;
  font-variant-numeric: tabular-nums;
  font-size: 0.95rem;
  margin: 16px 0 24px;
}
.passage-card th, .passage-card td {
  padding: 12px 14px;
  text-align: left;
  border-bottom: 1px solid var(--border-light);
}
.passage-card th {
  color: var(--text-muted);
  font-weight: 500;
  background: var(--bg-elevated);
  letter-spacing: 0.04em;
  font-size: 0.85rem;
}
.passage-card blockquote {
  border-left: 3px solid var(--accent);
  padding: 4px 0 4px 16px;
  margin: 16px 0;
  color: var(--text-secondary);
  font-style: italic;
}
.passage-card strong { color: var(--text-primary); font-weight: 600; }
.passage-card .table-scroll {
  /* 表格太宽时套一层做横向滚动，绝不能砍列 */
  overflow-x: auto;
  margin: 16px 0;
}
.passage-card .table-scroll table { margin: 0; }
```

#### 决策规则

| 场景 | 用 |
|---|---|
| 单个成员发言（`### 🌊 产业策略师`） | `voice-card` |
| 多派分歧的并列对比（争议） | `debate-card` |
| 全员态度汇总表 | `summary-table` |
| 操作路线图 A/B/C... | `path-card` |
| **以上都不是的所有 MD 小节**（关键变量表、历史对照、主持人札记、成员补充等） | **`passage-card`**（不要犹豫，不要 drop） |

### 5.11 头像组件（通用）

```css
.avatar {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  vertical-align: middle;
}
.avatar img {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  object-fit: cover;
  border: 1px solid var(--border);
}
.avatar-lg img { width: 48px; height: 48px; border-width: 2px; }
.avatar-sm img { width: 24px; height: 24px; }
```

使用方式（**必须写相对路径**，由 embed_avatars.py 负责内嵌）：

```html
<span class="avatar">
  <img src="avatars/industry-strategist.png" alt="产业策略师">
  产业策略师
</span>
```

引用块用 `.pull-quote`（左侧竖线 + 头像 + 引文 + 署名）样式。

---

## 六、章节组装顺序（参考骨架，非强制）

**这是一个"最充实"的圆桌长什么样的参考骨架，不是填槽模板。** MD 里没对应内容的章节必须跳过；MD 里有但不在标准组件里的小节用 `passage-card` 兜底承接：

```
┌────────────────────────────────────────────┐
│ nav（固定顶栏）                             │  ← 始终保留
├────────────────────────────────────────────┤
│ Hero 封面                                   │  ← 始终保留
├────────────────────────────────────────────┤
│ Snapshot 深色快照面板                       │  ← 仅 MD 有"实时快照"行时出现
├────────────────────────────────────────────┤
│ 参与者条（本次上场成员）                     │  ← 仅多成员时有价值；单人讨论跳过
├────────────────────────────────────────────┤
│ Section · 成员发言                          │  ← 有成员发言章节就有
│   voice-grid > voice-card × N（短打两栏）   │     全员都是短打 → 用 voice-grid
│   或 voice-stack > voice-card.full-width × N│     任一全开 → 全员改 voice-stack 单列
│   （二选一，不要混用）                        │
├────────────────────────────────────────────┤
│ Section · 争议（可选）                      │  ← 仅 MD 收口段明写了"核心分歧在于..."
│   debate-card.cols-2/3/stacked × N          │    或多派观点显著对立时出现
├────────────────────────────────────────────┤
│ Section · 任意 MD 自定义小节（按需）         │  ← 关键变量表 / 历史教训对照 / 主持人札记
│   passage-card × MD 里实际有的非标小节        │     等等，MD 里出现一个就承接一个
├────────────────────────────────────────────┤
│ Section · 收口                              │  ← 有总结/路线图就有
│   summary-table（若 MD 有"总结一下"）        │
│   path-card A/B/C...（按 MD 实际给的路径数） │
├────────────────────────────────────────────┤
│ Footer 深色免责声明                         │  ← 始终保留
└────────────────────────────────────────────┘
```

**始终保留**：nav、Hero、Footer（免责声明是铁律）。

**按需出现**：Snapshot / Participants / Debate / Summary / Paths——MD 里没有对应内容就跳过整块，不要留空白骨架。

**始终承接**：MD 里只要写出来的非标小节，**用 passage-card 兜底**——绝不允许"组件库没覆盖就 drop"。

**阅读节奏**：每个保留下来的 Section 开头给一句 `.section-lede` 副标（例如"六位上场，先各自亮观点"），但不要为了章节感而硬拆——如果整份 MD 就两位成员三句话的快速判断，一个 Hero + 两张 voice-card + Footer 就够了，不需要分章节头。

**HTML 顺序原则**：组件类型可以归并（所有 voice-card 放一个 Section、所有 passage-card 放一个 Section 等），但**单个 MD 小节内部的内容顺序必须和 MD 原文一致**——不要在小节内部重排或裁剪。

---

## 七、常见反模式（必须避开）

### 视觉/工艺

- ❌ **voice-grid 里塞 voice-card.full-width**：双列 grid + 所有 item `grid-column: 1 / -1` 跨满，是 CSS Grid 已知 quirk，会导致同类卡片宽度不一致。一旦有 full-width，全员改走 `voice-stack`（单列 flex）
- ❌ **voice-card 没加 `min-width: 0`**：grid/flex item 默认 min-width 是 auto（≈min-content），内嵌长表格会把卡片撑出父容器，导致整页溢出或宽度跑偏
- ❌ **用无衬线字体**（Inter、SF Pro、苹方等）——违反宋体铁律
- ❌ **深色背景铺满整页**——Anthropic 风是浅色，只有 snapshot/footer 可深色
- ❌ **渐变色大面积使用**——只在 hero 等极少数地方作为 kicker 强调
- ❌ **emoji 满屏飞**——只保留成员标记 🌊📡🧮🏔️🔬⚡ 和色标态度 🔴🟢🟡🔵🟠🟣
- ❌ **各个区块宽度不一**（有的 820px 有的 1100px）——必须统一
- ❌ **卡片阴影过重**——用 border 而非 shadow
- ❌ **段落行距 1.5 或更小**——宋体一定要 1.8 以上
- ❌ **忘记在成员头衔旁边配头像**——圆桌场景的核心识别符
- ❌ **涨绿跌红**——中国股市必须涨红跌绿，不要按美股习惯
- ❌ **写完 HTML 忘了跑 embed_avatars.py**——分发时头像会变红叉

### 保真（重点）

- ❌ **voice-card 一刀切短打**：MD 里成员小节里有表格 / 有子标题 / 字数 > 300，仍然只渲染 2 条要点 + 一句结论。应该自动切换到 `voice-card.full-width`
- ❌ **debate-card 强行 1v1**：MD 里写出 3-4 派分歧，HTML 只渲染左右两栏。应该用 `cols-3` 或 `cols-stacked`
- ❌ **path-card 死 3 张**：MD 给 2 条 / 4 条参考动作，HTML 仍然画 3 张路径卡（凭空编 1 张或砍掉 1 张）。路径数严格等于 MD 条数
- ❌ **MD 自定义小节直接 drop**：MD 里出现"关键变量表"、"历史教训对照"、"自我对照 check"、"主持人札记"，HTML 里查无此章——必须用 `passage-card` 承接，绝不允许 drop
- ❌ **量化表被压成一句话**：MD 里的产业链卡位表 / PEG 分档 / 信号矩阵 / 支撑位分批表整张被换成"成员看到了 XX"——量化表是核心交付物，必须用原 `<table>` 渲染（宽表加 `.table-scroll` 横向滚动，不允许砍列）

---

## 八、交付物

- 一份 `<主题>-圆桌报告.html`（所有 CSS 内联、所有头像 base64 内嵌，可独立运行）
- 路径：`reports/<YYYY-MM-DD>/<主题>-圆桌报告.html`（与同名 md 同目录）
- 文件大小约 200–300KB
