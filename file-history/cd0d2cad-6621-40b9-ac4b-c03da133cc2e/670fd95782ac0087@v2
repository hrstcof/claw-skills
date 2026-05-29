---
name: cdp-browser-extract
description: "通过 CDP（Chrome DevTools Protocol）连接用户已登录的浏览器，提取 SPA 网站数据。适用于需要登录态的个人页面、收藏列表、历史记录等场景。"
trigger:
  - "读取浏览器收藏"
  - "提取已登录网页数据"
  - "CDP 连接浏览器"
  - "SPA 网页数据抓取"
  - "获取浏览器登录态数据"
---

# CDP 浏览器数据提取

通过 Chrome DevTools Protocol (CDP) 连接用户已登录的 Edge/Chrome 浏览器，提取需要认证的网站数据。

## 前提条件

1. **Edge 以调试模式运行**：`msedge.exe --remote-debugging-port=9222 --user-data-dir="%LOCALAPPDATA%\Microsoft\Edge\User Data"`
2. **目标网站已在浏览器中登录**
3. **Node.js playwright-core 模块**：路径 `C:/Users/hrstc/AppData/Roaming/npm/node_modules/@playwright/cli/node_modules/playwright-core`

## 使用方法

### 步骤 1: 确保 Edge 开启调试端口

如果 Edge 未开启调试端口：

```bash
# Windows PowerShell
Stop-Process -Name msedge -Force -ErrorAction SilentlyContinue
Start-Sleep 2
& "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" `
  --remote-debugging-port=9222 `
  --user-data-dir="$env:LOCALAPPDATA\Microsoft\Edge\User Data"
```

### 步骤 2: 编写并执行提取脚本

```javascript
const { chromium } = require('C:/Users/hrstc/AppData/Roaming/npm/node_modules/@playwright/cli/node_modules/playwright-core');

async function main() {
  // 连接浏览器
  const browser = await chromium.connectOverCDP('http://127.0.0.1:9222');
  const contexts = browser.contexts();
  
  // 找到已登录的标签页
  let targetPage = null;
  for (const ctx of contexts) {
    for (const p of ctx.pages()) {
      const text = await p.evaluate(() => document.body.innerText.substring(0, 100));
      if (!text.includes('"登录"') && !text.includes('>登录<')) {
        targetPage = p;
        break;
      }
    }
    if (targetPage) break;
  }

  if (!targetPage) {
    console.log('未找到已登录的标签页');
    return;
  }

  // 导航到目标页面
  await targetPage.goto('YOUR_TARGET_URL', { waitUntil: 'domcontentloaded' });
  await new Promise(r => setTimeout(r, 3000));

  // 提取文本内容
  const text = await targetPage.evaluate(() => document.body.innerText);
  console.log(text);
}

main().catch(e => { console.error(e.message); process.exit(1); });
```

执行：
```bash
node script.js
```

## 关键技术点

### Vue/React SPA 链接提取

许多现代 SPA 网站的列表项标题**不是标准 `<a>` 标签**，而是通过 JavaScript 路由处理点击事件。

**解决方案：点击拦截法**

```javascript
// 对每个标题点击 → 拦截新打开的标签页 → 获取 URL

const titles = await targetPage.$$('.post-title h3');
const items = [];

for (const title of titles) {
  const newPagePromise = targetContext.waitForEvent('page', { timeout: 5000 });
  await title.click();
  
  const newPage = await newPagePromise;
  await newPage.waitForLoadState('domcontentloaded');
  
  items.push({
    title: await title.textContent(),
    url: newPage.url()
  });
  
  await newPage.close(); // 记得关闭弹出的标签页
}
```

### 分页处理

CDP 的 `page.goto()` 可能无法触发某些 SPA 的客户端路由分页。解决方案：

```javascript
// 方案 A：点击分页按钮
const page2Btn = await targetPage.evaluate(() =>
  Array.from(document.querySelectorAll('a, span'))
    .find(el => el.textContent.trim() === '2' && el.offsetParent !== null)
);
if (page2Btn) await page2Btn.click();

// 方案 B：模拟用户滚动到分页器位置再点击
await targetPage.evaluate(() => window.scrollTo(0, document.body.scrollHeight));
```

### 登录状态检测

```javascript
// 可靠的登录状态判断
const isLoggedIn = await targetPage.evaluate(() => {
  const text = document.body.innerText;
  return !text.includes('"登录"') && 
         !text.includes('>登录<') && 
         !text.includes('加入我们');
});
```

## 注意事项

- **文件锁定**：如果 Edge 正在运行，直接使用其 User Data 目录会因 Cookie DB 锁定而失败，必须先关闭或以相同配置重启
- **Cookie 加密**：Windows 上 Edge 的 Cookie 被 DPAPI 加密，无法直接复制到其他浏览器实例
- **多标签检查**：同一浏览器上下文中不同标签页可能有不同的登录状态，需逐个检查
- **清理**：点击提取链接时会不断弹出新标签页，务必在每次循环中 `newPage.close()`
- **不要用 `goto()` 做 SPA 分页**：改用 DOM 交互（点击按钮）触发路由切换
