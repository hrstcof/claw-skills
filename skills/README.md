# WorkBuddy 用户级技能库索引

- **生成日期**：2026-08-21
- **范围**：`C:/Users/hrstc/.workbuddy/skills/` 根目录下的全部 55 个用户级技能。不含 `plugins/cache` 内置约 55 个（与之隔离）；亦不含已迁出的 `app/` 空壳与 `my-coffee-skill.zip` 残留（二者存于工作区 `skill-library-backup/` 以备回滚）。
- **本文件用途**：技能发现的单一入口。标准约束见同工作区《技能库梳理与标准规范.md》。

**来源标签**：`[官方]`=品牌/官方发布；`[市场]`=WorkBuddy 市场安装；`[自建]`=用户自建或改写；`[弃用]`=已废弃（保留向后兼容）；`[元]`=元技能包（无独立 SKILL.md）。

---

## 一、文档与 Office

- **docx** (docx) `[自建]` — 通用 Word 文档创建、读取、编辑与格式化。
- **docx-deai-polish** (docx-deai-polish) `[自建]` — 对 GPT 润色的申报书/公文/报告做去 AI 化文本润色，严格保留事实与结构。
- **gb9704-docx-gen** (GB9704 公文生成) `[自建]` — 生成符合 GB/T 9704-2012《党政机关公文格式》的 .docx 公文。
- **gb9704-docx-review** (公文 docx 审稿与 GB9704 合规审查) `[自建]` — 对用户提交 .docx 除常规审稿外，按 GB/T 9704-2012 逐项审查版式合规性。
- **filing-review** (申报材料审稿) `[自建]` — 广义申报材料（高企/基金/专项/科技馆/中心）的填前分析与填后核验：三件套比对、四步回复、基准交叉核对、法律主体核验、迭代闭环、精炼度审查；含公文版式要素时路由 gb9704-docx-review。
- **nano-pdf** (nano-pdf) `[市场]` — 用自然语言指令编辑 PDF。
- **ppt-master** (ppt-master) `[市场]` — 多格式 SVG 内容生成，将源文档转为演示文稿。
- **excel-formula** (Excel Formula — Bilingual Enhanced Edition) `[市场]` — 按描述生成 Excel 公式并诊断表格错误。
- **pdf-signature-embed** (pdf-signature-embed) `[工具]` — 提取手写签名并按行嵌入申报书 PDF 对应空白单元格。

## 二、浏览器与网页自动化

- **browser-automation** (Browser Automation) `[市场]` — 基于 Playwright 的匿名通用网页自动化（导航/截图/网络/cookie/devtools）。
- **browser-skill** (browser-skill) `[市场]` — 基于 bsk+扩展驱动已登录真实 Chromium，会话隔离、可人工介入 captcha。
- **cdp-browser-extract** (cdp-browser-extract) `[市场]` — 通过 CDP 连接已登录浏览器，提取 SPA 登录态数据。

## 三、前端与 UI 生成

- **frontend-dev** (frontend-dev) `[市场]` — 全栈前端工作室：设计+动效+AI 媒体+文案+生成艺术；为 frontend-design 的 canonical 取代项。
- **frontend-design** (frontend-design) `[弃用]` — 已被 frontend-dev 取代，仅保留向后兼容，新工作改用 frontend-dev。

## 四、搜索 / 研究 / 信息获取 / 会议

- **web-search** (web-search) `[市场]` — 联网搜索获取实时信息。
- **tavily** (tavily) `[市场]` — 基于 Tavily API 的 AI 优化网络搜索。
- **deep-research** (deep-research) `[市场]` — 带人工介入的结构化深度研究工作流。
- **github-trending-cn** (github-trending-cn) `[市场]` — GitHub Trending 监控（日/周/月）。
- **reverse-image-search** (reverse-image-search) `[市场]` — 以图搜源、搜视觉相似图。
- **prompt-reverse-skill** (prompt-reverse-skill) `[市场]` — 图像转多模型结构化提示词。
- **find-the-book** (find-the-book) `[市场]` — 搜豆瓣图书评分/作者/链接，并定位微信读书阅读入口。
- **folo-cli** (folo-cli) `[市场]` — Folo RSS 订阅管理 CLI（订阅/时间线/标记/OPML）。
- **aihot** (aihot) `[市场]` — 中文 AI 资讯、精选与日报。
- **meeting-minutes** (meeting-minutes) `[市场]` — 生成简洁可执行的内部会议纪要（含元数据与待办）。

## 五、AI 模型与文本处理

- **nvidia-glm5** (nvidia-glm5) `[市场]` — 用 NVIDIA API 调用 GLM-5.2 做文本/代码/文档生成与分析。
- **humanizer** (humanizer) `[市场]` — 去除文本 AI 写作痕迹，使其读起来更像人类书写。
- **local-whisper** (local-whisper) `[市场]` — 本地离线语音转文字（faster-whisper / CTranslate2）。
- **summarize** (summarize) `[市场]` — 用 summarize CLI 总结 URL 或文件（网页/PDF/图像/音频/YouTube）。
- **proactive-agent** (proactive-agent) `[市场]` — 将 Agent 从任务执行者转为主动预判需求的协作者。

## 六、腾讯生态 / 品牌官方 / 连接器

- **tencent-docs** (tencent-docs) `[官方]` — 腾讯文档云端新建/读取/编辑/分享/整理。
- **tencent-esign-contract** (tencent-esign-contract) `[官方]` — 腾讯电子签合同起草/签署/审查/对比/法条检索。
- **tencent-meeting-skill** (tencent-meeting-skill) `[官方]` — 腾讯会议管理与音视频协作助手。
- **tencentmap-map-assistant** (tencentmap-map-assistant) `[官方]` — 腾讯地图旅游攻略/地点搜索/路线规划。
- **weread-skills** (weread-skills) `[官方]` — 微信读书搜索/书架/笔记划线/书评/统计。
- **wecom-unified** (wecom-unified) `[官方]` — 企业微信 CLI 全能套件（通讯录/文档/表格/日程/会议/待办/微盘等）。
- **kdocs** (kdocs) `[官方]` — 金山文档（WPS 云文档）官方操作 Skill。
- **wps-knowledgebase** (wps-knowledgebase) `[官方]` — WPS/金山知识库云端问答与文件管理。
- **ima-skills** (ima-skills) `[官方]` — 腾讯 ima 笔记与知识库管理（读取/写入/检索）。
- **mcdonald-assistant** (mcdonald-assistant) `[官方]` — 麦当劳中国点餐与优惠助手。
- **meituan-coupon-workbuddy** (meituan-coupon-workbuddy) `[官方]` — 美团生活助手，多品类优惠券/红包一键领取。
- **haina-shopping-assistant** (haina-shopping-assistant) `[官方]` — 值得买海纳 AI 消费决策支持。
- **xiaoheihe-favorites** (xiaoheihe-favorites) `[市场]` — 小黑盒收藏抓取与整理。

## 七、知识管理与笔记

- **llm-wiki** (llm-wiki) `[市场]` — 用 LLM 构建并维护个人知识库（wiki）。
- **graphify** (graphify) `[市场]` — 将文件夹/代码/文档/PDF 转为可查询知识图谱。
- **conv-search** (conv-search) `[自建]` — 本地对话语料检索，用于复盘/周回顾/跨会话经验提炼。

## 八、媒体 / 下载 / 文件

- **video-fetch-download** (video-fetch-download) `[市场]` — 下载视频/种子到云存储（需 rclone 115-fork）。
- **file-manager** (file-manager) `[市场]` — OpenClaw 批量文件操作/智能分类/重复清理/目录同步。
- **mineru-document-extractor** (MinerU Document Extractor) `[市场]` — MinerU 文档提取（PDF/图片/Word/PPT 转结构化）。
- **mineru-setup** (mineru-setup) `[市场]` — MinerU 安装配置与排错（JWT/Windows 路径陷阱）。

## 九、自建工具 / 工作流

- **cangjie-skill** (cangjie-skill) `[自建]` — 拆书：将一本书蒸馏为一组可执行技能。
- **docker-deploy-cn** (docker-deploy-cn) `[自建]` — 国内网络 Docker Compose 部署开源项目排错工作流。
- **workbuddy-asset-migration** (workbuddy-asset-migration) `[自建]` — 跨版本/跨机器迁移 skills/对话/配置/connectors。
- **superpowers** (元技能包) `[元]` — 14 个子技能的过程方法论集合（brainstorming、using-superpowers 等），作为元目录无独立 SKILL.md。
- **filing-review** (申报材料审稿) `[自建]` — 见「一、文档与 Office」分类。
- **automation-ops** (自动化运维) `[自建]` — 管理 automations：产物规范、Server酱 UTF-8 推送、状态查库（含 self-improving 滞后）、故障处置、ENAMETOOLONG 连接器治理、automation_update 增删改查。

---

## 说明

1. **来源标签为启发式判断**：基于技能命名与可见元信息（homepage/display_name/version 等）归类，可能与实际安装来源有出入；需精确来源时请核对各技能 SKILL.md 字段。
2. **标准约束**（详见《技能库梳理与标准规范.md》）：目录名须与 `name` 字段一致；frontmatter 须含非空 `name`/`description`；废弃技能保留并标注 `deprecated_by`。
3. **内置/插件技能**（`plugins/cache` 下约 55 个）不在此索引范围，与用户级隔离存放。
4. **本次整改与扩展（2026-08-21）**：阶段一完成命名对齐 5 例、frontmatter 修复 4 例、frontend-design 废弃标记、根目录杂物迁出（`app/`、`my-coffee-skill.zip` 移至工作区备份目录，可逆未删除），并生成本索引、固化 `skill-library-tidy`（技能库整理）技能；阶段二新增 `filing-review`（申报材料审稿）与 `automation-ops`（自动化运维）两个自建技能。当前用户级技能总数 55（阶段一基线 52 + skill-library-tidy 1 + 阶段二 2）。
