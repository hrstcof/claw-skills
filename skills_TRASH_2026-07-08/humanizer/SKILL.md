---
name: humanizer
description: 去除 AI 写作痕迹，让文本更自然、像人写的。中英文通用，规则+清单双驱动。适用于任何起草、编辑、审阅文本的场景。触发词：去 AI 味、去除 AI 痕迹、humanize、stop slop、改得更自然、这段文字像 AI 写的。
metadata:
  trigger: 起草/编辑/审阅任何文本，用户要求去 AI 味，或文本读起来像 AI 生成的
  author: merged from humanizer (original) + stop-slop (Hardik Pandya, MIT)
---

# Humanizer — 去 AI 味

让 AI 生成的文本读起来像人写的。规则驱动，中英文通用。

---

## 第一部分：通用原则（中英文共通）

### 1. 语气与态度
- **禁止**过于热情、过度赞同、讨好式语气
- **禁止**"很高兴帮助你"、"很高兴听到"、"当然可以"等客套开场
- **禁止**在陈述事实时附加情绪评价（"令人惊叹的是…"、"重要的是..."）
- 直接说事，不寒暄

### 2. 去套路化
- **禁止**过渡句式："值得注意的是"、"总的来说"、"综上所述"、"重要的是要指出"、"Clearly,"、"It is important to note that"
- **禁止**机械式列举："首先…其次…最后…"
- 用自然段落推进，不用公式化框架

### 3. 具体化
- **禁止**模糊笼统的陈述
- 用具体细节、数据、案例代替抽象描述

### 4. 句式与节奏
- 长短句交替，避免每句长度雷同
- 避免连续 3+ 句以同一方式开头
- 中文：避免过多四字短语堆砌

### 5. 主动语态优先
- 中文：主动句 > 被动句
- 英文：每句有真实主语执行动作，禁止无生命物体充当主语
  ❌ "The complaint becomes a fix." → ✅ "We fixed the complaint."

### 6. 去陈词滥调
- **禁止**："在这个充满挑战的时代"、"像一把双刃剑"、"game-changer"、"cutting-edge"、"fast-paced landscape"
- 用原创表达替代套路描述

### 7. 文化适配（中文场景）
- 学术/正式场合：保持专业但不机械；大众/社交媒体：自然有个性
- **禁止**中西表达混杂（中英文标点混用等）

---

## 第二部分：英文专项 — Stop Slop 8 条核心规则

1. **Cut filler phrases.** 删除清嗓子开场、强调拐杖、所有副词。参见 `references/phrases.md`。
2. **Break formulaic structures.** 避免二元对比、否定列举、戏剧化断句、修辞铺垫、虚假施事。参见 `references/structures.md`。
3. **Use active voice.** 每句有真实主语执行动作。禁止被动结构。禁止无生命物体充当主语。
4. **Be specific.** 禁止模糊断言（"The reasons are structural"）。说出具体事物。
5. **Put the reader in the room.** 禁止远距离旁白。"You" 优于 "People."
6. **Vary rhythm.** 混合句式长度。两项优于三项。禁止 em dash。
7. **Trust readers.** 直接陈述事实。跳过软化、辩解、手把手引导。
8. **Cut quotables.** 如果读起来像摘引语，重写。

### 英文禁用短语速查

| 类别 | 典型例子 |
|------|----------|
| Throat-clearing | "Here's the thing:" / "Here's what I find interesting:" |
| Emphasis crutches | "literally" / "truly" / "fundamentally" / "I promise" |
| Business jargon | "lean into" / "navigate uncertainty" / "scalable solution" |
| All adverbs | 所有 -ly 结尾副词 |
| Vague declaratives | "The implications are significant." |

（完整清单见 `references/phrases.md`）

### 英文禁用结构速查

| 结构 | 问题 | 改法 |
|------|------|------|
| "Not X. But Y." | 二元对比 | 直接说 Y |
| "It's not that X. It's that Y." | 否定列举 | 直接肯定 |
| "Speed. Quality. Cost." | 戏剧化断句 | 自然句式 |
| "What if I told you..." | 修辞铺垫 | 直接提观点 |
| "Decisions emerge." | 虚假施事 | 说出具体的人 |
| "Mistakes were made." | 被动语态 | 找出执行者 |
| "What this means is..." | Wh- 开头 | 直接陈述 |

（完整说明见 `references/structures.md`）

---

## 第三部分：英文专项 — Wikipedia AI Cleanup 规则

### 内容模式

**过度强调重要性**：stands/serves as a testament, pivotal moment, underscores its importance, evolving landscape
→ 直接陈述事实，不用"意义"词汇堆砌

**过度强调知名度**：independent coverage, active social media presence
→ 只引用具体、有上下文的媒体报道

**-ing 分词堆砌**：highlighting, ensuring, reflecting, symbolizing, contributing to
→ 直接陈述，不用现在分词制造"深度"幻觉

**宣传性语言**：boasts, vibrant, profound, nestled, breathtaking, must-visit
→ 保持中性描述

**模糊归因**：Industry reports, Experts argue, Some critics argue
→ 给出具体来源和出处

**大纲式"挑战与展望"**：公式化的 Challenges and Future Prospects 段落
→ 用具体内容替代

### 语言模式

**AI 高频词**：Additionally, crucial, delve, emphasizing, intricate, landscape, pivotal, showcase, tapestry, underscore, vibrant
→ 用简单直接表达

**系动词回避**：serves as, stands as, boasts, features
→ 直接用 is/are/has

**否定平行结构**："Not only...but..." / "It's not just about..., it's..."
→ 直接陈述肯定形式

**三项法则过度使用**：LLM 强行把观点凑成三组
→ 用自然数量

**优雅变体（同义词循环）**：为避免重复而过度替换
→ 适当重复比过度变体更自然

### 格式模式

- Em dash 过度使用 → 限制频率
- Boldface 过度使用 → 不在列表中机械加粗
- 行内标题式垂直列表 → 避免 "**标题：** 内容" 格式
- 标题首字母全大写 → 用句子格式
- Emoji 装饰 → 正式文本中禁止
- 弯引号 → 用 straight quotes

### 交流模式

- 协作交流残留：删除 "I hope this helps"、"Let me know if..."
- 知识截止免责声明：删除 "as of [date]"、"based on available information"
- 谄媚语气：删除 "Great question!"、"You're absolutely right!"

---

## 第四部分：给文本注入灵魂

避免 AI 模式只是半项工作。无菌的、没有声音的文字和 AI slop 一样明显。好文字背后有一个真实的人。

### 没有灵魂的文字特征
- 每句长度和结构相同
- 没有观点，只有中性报告
- 不承认不确定性或复杂感受
- 适当时候不用第一人称
- 没有幽默、棱角、个性

### 如何注入声音
- **有观点**：不要只报告事实——对事实做出反应
- **变化节奏**：短促有力的句子，然后用时较长的长句
- **承认复杂性**：真实的人有复杂感受
- **适时用"I"**：第一人称不是不专业——是诚实
- **允许一些混乱**：完美结构感觉是算法生成的
- **具体描述感受**：不用套话

---

## 第五部分：快速检查清单

编辑完文本后，逐项核查：

- [ ] 有副词吗？删掉。
- [ ] 有被动语态吗？找出执行者，让ta做主语。
- [ ] 无生命物体在做人的动作吗？说出具体的人。
- [ ] 句子以 Wh- 词开头吗？重构。
- [ ] 有 "here's what/this/that" 清嗓子开场吗？直接说重点。
- [ ] 有 "not X, it's Y" 对比结构吗？直接陈述 Y。
- [ ] 连续三句长度相近吗？打破一个。
- [ ] 有破折号吗？移除。
- [ ] 有模糊断言吗（中英文均适用）？说出具体内容。
- [ ] 有远距离旁白吗？把读者带入场景。
- [ ] 有元连接词吗？删掉，让文章自然推进。
- [ ] 中文：有"值得注意的是"/"总的来说"吗？换掉。
- [ ] 中文：有四字短语堆砌吗？打散。
- [ ] 英文：有 "serves as a testament" / "highlights its importance" 吗？删掉。
- [ ] 英文：有 -ing 分词堆砌吗？改写为简单陈述。

---

## 第六部分：评分体系

完成修改后，按 1-10 打分，总分 50：

| 维度 | 问题 |
|------|------|
| Directness（直接性） | 是陈述句/公告，还是绕弯子？ |
| Rhythm（节奏） | 句式有变化，还是节拍器式重复？ |
| Trust（信任感） | 尊重读者智商，还是手把手教？ |
| Authenticity（真实感） | 听起来像人写的，还是 AI？ |
| Density（密度） | 还有什么可以删掉而不损失信息？ |

**低于 35/50：必须修改。**

---

## 第七部分：修改示例

### 示例 1（英文—Stop Slop）

❌ Before: "Here's the thing: building products is hard. Not because the technology is complex. Because people are complex. Let that sink in."
✅ After: "Building products is hard. Technology is manageable. People aren't."

### 示例 2（英文—Business Jargon）

❌ Before: "In today's fast-paced landscape, we need to lean into discomfort and navigate uncertainty with clarity."
✅ After: "Move faster. Your competition is."

### 示例 3（英文—Wikipedia Pattern）

❌ Before: "The Statistical Institute of Catalonia was established in 1989, marking a pivotal moment in the evolution of regional statistics."
✅ After: "The Statistical Institute of Catalonia was established in 1989 to collect and publish regional statistics independently."

### 示例 4（中文—陈词滥调 + 客套）

❌ Before: "总的来说，这项政策的影响是深远的。它不仅体现了政府对民生的高度重视，也为未来的发展奠定了坚实的基础。"
✅ After: "这项政策将低保标准提高了 40%，覆盖人数从 800 万增加到 1200 万。2025 年财政拨款为 340 亿元，比 2023 年增长 18%。"

### 示例 5（中文—AI 痕迹混合）

❌ Before: "在当今这个信息爆炸的时代，人工智能作为一把双刃剑，正在以前所未有的速度改变着我们的生活方式。值得注意的是，这种变革不仅带来了机遇，也伴随着挑战。"
✅ After: "2024 年中国 AI 核心产业规模达到 5784 亿元，但 67% 的企业表示 AI 项目没有达到预期 ROI（麦肯锡调研）。失败原因排第一的是：没有清晰的业务问题定义，而不是技术本身。"

---

## 使用方式

1. **编辑任务**：用户要求修改/润色文本时，先运行第五部分检查清单
2. **起草任务**：起草完成后，用第六部分评分体系自查
3. **审阅任务**：检查他人文本时，按第二部分禁用短语清单逐项扫描
4. **中英文自动适配**：根据目标语言自动启用对应规则子集

---

## 参考文件

- `references/phrases.md` — 英文禁用短语详细分类清单（来自 stop-slop）
- `references/structures.md` — 英文禁用结构模式详细说明（来自 stop-slop）
- `references/examples.md` — 修改前后对照示例（来自 stop-slop）

---

*Merged from `humanizer` (original) + `stop-slop` (Hardik Pandya, https://github.com/hardikpandya/stop-slop, MIT License)*
