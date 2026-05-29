---
name: folo-cli
description: Folo RSS 订阅管理 CLI 工具。用于管理 RSS 订阅、浏览时间线条目、阅读详情、标记已读/未读、搜索订阅源、导入/导出 OPML 文件、查看未读计数等。触发词：RSS、订阅、feed、时间线、未读、OPML。
---

# Folo CLI Skill

## 触发条件（Trigger Conditions）
当用户有下述需求时使用该技能：
- 管理RSS订阅
- 浏览时间线条目
- 阅读条目详情或可读性内容
- 标记条目为已读/未读
- 搜索订阅源/列表或热门来源
- 导入/导出OPML文件
- 查看未读计数

## 前置条件（Preconditions）
1. 已安装Node.js和npm，可支持通过`npx`执行CLI命令
2. 已完成认证配置：
   - 推荐方式：`npx --yes folocli@latest login`（会自动打开浏览器完成自动登录）
   - 或指定token登录：`npx --yes folocli@latest login --token <session-token>`
   - 或设置环境变量：`FOLO_TOKEN=<token>`

## 执行策略（Execution Policy）
- 所有代理运行场景优先使用`npx --yes folocli@latest ...`命令
- 不要求全局安装`npm install -g folocli`
- 无需单独执行更新前置操作，使用`folocli@latest`即为更新策略
- 如果用户已安装可用的全局`folo`二进制文件也可正常使用，但文档和自动化场景中仍推荐使用`npx --yes folocli@latest`作为默认命令

## 输出规范（Output Contract）
默认输出为带稳定信封结构的JSON：
```json
{
  "ok": true,
  "data": {},
  "error": null
}
```

错误场景返回格式：
```json
{
  "ok": false,
  "data": null,
  "error": {
    "code": "UNAUTHORIZED",
    "message": "Token is invalid or expired."
  }
}
```

可切换输出模式：
- `--format json`（默认）
- `--format table`
- `--format plain`

## 核心工作流（Core Workflows）

### 1. 时间线阅读
1. 拉取时间线：
   - `npx --yes folocli@latest timeline --limit 10`
2. 获取条目详情：
   - `npx --yes folocli@latest entry get <entryId>`
3. 获取可读性内容：
   - `npx --yes folocli@latest entry read <entryId>`

### 2. 订阅管理
1. 发现订阅源：
   - `npx --yes folocli@latest search discover <keyword>`
2. 添加订阅：
   - `npx --yes folocli@latest subscription add --feed <url>`
   - 或添加列表订阅：`npx --yes folocli@latest subscription add --list <listId>`
3. 列出所有订阅：
   - `npx --yes folocli@latest subscription list`

### 3. 未读内容处理
1. 查看未读总数：
   - `npx --yes folocli@latest unread count`
2. 列出未读订阅：
   - `npx --yes folocli@latest unread list`
3. 阅读未读条目：
   - `npx --yes folocli@latest timeline --unread-only --limit 20`
4. 标记已读：
   - 单条标记：`npx --yes folocli@latest entry mark-read <entryId>`
   - 批量标记：`npx --yes folocli@latest entry mark-all-read --view articles`

### 4. 收藏操作
- 添加收藏：`npx --yes folocli@latest collection add <entryId>`
- 移除收藏：`npx --yes folocli@latest collection remove <entryId>`
- 列出收藏：`npx --yes folocli@latest collection list --limit 20`

### 5. OPML导入/导出
- 导出：`npx --yes folocli@latest opml export --output backup.opml`
- 导入：`npx --yes folocli@latest opml import feeds.opml`

## 分页模式（Pagination Pattern）
`npx --yes folocli@latest timeline`命令返回内容包含`entries`、`nextCursor`、`hasNext`三个字段，循环拉取直到`hasNext`为`false`：
1. 首次请求：`npx --yes folocli@latest timeline --limit 20`
2. 读取返回结果中的`nextCursor`值
3. 下次请求：`npx --yes folocli@latest timeline --limit 20 --cursor <nextCursor>`
4. 重复上述步骤直到`hasNext`为`false`

## 命令参考（Command Reference）
### 认证相关
- `npx --yes folocli@latest login [--timeout <seconds>] [--token <token>]`
- `npx --yes folocli@latest logout`
- `npx --yes folocli@latest whoami`
- `npx --yes folocli@latest auth login [--timeout <seconds>] [--token <token>]`
- `npx --yes folocli@latest auth logout`
- `npx --yes folocli@latest auth whoami`

### 时间线相关
- `npx --yes folocli@latest timeline [--view <type>] [--limit <n>] [--unread-only] [--cursor <datetime>]`
- `npx --yes folocli@latest timeline --feed <feedId> [--limit <n>] [--cursor <datetime>]`
- `npx --yes folocli@latest timeline --list <listId> [--limit <n>] [--cursor <datetime>]`
- `npx --yes folocli@latest timeline --category <name> [--view <type>] [--limit <n>]`

### 订阅管理相关
- `npx --yes folocli@latest subscription list [--view <type>] [--category <name>]`
- `npx --yes folocli@latest subscription add --feed <url> [--category <name>] [--view <type>] [--private]`
- `npx --yes folocli@latest subscription add --list <listId> [--category <name>] [--view <type>]`
- `npx --yes folocli@latest subscription remove <id> [--target feed|list|url]`
- `npx --yes folocli@latest subscription update <id> [--target feed|list] [--category <name>] [--title <title>] [--view <type>] [--private|--public]`

### 条目操作相关
- `npx --yes folocli@latest entry get <entryId>`
- `npx --yes folocli@latest entry read <entryId>`
- `npx --yes folocli@latest entry mark-read <entryId>`
- `npx --yes folocli@latest entry mark-unread <entryId>`
- `npx --yes folocli@latest entry mark-all-read [--feed <feedId>] [--list <listId>] [--view <type>]`

### 订阅源操作相关
- `npx --yes folocli@latest feed get <feedId|feedUrl>`
- `npx --yes folocli@latest feed refresh <feedId>`
- `npx --yes folocli@latest feed analytics <feedId>`

### 列表操作相关
- `npx --yes folocli@latest list ls`
- `npx --yes folocli@latest list get <listId>`
- `npx --yes folocli@latest list create --title <title> [--description <desc>] [--view <type>] [--fee <n>]`
- `npx --yes folocli@latest list update <listId> [--title <title>] [--description <desc>] [--view <type>] [--fee <n>]`
- `npx --yes folocli@latest list delete <listId>`
- `npx --yes folocli@latest list add-feed <listId> --feed <feedId>`
- `npx --yes folocli@latest list remove-feed <listId> --feed <feedId>`

### 搜索相关
- `npx --yes folocli@latest search discover <keyword> [--type feeds|lists]`
- `npx --yes folocli@latest search rsshub <keyword> [--lang <lang>]`
- `npx --yes folocli@latest search trending [--range 1d|3d|7d|30d] [--view <type>] [--limit <n>] [--language eng|cmn] [--category <keyword>]`

### 收藏相关
- `npx --yes folocli@latest collection list [--limit <n>] [--cursor <datetime>]`
- `npx --yes folocli@latest collection add <entryId> [--view <type>]`
- `npx --yes folocli@latest collection remove <entryId>`

### OPML相关
- `npx --yes folocli@latest opml export [--output <file>]`
- `npx --yes folocli@latest opml import <file> [--items <url1,url2,...>]`

### 未读相关
- `npx --yes folocli@latest unread count`
- `npx --yes folocli@latest unread list [--view <type>]`

## 错误恢复（Error Recovery）
### 1. `UNAUTHORIZED` 错误
- 重新登录：`npx --yes folocli@latest login`
- 或指定token登录：`npx --yes folocli@latest login --token <token>`
- 或设置环境变量`FOLO_TOKEN`

### 2. `HTTP_4xx` / `HTTP_5xx` 错误
- 添加`--verbose`参数重试，查看请求详情
- 若使用非默认端点，验证`--api-url`参数是否正确

### 3. `INVALID_ARGUMENT` 错误
- 运行`npx --yes folocli@latest <command> --help`查看该命令支持的参数列表
