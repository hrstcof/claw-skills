---
name: nvidia-glm5
description: 使用 NVIDIA API 调用 GLM-5.2 模型进行文本生成、代码生成、文档分析等任务
version: 1.0.0
author: WorkBuddy User
tags: [nvidia, glm-5.2, llm, api]
---

# NVIDIA GLM-5.2 Skill

通过 NVIDIA API 调用 Z.ai 的 GLM-5.2 旗舰大语言模型。

## 功能特性

- 🧠 **100万 token 上下文窗口** - 处理超长文档
- 💻 **卓越的编程能力** - SWE-bench Pro 62.1分
- 🤖 **强大的智能体能力** - 支持工具调用
- 🔗 **OpenAI 兼容接口** - 无缝迁移现有代码
- 📊 **推理能力** - HLE 40.5分, 支持思维链

## 环境要求

### 必需
- Python 3.8+
- `openai` Python SDK
- NVIDIA API Key (设置 `NVIDIA_API_KEY` 环境变量)

### 安装依赖
```bash
pip install openai python-dotenv
```

## 使用方法

### 1. 基础文本生成

```python
from openai import OpenAI
import os

client = OpenAI(
    base_url="https://integrate.api.nvidia.com/v1",
    api_key=os.getenv("NVIDIA_API_KEY")
)

response = client.chat.completions.create(
    model="z-ai/glm-5.2",
    messages=[{"role": "user", "content": "解释量子计算"}],
    max_tokens=2048
)

print(response.choices[0].message.content)
```

### 2. 使用脚本快速调用

```bash
# 基础用法
python scripts/glm5_query.py "你的问题"

# 带系统提示词
python scripts/glm5_query.py "你的问题" "你是一个Python专家"

# 指定温度和最大token数
python scripts/glm5_query.py "你的问题" "" 0.5 4096
```

### 3. 在 WorkBuddy 中使用

直接在对话中提到这个 skill：

```
用户：使用 nvidia-glm5 skill 帮我生成一段Python代码
```

## 配置

### 设置 API Key

**Windows (PowerShell):**
```powershell
$env:NVIDIA_API_KEY="nvapi-你的key"
```

**Windows (永久):**
```powershell
[System.Environment]::SetEnvironmentVariable('NVIDIA_API_KEY', 'nvapi-你的key', 'User')
```

**Linux/Mac:**
```bash
export NVIDIA_API_KEY="nvapi-你的key"
echo 'export NVIDIA_API_KEY="nvapi-你的key"' >> ~/.bashrc
```

## 参数说明

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `temperature` | 0.7 | 控制随机性 (0-2) |
| `top_p` | 1.0 | 核采样阈值 |
| `max_tokens` | 2048 | 最大输出token数 |
| `stream` | False | 是否流式输出 |
| `thinking_effort` | medium | 推理强度 (low/medium/high) |

## 示例场景

### 场景1：代码生成

```python
response = client.chat.completions.create(
    model="z-ai/glm-5.2",
    messages=[
        {"role": "system", "content": "你是高级Python开发工程师"},
        {"role": "user", "content": "实现快速排序算法"}
    ],
    temperature=0.2,
    max_tokens=4096
)
```

### 场景2：长文档分析

```python
with open("长文档.txt", "r", encoding="utf-8") as f:
    content = f.read()

response = client.chat.completions.create(
    model="z-ai/glm-5.2",
    messages=[{"role": "user", "content": f"总结以下文档：\n{content}"}],
    max_tokens=4096
)
```

### 场景3：工具调用

```python
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "获取天气",
            "parameters": {"type": "object", "properties": {...}}
        }
    }
]

response = client.chat.completions.create(
    model="z-ai/glm-5.2",
    messages=[{"role": "user", "content": "北京天气如何？"}],
    tools=tools
)
```

## 性能优化

### 1. 流式输出
```python
response = client.chat.completions.create(
    model="z-ai/glm-5.2",
    messages=[...],
    stream=True
)

for chunk in response:
    print(chunk.choices[0].delta.content, end="")
```

### 2. 批量处理
```python
from concurrent.futures import ThreadPoolExecutor

def process_prompt(prompt):
    response = client.chat.completions.create(...)
    return response.choices[0].message.content

prompts = ["问题1", "问题2", "问题3"]
with ThreadPoolExecutor(max_workers=5) as executor:
    results = list(executor.map(process_prompt, prompts))
```

## 限制与注意事项

- ⚠️ **免费层级有速率限制** - 请监控使用情况
- ⚠️ **API Key 保密** - 不要提交到版本控制
- ⚠️ **成本控制** - 使用OpenRouter可降低成本
- ⚠️ **网络要求** - 需要稳定访问 NVIDIA API

## 故障排查

### AuthenticationError
- 检查 `NVIDIA_API_KEY` 是否正确设置
- 验证 API Key 是否有效

### RateLimitError
- 等待后重试
- 考虑升级到付费计划
- 或使用第三方平台 (OpenRouter)

### Timeout
- 增加超时时间：`timeout=60.0`
- 检查网络连接

## 相关资源

- [NVIDIA Build 平台](https://build.nvidia.com/z-ai/glm-5.2)
- [GLM-5.2 HuggingFace](https://huggingface.co/zai-org/GLM-5.2)
- [技术报告](https://arxiv.org/abs/2602.15763)
- [Z.ai 官方文档](https://docs.z.ai/guides/llm/glm-5.2)

## 许可

- 模型：MIT License
- API服务：NVIDIA API Trial Terms of Service

---

**创建日期**: 2026-07-06  
**最后更新**: 2026-07-06
