# xiaoe-cloud-cli 课程命令参考

本文件只记录课程 Skill 开放的稳定业务命令 Ref。执行前用 `xiaoe-cloud-cli schema <ref> --format json` 获取最新参数结构；不要用 `schema list` 或泛化搜索扩展本 Skill 的能力范围。

通用约定：

- 只读命令使用 `--read-only --format json`
- 写命令先 `--dry-run --format json`，用户确认后再 `--confirm --format json`
- 用户回复确认前，只保留一份待执行业务方案；如果用户在确认消息中修改内容，应重新预览
- 默认只向用户展示业务字段，不展示 payload、内部字段和命令细节
- 枚举翻译引用 `skills/xetcli-course/references/enums.md`

## 课程列表

Ref: `courses.catalog.list`

Command:

```bash
xiaoe-cloud-cli courses catalog list --read-only --params '<json>' --format json
```

Schema:

```bash
xiaoe-cloud-cli schema courses.catalog.list --format json
```

Business inputs:

- 搜索词
- 页码
- 每页数量
- 上下架状态筛选

Output:

- 课程 ID
- 课程名称
- 上下架状态
- 价格
- 学员数
- 更新时间

## 课程详情

Ref: `courses.camp.term`

Command:

```bash
xiaoe-cloud-cli courses camp term --read-only --params '<json>' --format json
```

Schema:

```bash
xiaoe-cloud-cli schema courses.camp.term --format json
```

Business inputs:

- 课程 ID：`resource_id`

Output:

- 课程名称
- 课程 ID
- 售卖方式
- 上下架状态
- 小节数
- 学员数
- 管理后台链接：`https://admin.xiaoe-tech.com/t/course/camp_pro/detail/{resource_id}`

## 创建课程

Ref: `courses.training_pro.create`

Command:

```bash
xiaoe-cloud-cli courses training_pro create --dry-run --data '<json>' --format json
xiaoe-cloud-cli courses training_pro create --confirm --data '<json>' --format json
```

Schema:

```bash
xiaoe-cloud-cli schema courses.training_pro.create --format json
```

Business inputs:

- 课程标题
- 售卖类型：免费 / 付费 / 加密 / 指定学员
- 付费课程售价
- 加密课程密码
- 课程简介
- 课程详情
- 上下架状态
- 待上架时间

Business rules:

- 售卖类型、上下架状态取值引用 `enums.md`
- 用户输入金额用“元”，请求体金额按 schema 要求转换为“分”
- 用户未提供封面时使用默认封面
- 用户提供本地封面图时，先使用 `xetcli-material` 上传为图片素材，再把返回的 `url` 写入 `course.img_url` 和 `course.learn_page_cover`
- 用户已提供可访问封面 URL 时，可直接写入 `course.img_url` 和 `course.learn_page_cover`
- 创建前必须展示课程名称、售卖方式、价格、上下架状态、封面来源等业务摘要并等待确认

Output:

- 课程创建成功
- 课程 ID
- 课程名称
- 售卖方式
- 管理后台链接
- 下一步建议：根据课程类型给出具体可操作事项（如上传素材、设置封面、创建其他课程），避免泛泛提示“分享推广”

## 课程结构

### 子课程列表

Ref: `courses.catalog.subcourses`

```bash
xiaoe-cloud-cli courses catalog subcourses --read-only --params '<json>' --format json
xiaoe-cloud-cli schema courses.catalog.subcourses --format json
```

Business inputs:

- 课程 ID：`resource_id`

Use for:

- 选择小节归属位置
- 定位课程结构范围

### 章节 / 小节结构

Ref: `courses.catalog.chapters`

```bash
xiaoe-cloud-cli courses catalog chapters --read-only --params '<json>' --format json
xiaoe-cloud-cli schema courses.catalog.chapters --format json
```

Business inputs:

- 课程 ID：`resource_id`
- 子课程 ID（如适用）

Use for:

- 展示章节树
- 定位章节 ID
- 定位小节 / task ID
- 作为添加、删除、排序等业务操作前的对象确认依据

## 学员列表

### 训练营课程学员

Ref: `courses.camp.pro-students`

```bash
xiaoe-cloud-cli courses camp pro-students --read-only --data '<json>' --format json
xiaoe-cloud-cli schema courses.camp.pro-students --format json
```

Business inputs:

- 课程 ID
- 学员状态筛选
- 权益状态筛选
- 手机号 / 用户 ID
- 页码和每页数量

Output:

- 用户 ID
- 昵称
- 手机号
- 用户状态
- 权益状态
- 授权时间
- 有效期
- 学习进度字段（如响应中存在）

### 通用资源学员

Ref: `courses.learning.students`

```bash
xiaoe-cloud-cli courses learning students --read-only --data '<json>' --format json
xiaoe-cloud-cli schema courses.learning.students --format json
```

Business inputs:

- 资源 ID
- 资源类型
- 学员状态筛选
- 权益状态筛选
- 手机号 / 用户 ID
- 页码和每页数量

Output:

- 用户 ID
- 昵称
- 手机号
- 用户状态
- 权益状态
- 授权时间
- 有效期
- 音视频资源可展示观看时长字段（如响应中存在）

## 资源类型

资源类型和 ID 前缀以 `enums.md` 为准。

常见业务处理：

- 用户给资源 ID：按 `enums.md` 校验前缀和资源类型是否匹配
- 用户只给资源名称：请用户补充资源 ID，避免误关联
- 直播作为课程资源类型处理，不作为独立业务域暴露
