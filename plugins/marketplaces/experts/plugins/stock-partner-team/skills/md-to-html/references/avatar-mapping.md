# 头像映射表（唯一权威）

Markdown 报告里出现的**中文头衔**，在 HTML 中必须渲染成对应的 `<img src="avatars/<kebab-case>.png">`。embed_avatars.py 也按下表迭代。

| 头衔（圆桌报告正文中出现） | HTML 中的 src | 文件实际位置 |
|---|---|---|
| 产业策略师 | `avatars/industry-strategist.png` | 插件根目录下 `avatars/industry-strategist.png` |
| 信号派首席 | `avatars/signal-chief.png` | 插件根目录下 `avatars/signal-chief.png` |
| 估值分析师 | `avatars/valuation-analyst.png` | 插件根目录下 `avatars/valuation-analyst.png` |
| 逆向投资人 | `avatars/contrarian-investor.png` | 插件根目录下 `avatars/contrarian-investor.png` |
| 财报研究员 | `avatars/fundamental-researcher.png` | 插件根目录下 `avatars/fundamental-researcher.png` |
| 短线冲浪手 | `avatars/shortterm-surfer.png` | 插件根目录下 `avatars/shortterm-surfer.png` |
| 投研主编 | `avatars/stock-partner-lead.png` | 插件根目录下 `avatars/stock-partner-lead.png` |
| 团队合影（可选，仅 hero 用） | `avatars/team.png` | 插件根目录下 `avatars/team.png` |

---

## Emoji 标记（成员识别符，色标独立）

| 头衔 | 标记 |
|---|---|
| 产业策略师 | 🌊 |
| 信号派首席 | 📡 |
| 估值分析师 | 🧮 |
| 逆向投资人 | 🏔️ |
| 财报研究员 | 🔬 |
| 短线冲浪手 | ⚡ |

## 色标态度（与头衔无关，按发言态度选）

| 态度 | 色标 | 对应 CSS 变量 |
|---|---|---|
| 看多 | 🔴 | `var(--red)` (`#DC2626`) |
| 看空 | 🟢 | `var(--green)` (`#059669`) |
| 观望 | 🟡 | `var(--gold)` (`#D97706`) |
| 分批建仓 | 🔵 | `var(--blue)` (`#2563EB`) |
| 中性偏多/偏空 | 🟠 | `var(--accent)` (`#D97706`) |
| 短线可做 | 🟣 | `#7C3AED` |

---

## 注意

1. **只有本次上场的成员**才放进 Participants Strip；没上场的成员**不要**为了凑数加进去
2. **头衔 = 人物条标题**：所有成员发言卡和引用块的名字必须用中文**头衔**（"产业策略师"），不用花名（"星望远"）
3. Python 脚本 `embed_avatars.py` 会按 `avatars/<文件名>` 的相对路径在 HTML 里查找 `src="..."` 并替换
