---
name: xiaoheihe-favorites
summary: 通过 browser-skill（bsk）驱动用户真实 Edge，抓取小黑盒收藏列表并生成结构化 Markdown 清单。用于 CDP/9222 端口不可用时的替代方案。
description: 当用户要求"抓取小黑盒收藏""整理 xiaoheihe 收藏"或月度小黑盒收藏自动化在 CDP 端口未开启时失败，使用 browser-skill 复用用户已登录的 Edge 会话完成抓取。涵盖无限滚动加载、DOM 抽取、主题归类与基于链接 id 的增量 diff。
---

# 小黑盒收藏抓取（browser-skill 方案）

当既定的 CDP（Edge 端口 9222）方案因调试端口未开启而跳过时，改用 `bsk`（腾讯 BrowserSkill CLI）驱动用户**真实 Edge 浏览器**——它会复用浏览器里已有的小黑盒登录态，无需重新登录。

## 前置条件

- `bsk` 在 PATH（通常 `C:\Users\hrstc\.local\bin\bsk.exe`）。
- browser-skill 扩展已加载到 Edge 且连接（popup 显示绿色）。
- 用户已在 Edge 中登录小黑盒。
- 诊断：`bsk doctor`（应显示 `extension connected` + `daemon running`）。若 `bsk status` 卡住无输出，多半是 daemon 握手瞬态，直接跑 `bsk doctor` 即可确认连接正常。

## 生命周期（必须遵守）

```
bsk session start              # 捕获 4 字母 session id（如 nayt）
bsk navigate <url> --session <id> --wait-until domcontentloaded
# ... 操作 ...
bsk session stop <id>          # 必须，关闭 Agent Window
```

## 步骤

### 1. 建会话并导航

```
bsk session start
bsk navigate "https://xiaoheihe.cn/community/user/favorite_list" --session <id> --wait-until domcontentloaded
```

注意：该 URL 会**重定向**到 `https://www.xiaoheihe.cn/app/user/favour/content`（SPA）。导航后用 `bsk snapshot` 确认已进入"XX的收藏"且顶部有用户头像（即已登录）。

### 2. 处理无限滚动（关键坑）

收藏列表是**无限滚动**，**初次只加载约 29 条**，必须滚到底部触发懒加载，否则会漏抓。循环滚动直到数量稳定：

```
for i in 1 2 3 4; do
  bsk evaluate "window.scrollTo(0, document.body.scrollHeight)" --session <id>
  bsk wait-ms 2000
done
bsk evaluate "document.querySelectorAll('a.user-favour__item').length" --session <id>  # 稳定即为真实总数
```

### 3. DOM 抽取

每条收藏是 `a.user-favour__item`，子结构：
- `.bbs-content__title` → 标题
- `.bbs-list-content__header` → 作者
- `.bbs-content__content` → 正文摘要（部分条目为空）
- `.bbs-new-style-bottom` → 含 **分类 + 日期 + 点赞 + 评论**，文本形如 `刀塔207-21 33 5`（分类与日期**直接粘连无空格**）

href 即帖子链接：`https://www.xiaoheihe.cn/app/bbs/link/<id>`，**链接 id 跨版本稳定**，是增量 diff 的可靠主键。

**底部字段解析（坑：分类与日期粘连）**——先定位日期再切分，不能要求分类后有空格：

```js
const bt = bottom.textContent.replace(/\s+/g,' ').trim();
const m = bt.match(/((?:\d{4}-)?\d{2}-\d{2})/);
if (m) {
  category = bt.slice(0, m.index).trim();
  date = m[0];
  const rest = bt.slice(m.index + m[0].length).trim().split(/\s+/);
  likes = rest[0] || ''; comments = rest[1] || '';
}
```

完整抽取用 `bsk evaluate` 一次性返回 JSON（含 id/href/title/author/category/date/likes/comments/excerpt），写入文件供后续 Node 脚本处理。

### 4. 分类与生成

用 Node 脚本按标题/原生分类关键词归类（明末、暗黑、杀戮尖塔、刀塔2、守望、GPT提示词、效率工具、影音、HDR图形、模拟恐怖、其他），输出 Markdown：分类目录 + 分类详情表（含一句话总结=excerpt 截断 60 字）+ 数据概览。

### 5. 增量 diff（坑：以 id 为基准）

- **新增**：当前 id 不在旧版 id 集合 → 可靠。
- **移除**：仅对旧版**无链接 id** 的条目（如旧版"待补充链接"）做标题比对；**id 级条目不要用标题比对**，旧标题里的转义管道符 `\|` 与当前原始 `|` 及细微标点差异会产生大量误报移除。
- 写文件前**务必保留旧版作为基准**：若先覆盖旧文件，diff 将失去参照。可把原始旧版另存为 `old_YYYY-MM-DD.md` 再比对。
- 净变化 = 新总数 − 旧总数（从旧版表头 `共 N 条收藏` 解析）。

## 输出

按 task-config 的 `output_dir/output_file` 写入（如 `C:/Users/hrstc/Desktop/WorkBuddy产物/小黑盒收藏整理/xiaoheihe-favorites.md`），并保持 Markdown 表格格式。

## 反模式

- ❌ CDP 端口未开就按原协议直接跳过——可先尝试 browser-skill 复用真实浏览器登录态。
- ❌ 不滚动就抽取——会漏掉约 1/3 收藏（无限滚动）。
- ❌ 用标题做 id 级条目的移除判定——转义/标点差异导致误报。
- ❌ 先覆盖旧文件再做 diff——丢失基准。
