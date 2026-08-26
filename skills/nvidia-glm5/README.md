# NVIDIA GLM-5.2 Skill for WorkBuddy

## 快速开始

### 1. 获取 API Key

1. 访问 https://build.nvidia.com/z-ai/glm-5.2
2. 注册/登录账号
3. 点击 "Get API Key"
4. 复制 API Key (格式: `nvapi-...`)

### 2. 设置 API Key

**Windows (PowerShell):**
```powershell
$env:NVIDIA_API_KEY="nvapi-你的key"
```

**Windows (永久设置):**
```powershell
[System.Environment]::SetEnvironmentVariable('NVIDIA_API_KEY', 'nvapi-你的key', 'User')
```

**Linux/Mac:**
```bash
export NVIDIA_API_KEY="nvapi-你的key"
echo 'export NVIDIA_API_KEY="nvapi-你的key"' >> ~/.bashrc
```

### 3. 安装依赖

```bash
pip install openai python-dotenv
```

### 4. 测试连接

```bash
python scripts/test_connection.py
```

### 5. 使用

**命令行:**
```bash
python scripts/glm5_query.py "解释量子计算"
```

**在 WorkBuddy 中:**
```
用户: 使用 nvidia-glm5 skill 帮我生成Python代码
```

## 文件结构

```
nvidia-glm5-skill/
├── SKILL.md              # Skill 定义文件
├── README.md             # 本文件
└── scripts/
    ├── glm5_query.py     # 主查询脚本
    └── test_connection.py # 连接测试脚本
```

## 示例

### 基础对话

```bash
python scripts/glm5_query.py "什么是机器学习"
```

### 代码生成

```bash
python scripts/glm5_query.py "用Python实现快速排序" "你是高级Python工程师" 0.2 4096
```

### 流式输出

```bash
python scripts/glm5_query.py "写一篇关于AI的文章" "" 0.7 8192 --stream
```

### 长文档分析

```python
import os
from openai import OpenAI

client = OpenAI(
    base_url="https://integrate.api.nvidia.com/v1",
    api_key=os.getenv("NVIDIA_API_KEY")
)

with open("长文档.txt", "r", encoding="utf-8") as f:
    content = f.read()

response = client.chat.completions.create(
    model="z-ai/glm-5.2",
    messages=[{"role": "user", "content": f"总结以下文档:\n\n{content}"}],
    max_tokens=4096
)

print(response.choices[0].message.content)
```

## 参数调优

| 场景 | temperature | top_p | 说明 |
|------|-------------|-------|------|
| 代码生成 | 0.2-0.4 | 0.9 | 确定性高 |
| 技术文档 | 0.3-0.5 | 0.9 | 准确性高 |
| 创意写作 | 0.8-1.2 | 0.95 | 多样性高 |
| 聊天对话 | 0.7 | 0.9 | 平衡 |

## 故障排查

### 问题1: AuthenticationError

**原因**: API Key 错误

**解决**:
```bash
# 验证 Key 是否设置
echo $NVIDIA_API_KEY  # Linux/Mac
echo %NVIDIA_API_KEY%  # Windows
```

### 问题2: RateLimitError

**原因**: 超过速率限制

**解决**:
- 等待 1 分钟后重试
- 升级到付费计划
- 使用 OpenRouter (更便宜)

### 问题3: Timeout

**原因**: 网络问题

**解决**:
```python
client = OpenAI(
    base_url="...",
    api_key="...",
    timeout=120.0  # 增加超时时间
)
```

## 成本优化

### 使用 OpenRouter (便宜 60%+)

```python
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key="sk-or-v1-..."  # OpenRouter API Key
)

response = client.chat.completions.create(
    model="z-ai/glm-5.2",
    messages=[...]
)
```

**价格对比 (每100万token):**
- NVIDIA: $1.40 输入 / $4.40 输出
- OpenRouter: $0.56 输入 / $1.76 输出

## 高级功能

### 工具调用 (Tool Use)

```python
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "获取指定城市的天气",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {"type": "string", "description": "城市名称"}
                },
                "required": ["city"]
            }
        }
    }
]

response = client.chat.completions.create(
    model="z-ai/glm-5.2",
    messages=[{"role": "user", "content": "北京天气怎么样？"}],
    tools=tools,
    tool_choice="auto"
)

# 处理工具调用
if response.choices[0].message.tool_calls:
    tool_call = response.choices[0].message.tool_calls[0]
    print(f"需要调用工具: {tool_call.function.name}")
```

### 思维链推理

```python
response = client.chat.completions.create(
    model="z-ai/glm-5.2",
    messages=[{"role": "user", "content": "证明哥德尔不完备定理"}],
    extra_body={
        "thinking_effort": "high"  # low/medium/high
    }
)
```

## 相关资源

- [NVIDIA Build 平台](https://build.nvidia.com/z-ai/glm-5.2)
- [GLM-5.2 技术报告](https://arxiv.org/abs/2602.15763)
- [Z.ai 官方文档](https://docs.z.ai/guides/llm/glm-5.2)
- [OpenRouter 价格对比](https://openrouter.ai/models/z-ai/glm-5.2)

## 支持

遇到问题？
1. 查看 [NVIDIA API 文档](https://docs.api.nvidia.com/)
2. 检查 [GitHub Issues](https://github.com/zai-org/GLM-5/issues)
3. 在 WorkBuddy 中询问

---

**创建日期**: 2026-07-06  
**版本**: 1.0.0  
**作者**: WorkBuddy User
