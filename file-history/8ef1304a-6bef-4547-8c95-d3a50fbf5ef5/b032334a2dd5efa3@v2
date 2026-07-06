# 🚀 NVIDIA GLM-5.2 Skill - 快速开始指南

## ✅ 配置完成状态

- [x] ✅ Skill 文件已创建
- [x] ✅ Python 依赖已安装
- [ ] ⏳ 需要配置 API Key
- [ ] ⏳ 需要测试连接
- [ ] ⏳ 开始实际使用

---

## 📋 第一步：配置 API Key

### 方法 A：编辑 .env 文件（推荐）

1. **打开文件**: `C:\Users\hrstc\.workbuddy\skills\nvidia-glm5-skill\.env`

2. **编辑内容**: 
   ```bash
   # 填写你的 NVIDIA API Key
   NVIDIA_API_KEY=nvapi-你的真实key
   
   # 如果需要，也可以填写 OpenRouter Key
   # OPENROUTER_API_KEY=sk-or-v1-你的key
   ```

3. **保存文件**

### 方法 B：设置环境变量

**Windows PowerShell (当前会话):**
```powershell
$env:NVIDIA_API_KEY="nvapi-你的真实key"
```

**Windows PowerShell (永久):**
```powershell
[System.Environment]::SetEnvironmentVariable('NVIDIA_API_KEY', 'nvapi-你的真实key', 'User')
```

**验证设置:**
```powershell
echo $env:NVIDIA_API_KEY
```

---

## 🧪 第二步：测试连接

### 测试命令

```bash
# 进入 skill 目录
cd ~/.workbuddy/skills/nvidia-glm5-skill/scripts

# 测试 NVIDIA 连接
~/.workbuddy/binaries/python/versions/3.13.12/python.exe glm5_query_v2.py --test

# 如果使用 OpenRouter
~/.workbuddy/binaries/python/versions/3.13.12/python.exe glm5_query_v2.py --test --openrouter
```

### 成功的标志

```
🧪 NVIDIA / OpenRouter API 连接测试
============================================================
✅ 找到 API Key (NVIDIA)
🤖 模型: z-ai/glm-5.2
📡 正在连接 NVIDIA API...
🚀 正在调用 API...

✅ API 连接成功！
🤖 GLM-5.2 回复:
[模型会返回一段文字]

📊 Token 使用情况:
   输入: XX tokens
   输出: XX tokens
   总计: XX tokens

🎉 测试通过！
```

---

## 💡 第三步：开始使用

### 示例1：基础对话

```bash
cd ~/.workbuddy/skills/nvidia-glm5-skill/scripts

~/.workbuddy/binaries/python/versions/3.13.12/python.exe glm5_query_v2.py "解释什么是量子计算"
```

### 示例2：代码生成

```bash
~/.workbuddy/binaries/python/versions/3.13.12/python.exe glm5_query_v2.py "用Python实现快速排序算法" --system "你是高级Python工程师，代码要包含注释"
```

### 示例3：流式输出（推荐）

```bash
~/.workbuddy/binaries/python/versions/3.13.12/python.exe glm5_query_v2.py "写一篇关于AI发展的文章" --stream
```

### 示例4：使用 OpenRouter（更稳定便宜）

```bash
# 先配置 OPENROUTER_API_KEY 在 .env 文件中
~/.workbuddy/binaries/python/versions/3.13.12/python.exe glm5_query_v2.py "生成代码" --openrouter --stream
```

---

## 📊 实用场景

### 场景1：文档分析

创建文件 `analyze_doc.py`:

```python
import os
from openai import OpenAI

# 读取 .env 文件
env_file = os.path.join(os.path.dirname(__file__), '.env')
if os.path.exists(env_file):
    with open(env_file, 'r') as f:
        for line in f:
            if '=' in line and not line.startswith('#'):
                key, value = line.strip().split('=', 1)
                os.environ[key] = value.strip()

# 初始化客户端
client = OpenAI(
    base_url="https://integrate.api.nvidia.com/v1",
    api_key=os.getenv("NVIDIA_API_KEY"),
    timeout=120.0
)

# 读取文档
with open("长文档.txt", "r", encoding="utf-8") as f:
    content = f.read()

# 分析文档
response = client.chat.completions.create(
    model="z-ai/glm-5.2",
    messages=[{"role": "user", "content": f"总结以下文档的核心观点：\n\n{content}"}],
    max_tokens=4096
)

print(response.choices[0].message.content)
```

### 场景2：批量处理

```bash
# 创建 prompts.txt，每行一个问题
~/.workbuddy/binaries/python/versions/3.13.12/python.exe batch_query.py prompts.txt
```

### 场景3：在 WorkBuddy 中使用

直接在对话中说：

```
用户：使用 nvidia-glm5 skill 帮我生成一段Python代码实现LRU缓存
```

WorkBuddy 会：
1. 识别你想使用这个 skill
2. 自动调用相应的脚本
3. 返回 GLM-5.2 的生成结果

---

## 🔧 故障排查

### 问题1：找不到 API Key

**错误**: `❌ 未设置 NVIDIA_API_KEY 环境变量或 .env 文件`

**解决**:
1. 检查 `.env` 文件是否在正确位置
2. 确认文件内容格式正确（不要有空格）
3. 或设置环境变量

### 问题2：Timeout

**错误**: `Timeout`

**解决**:
1. 检查网络连接
2. 尝试使用 OpenRouter
3. 使用代理或 VPN

### 问题3：Rate Limit

**错误**: `RateLimitError`

**解决**:
1. 等待 1-2 分钟
2. 升级到付费计划
3. 使用 OpenRouter

---

## 📚 文件结构

```
nvidia-glm5-skill/
├── SKILL.md              # Skill 定义
├── README.md             # 使用文档
├── .env                  # API Key 配置（你需要编辑这个文件）
├── .env.example          # 配置模板
└── scripts/
    ├── glm5_query.py     # 基础查询脚本
    ├── glm5_query_v2.py # 增强版（推荐）
    └── test_connection.py # 连接测试
```

---

## ✅ 快速检查清单

在开始前，请确认：

- [ ] ✅ Python 依赖已安装 (`pip install openai`)
- [ ] ✅ `.env` 文件已创建并填写了 API Key
- [ ] ✅ 运行了 `python glm5_query_v2.py --test` 并看到成功消息
- [ ] ✅ 可以正常调用 API

---

## 🎯 下一步建议

1. **立即测试** - 运行测试命令确认一切正常
2. **尝试示例** - 运行上面的示例命令熟悉使用
3. **集成到项目** - 在你的实际项目中使用 GLM-5.2
4. **考虑 OpenRouter** - 如果 NVIDIA 不稳定或太贵

---

## 📞 需要帮助？

如果遇到问题，请告诉我：
1. 完整的错误信息
2. 你运行的命令
3. 你的操作系统
4. 是否已设置 API Key

---

**创建日期**: 2026-07-06  
**最后更新**: 2026-07-06  
**版本**: 1.0.0
