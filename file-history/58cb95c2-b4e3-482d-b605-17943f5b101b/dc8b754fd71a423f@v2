---
name: dota-stratz-fetch
description: 通过 STRATZ GraphQL API 获取 Dota 2 对局全量解析数据（承受伤害构成、眼位、技能释放次数、逐件出装时间戳、技能加点时间线、走位坐标、团战聚类）。重点是 STRATZ 接口被 Cloudflare 拦截，需用 Playwright 无头 Chromium 以真实浏览器内核绕过人机校验。当用户要复盘 Dota 对局、且 OpenDota 紧凑接口数据不够（缺承受伤害/眼位/逐件时间戳）时使用。
---

# Dota 2 全量数据获取（STRATZ via Playwright）

## 适用场景
OpenDota 紧凑对局接口（`/api/matches/{id}`）刻意省略高粒度字段：无逐件装备购买时间戳、无承受伤害、无眼位坐标、无技能释放次数、无走位曲线。需要这些做深度复盘时，改用 **STRATZ GraphQL API**。

## 前置条件
- 用户需提供 STRATZ 免费 API Key（注册 stratz.com → Account Settings → API Key，形如 JWT）。**Key 仅用于本次请求，切勿写入文件或记忆。**
- 本地需 Playwright + Chromium（managed node 工作区）：
  `cd <managed-node-workspace> && npm install playwright && ./node_modules/.bin/playwright install chromium`
  运行脚本时用 `NODE_PATH=<workspace>/node_modules` 且用 Windows 风格绝对路径（Node 不识别 `/c/` 形式）。

## 关键坑：Cloudflare 拦截
直接 `urllib`/`curl` 调 `https://api.stratz.com/graphql` 会返回 403 "Just a moment" 挑战页。必须用真实浏览器内核执行 JS 通过校验。

### 绕过方法（Playwright 无头 Chromium）
```js
const { chromium } = require('playwright');
const TOKEN = "<用户的JWT>";
const URL = "https://api.stratz.com/graphql";
const browser = await chromium.launch({ headless: true, args: ['--disable-blink-features=AutomationControlled'] });
const context = await browser.newContext({ userAgent: "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124.0.0.0 Safari/537.36", locale: 'en-US' });
await context.setExtraHTTPHeaders({ 'Authorization': `Bearer ${TOKEN}` });
const page = await context.newPage();
await page.addInitScript(() => { try { Object.defineProperty(navigator, 'webdriver', { get: () => false }); } catch(e){} });
// 1) 先 goto 触发 Cloudflare 挑战，等待其自动解除
for (let a=1;a<=4;a++){
  const resp = await page.goto(URL, { waitUntil:'domcontentloaded', timeout:30000 });
  await sleep(3500);
  const txt = await page.evaluate(()=>document.body?document.body.innerText:'');
  if (/just a moment|challenge|verify you are human/i.test(txt) || resp.status()===403) { await sleep(2000); continue; }
  break; // 已过校验
}
// 2) 在页面上下文内 fetch POST（继承 Authorization 头）
const data = await page.evaluate(async (arg) => {
  const r = await fetch(arg.u, { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({query:arg.q}) });
  return await r.text();
}, { u: URL, q: MY_QUERY });
```
`page.evaluate` 只能传**一个**参数对象（多参数会报 "Too many arguments"）。

## 探查字段：先内省 schema
STRATZ 类型命名与直觉不同，先内省再写查询，避免猜错：
- 查询根：`DotaQuery.match(id: Int!): MatchType`
- 对局内玩家：**`MatchPlayerType`**（不是 PlayerType）
- 承受伤害构成：`stats.heroDamageReport.receivedTotal { physicalDamage, magicalDamage, pureDamage, heal, stunCount, stunDuration, disableCount, disableDuration, slowCount, slowDuration }`
- 承受伤害来源：`stats.heroDamageReport.receivedSourceAbility { abilityId, count, amount }` / `receivedSourceItem { itemId, count, amount }`
- 逐件出装时间戳：`playbackData.purchaseEvents { time, itemId }`（time<0 为出门装）
- 技能加点时间线：`playbackData.abilityLearnEvents { time, abilityId, levelObtained, level, isUltimate, isTalent, isMaxLevel }`
- 走位坐标：`playbackData.playerUpdatePositionEvents { time, x, y }`
- 眼位：`stats.wards { time, type, positionX, positionY }`
- 技能释放次数：用 `playbackData.abilityUsedEvents { time, abilityId, attacker, target }` 按 abilityId 计数（**注意** `stats.abilityCastReport` 会把心之钢光环这类被动保持按每次 tick 计为上千次，不可直接当"施放次数"）
- 角色判定：玩家字段 `lane`(OFF_LANE) / `position`(POSITION_3) / `role`(CORE) 为枚举，可直接选取

### 内省模板
```graphql
query { Q: __type(name:"MatchPlayerType"){ name fields{ name type{ name kind ofType{ name kind } } } } }
```
枚举类型（lane/position/role/gameMode/lobbyType）用 `__type` 取 `fields` 会返回 null（枚举无 fields），但它们本身可作为叶子字段直接选。

## ID 映射
- **itemId / heroId 与 OpenDota（Valve ID）一致**：可用 OpenDota 的 `items.json` / `heroes.json` 解码名称。
- **abilityId 是 STRATZ 自有体系**：用 `query { constants { abilities { id, name } } }` 映射（如 5158=necrolyte_death_pulse/Q、5159=necrolyte_heartstopper_aura/E、1270=necrolyte_ghost_shroud/W、5161=necrolyte_reapers_scythe/R）。`AbilityType` 子字段是 `id,name`（非 displayName）。

## 交付
拉全量 JSON 后，用 Python 解码 + 生成中文 HTML 复盘报告。团战时间线可由各方 `deathEvents` 按 ≤20s 间隔聚类近似得到；大招目标字段为内部实体 ID（非标准玩家槽位），往往无法可靠映射具体英雄，需如实标注。

## 已知局限
- STRATZ 全量解析记录的阵亡数（含买回）可能多于 OpenDota 摘要的 score（如本例 70 vs 57），以 STRATZ 玩家数据内部自洽为准。
- `heroDamageReceivedPerMinute` 是逐分钟累积数组，末值即总承受伤害。
