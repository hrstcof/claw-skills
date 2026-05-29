---
name: md-to-html
description: 把腾讯自选股金融分析圆桌报告（Markdown）渲染成 Anthropic 浅色高级风的单文件 HTML。输入一份 <主题>-圆桌报告.md，产出同目录下的 <主题>-圆桌报告.html（所有 CSS 内联、所有头像 base64 内嵌，可直接双击打开或发微信/邮件分享）。
---

# md-to-html

**作用**：把圆桌报告 Markdown 渲染成同目录下的 `<主题>-圆桌报告.html`。默认在对话中输出 HTML 内容；仅当用户要求保存文件时，才写入 `deliverables/stock-partner/<YYYY-MM-DD>/` 目录。

**何时调用**：主理人（stock-partner-lead）写完 `<主题>-圆桌报告.md` 后，立即调用本 skill。成员个人报告 `<主题>-<头衔>.md` **不**调用本 skill（个人报告不渲染 HTML）。

---

## 输入

- 一份圆桌报告 Markdown：`<主题>-圆桌报告.md`（若已保存到本地，位于 `deliverables/stock-partner/<YYYY-MM-DD>/`）
- 头像文件：插件根目录下的 `avatars/*.png`，文件名映射见 [references/avatar-mapping.md](./references/avatar-mapping.md)

## 输出

**唯一产物**：与输入 md 同目录的 `<主题>-圆桌报告.html`

- 一个完整可独立运行的 HTML 文件
- 所有 CSS 内联在 `<style>` 里
- 所有头像已 base64 内嵌（通过 [scripts/embed_avatars.py](./scripts/embed_avatars.py) 压缩成 WebP 再内嵌）
- 最终大小约 200–300KB

---

## 第零铁律：保真原则（高于一切视觉规范）

**HTML 是 MD 的呈现层，不是 MD 的摘要层。**

- ✅ MD 里有的内容（标题、段落、列表、**表格**、引用、加粗），HTML 里必须都看得到
- ✅ 组件不够用时，**给非标内容套一个 `passage-card` 通用卡片承接**，绝不丢弃
- ❌ 不要因为某段不符合 voice-card / summary-table / path-card 的"标准结构"就压缩、改写、删除
- ❌ 不要为了控制卡片高度、控制版式整齐而砍掉成员的量化表格、操作明细、数据细节

**判断标准**：如果你把 HTML 渲染结果和源 MD 对照看，HTML 里**任何一个 H2/H3 小节、任何一张表格**都能在 MD 里找到对应原文，反之亦然。这就是"保真"。如果 HTML 比 MD "更整洁"——多半是因为内容被砍了，这是 bug 不是 feature。

> 视觉规范（宋体、配色、版式基线）和保真原则**不冲突**：保真是必须，规范是怎么做。两者矛盾时（比如某张表很宽放不下两栏 voice-grid），优先保真——把 voice-card 改成单列 full-width，而不是砍表。

---

## 三步执行

### Step 1：读规范与骨架

- 必读 [references/style-spec.md](./references/style-spec.md)（视觉规范铁律：宋体、配色、版式基线、必要组件）
- 必读 [references/avatar-mapping.md](./references/avatar-mapping.md)（中文头衔 ↔ avatars/`<kebab>`.png）
- 参考 [references/roundtable-skeleton.html](./references/roundtable-skeleton.html)（圆桌报告的 DOM 骨架样板）

### Step 2：生成带相对路径头像的 HTML

按照 style-spec 和骨架样板，把 `<主题>-圆桌报告.md` 的内容按**风格铁律**组装成 HTML。输出一份**临时的** HTML，头像写 `src="avatars/industry-strategist.png"` 这种相对路径，先保存到 `<主题>-圆桌报告.html`。

**组件是组装素材，不是填槽模板。** MD 里有什么就渲染什么，没有就优雅跳过；组件按需组合，没有强制顺序。**承接 MD 内容是组件存在的目的——MD 内容和组件 schema 冲突时，弯曲组件去配 MD，不是反过来。**

#### 可用组件（详细 CSS 见 style-spec.md）

- `nav` 顶栏 / `hero` 封面 / `snapshot` 深色快照面板
- `participants` 参与者条 / `voice-card` 成员发言卡（**支持长内容、内嵌表格/子标题**）
- `debate-card` 争议对比卡（**支持 N 列 / 多方分歧**）
- `summary-table` 收口矩阵 / `path-card` 路径卡 A/B/C/...（**路径数 = MD 实际给的条数**，不是固定 3）
- `passage-card` **通用承接卡**（兜底用：MD 里非标段落、关键变量表、历史教训对照、自我对照 check 等都装进来）
- `footer` 深色免责声明
- 版式基线工具类：`.container`（1100px 主区块）/ `.prose`（760px 正文）/ `.section-head`（章节头）/ `.full-width-card`（单列 full-width，给宽表用）

#### 典型对应（建议，非绑定）

- MD 开头的 "实时快照" 一行 → Snapshot 深色面板
- 每个 "`### 🌊 产业策略师`" 成员章节 → 一张 voice-card：顶条放头衔 + 头像 + 色标态度徽章；**body 完整承接成员小节里的所有内容**——不管是"依据→判断"两条短打，还是子标题（如"产业链卡位"/"重点标的清单"/"风险点"）+ 多张表 + 长 list 的完整体——voice-card 不是只能塞两条要点的小卡片，body 高度跟 MD 走。**body 内容超过约 300 字或包含表格时，把这张 voice-card 改成 `voice-card full-width`**——但此时**整个发言区的容器必须用 `voice-stack`（单列 flex），不是 `voice-grid`（双列 grid）**，否则会触发 CSS Grid quirk 让同类卡宽度跑偏。容器选择规则见 style-spec 5.5
- **容器二选一（铁律）**：全员都是短打 → `<div class="voice-grid">` × N 张 voice-card；任一成员是 full-width → 全员 `<div class="voice-stack">` × N 张 voice-card.full-width。**不要混用**，更不要在 voice-grid 里塞 full-width 卡跨列
- "`【总结一下】`" 表格 → summary-table
- "`【多视角参考动作】`" 的分叉建议 → path-card A/B/C/D...（路径数量按 MD 实际给的条数，**不是死 3 张**——MD 给 2 条就 A/B 两张，给 4 条就 A/B/C/D 四张）
- 如果 MD 收口段点了 "**核心分歧在于 XX**" 或显著多派对立 → **可选**加一张 debate-card；**两派**用 1fr 1fr 左右栏，**三派或更多**用 `repeat(3, 1fr)` 或上下堆叠（`debate-cols-stacked`），别强行压成二元
- **MD 里出现了上述组件没覆盖的小节**（例如 "关键变量表"、"历史教训对照"、"自我对照 check"、"成员补充观察"、"主持人札记" 等）→ **必须**用 `passage-card` 承接，里面原样保留 MD 的标题层级、段落、表格、列表。绝不允许"看不出该用哪个组件，干脆不渲染"

#### 宁缺勿编三条原则

1. **MD 里没写的不渲染**：宁可空一块也不要为了凑 Snapshot / Participants / 路径卡去编数字、编成员、编路径
2. **本次没上场的成员不进 Participants Strip 和收口矩阵**：MD 里没出现过的成员就不存在，不要按"全员默认六人"补齐
3. **组件按需出现**：简单判断可能没有 Snapshot 或没有路径卡；方法论讨论可能没有实时数据——全都是正常情况。**版式基线（1100px 对齐、宋体、配色、涨红跌绿）才是铁律，组件清单不是**

#### 反向铁律：MD 里写的必须渲染

宁缺勿编是讲"不编"，但同样适用反向：**宁可丑也不能砍。** 没合适组件就用 `passage-card` 兜底承接；voice-card 装不下就改 `voice-card full-width`；表格太宽就 `overflow-x: auto`；非标段落形式古怪就老老实实按 markdown 原结构（h3/h4/p/table/ul/ol）渲染进 passage-card。**HTML 不是 MD 的精简版**。

### Step 3：内嵌头像

执行 `embed_avatars.py`，把相对路径的 `<img src="avatars/xxx.png">` 替换成 base64 data URI，产出最终的 `<主题>-圆桌报告.html`（覆盖 Step 2 的临时文件）：

```bash
python3 <插件根目录>/skills/md-to-html/scripts/embed_avatars.py \
  deliverables/stock-partner/<YYYY-MM-DD>/<主题>-圆桌报告.html
```

> 在 expert-marketplace 中插件根目录为 `plugins/stock-partner-team/`，脚本完整路径 `plugins/stock-partner-team/skills/md-to-html/scripts/embed_avatars.py`。

脚本会**就地改写**输入 HTML，把所有 `src="avatars/*.png"` 替换为内嵌 WebP data URI。完成后 HTML 可脱离 avatars/ 目录独立分发。

> 第二个参数（avatars 目录）省略时，脚本自动使用插件根目录下的 `avatars/`（相对脚本位置 `../../../avatars`）。只有在头像目录不在约定位置时才需要显式传第二个参数。

### Step 4：保真校验（强制，发出前过一遍）

发用户前，把 MD 和 HTML 并排放，逐项过：

1. **每个 MD 的 H2/H3 小节是否在 HTML 里都能找到对应区块**？少了的——回 Step 2 用 `passage-card` 补
2. **每张 MD 表格是否在 HTML 里都有对应 `<table>`**？少了的——很可能是被压成"成员看到了 X"一句话，必须还原成表
3. **HTML 里有任何"为了视觉整齐而省略原文"的痕迹吗**？比如：
   - voice-card 只剩 2 条依据但 MD 里写了 4 条 → 全展开
   - 6 条路径被砍成 3 条 path-card → 加成 6 条
   - 关键变量表整段消失 → 用 passage-card 还原
4. **每位上场成员的 voice-card body**是否能让读者回答（a）框架（b）数据/证据（c）独立结论这三问？读者只看 HTML 不翻 md 也能拿到结论的逻辑链条
5. **字数粗估**：HTML 正文字数（去掉重复 nav/footer）应该 ≥ MD 字数的 80%。明显低于这个比例 = 砍内容了，回去补

> 这一步**不是可选 QA**，是 skill 交付的一部分。校验没过 = 没交付完成，必须回去改。

---

## 铁律（style-spec 的最短摘要，详情看 references）

- **中文必须宋体**（Noto Serif SC / Source Han Serif SC / Songti SC），不用无衬线
- **主要区块统一** `max-width: 1100px; padding: 0 48px`，正文 `.prose` 760px
- **浅色为主**（`--bg-primary: #F7F5F3`），只有 Snapshot 面板和 Footer 用深色
- **涨红跌绿**（`--red: #DC2626` 涨 / `--green: #059669` 跌，这是中国股市习惯，不要反过来）
- **所有成员头衔出现处必配头像**，用 `avatars/<kebab-case>.png` 的相对路径写，由 embed_avatars.py 内嵌
- **emoji 克制**，只保留成员标记 🌊📡🧮🏔️🔬⚡ 和色标态度 🔴🟢🟡🔵🟠🟣
- **Footer 必带免责声明**：`⚠️ 以上内容由 AI 基于公开信息整理生成，仅供参考，不构成任何投资建议或个股推荐。投资有风险，决策需谨慎。`

---

## 反模式（必须避开）

### 视觉/工艺反模式

- ❌ 用无衬线字体（Inter、苹方等）
- ❌ 各区块宽度不一致（有的 820 有的 1100）
- ❌ 段落行距 < 1.8
- ❌ 成员名字旁边没有头像
- ❌ 输出了 `src="avatars/*.png"` 的相对路径 HTML 但忘了跑 embed_avatars.py
- ❌ 给成员个人报告（`<主题>-<头衔>.md`）渲染 HTML（只圆桌报告才出 HTML）
- ❌ **`voice-grid` 里塞 `voice-card.full-width`**：双列 grid + 所有 item `grid-column: 1 / -1` 跨列是 CSS Grid 已知 quirk，会让同类卡片实际宽度不一致（尤其卡内表格列数不同时）。一旦有 full-width，全员改走 `voice-stack`
- ❌ **`voice-card` 没设 `min-width: 0`**：grid/flex item 默认 min-width 是 auto，长表格会把 voice-card 撑出父容器，导致整页宽度跑偏

### 编内容（编 MD 没有的）

- ❌ **按组件清单"填槽"**：MD 里没有实时快照却硬造一个 Snapshot 面板、没上场的成员被塞进 Participants、没给路径建议却强行凑 A/B/C 三张路径卡
- ❌ **为了凑争议 Debate Card 反向推断 MD**：MD 里没明写分歧就不要加 debate-card，共识一致的圆桌就让它保持干净

### 砍内容（丢 MD 有的）—— **新加，重点防御**

- ❌ **voice-card 一刀切两条要点**：MD 里成员小节写了 4-5 条要点 + 一张产业链卡位表 + 一段风险提示，HTML 只渲染了"两条依据 → 一句结论"。voice-card body 必须装下整个 MD 小节
- ❌ **量化表格被压缩成一句话**：MD 里的 PEG 分档表 / 信号矩阵 / 支撑位分批表整张被换成 "估值分析师给出了 PEG 分档判断"。表格是核心交付物，必须用原 `<table>` 渲染
- ❌ **路径卡硬凑 3 张**：MD 给了 4 条参考动作就渲染 4 张 path-card，给了 2 条就 2 张，**不要为了对齐 grid 砍掉或编造**
- ❌ **debate-card 强行 1v1**：3-4 派分歧时硬塞进左右两栏，把 C/D 派直接砍掉。多派用 N 列或 stacked
- ❌ **非标小节直接 drop**："关键变量表"、"历史教训对照"、"成员补充观察"、"主持人札记" 这些在标准组件清单外的小节——**必须**用 passage-card 兜底承接，绝不允许"组件库没有就不渲染"
- ❌ **"组件 schema 优先于 MD 内容"**：发现 MD 内容塞不进现有组件就开始裁剪 MD——错。永远是 MD 内容驱动组件选择，不是组件 schema 反向裁剪 MD
- ❌ **跳过 Step 4 保真校验直接交付**：没把 HTML 和 MD 并排过一遍 H2/H3 与 `<table>` 对照，就发用户——发现砍内容已经晚了
