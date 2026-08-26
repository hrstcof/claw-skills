#!/usr/bin/env python3
"""
NVIDIA GLM-5.2 查询脚本
通过 NVIDIA API 调用 GLM-5.2 模型
"""

import os
import sys
import json
from openai import OpenAI


def query_glm5(
    prompt: str,
    system_prompt: str = "",
    temperature: float = 0.7,
    max_tokens: int = 2048,
    stream: bool = False
) -> dict:
    """
    查询 GLM-5.2 模型
    
    Args:
        prompt: 用户提示词
        system_prompt: 系统提示词（可选）
        temperature: 温度参数 (0-2)
        max_tokens: 最大输出token数
        stream: 是否流式输出
        
    Returns:
        dict: 包含响应或错误的字典
    """
    
    # 检查 API Key
    api_key = os.getenv("NVIDIA_API_KEY")
    if not api_key:
        return {
            "success": False,
            "error": "❌ 未设置 NVIDIA_API_KEY 环境变量\n"
                    "请运行: export NVIDIA_API_KEY='nvapi-你的key'\n"
                    "或永久设置: echo \"export NVIDIA_API_KEY='nvapi-你的key'\" >> ~/.bashrc"
        }
    
    try:
        # 初始化客户端
        client = OpenAI(
            base_url="https://integrate.api.nvidia.com/v1",
            api_key=api_key,
            timeout=120.0  # 增加到 120 秒
        )
        
        # 构建消息
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        # 调用 API
        if stream:
            return stream_response(client, messages, temperature, max_tokens)
        else:
            return normal_response(client, messages, temperature, max_tokens)
        
    except Exception as e:
        return {
            "success": False,
            "error": f"❌ API 调用失败: {str(e)}\n\n"
                    f"常见解决方案:\n"
                    f"1. 检查 NVIDIA_API_KEY 是否正确\n"
                    f"2. 检查网络连接\n"
                    f"3. 确认是否超过速率限制"
        }


def normal_response(client, messages, temperature, max_tokens) -> dict:
    """普通响应（非流式）"""
    response = client.chat.completions.create(
        model="z-ai/glm-5.2",
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens,
        stream=False
    )
    
    return {
        "success": True,
        "response": response.choices[0].message.content,
        "model": "z-ai/glm-5.2",
        "usage": {
            "input_tokens": response.usage.prompt_tokens,
            "output_tokens": response.usage.completion_tokens,
            "total_tokens": response.usage.total_tokens
        }
    }


def stream_response(client, messages, temperature, max_tokens) -> dict:
    """流式响应"""
    print("🤖 GLM-5.2 回复中...\n", flush=True)
    
    response = client.chat.completions.create(
        model="z-ai/glm-5.2",
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens,
        stream=True
    )
    
    full_response = ""
    for chunk in response:
        if hasattr(chunk.choices[0].delta, 'content'):
            content = chunk.choices[0].delta.content
            if content:
                print(content, end="", flush=True)
                full_response += content
    
    print("\n", flush=True)
    
    return {
        "success": True,
        "response": full_response,
        "model": "z-ai/glm-5.2",
        "stream": True
    }


def main():
    """命令行接口"""
    
    # 显示帮助
    if len(sys.argv) < 2 or sys.argv[1] in ['-h', '--help', 'help']:
        print("""
NVIDIA GLM-5.2 查询工具
============================

用法:
  python glm5_query.py <prompt> [system_prompt] [temperature] [max_tokens] [--stream]

参数:
  prompt          用户提示词（必需）
  system_prompt   系统提示词（可选）
  temperature     温度参数 0-2（默认: 0.7）
  max_tokens     最大输出token数（默认: 2048）
  --stream       启用流式输出（可选）

示例:
  # 基础用法
  python glm5_query.py "解释量子计算"

  # 带系统提示词
  python glm5_query.py "生成快速排序代码" "你是Python专家"

  # 指定参数
  python glm5_query.py "写一首诗" "" 0.9 1024

  # 流式输出
  python glm5_query.py "长篇回复" "" 0.7 4096 --stream

环境变量:
  NVIDIA_API_KEY    NVIDIA API 密钥（必需）

获取 API Key:
  https://build.nvidia.com/z-ai/glm-5.2
        """)
        sys.exit(0)
    
    # 解析参数
    prompt = sys.argv[1]
    system_prompt = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith('--') else ""
    temperature = float(sys.argv[3]) if len(sys.argv) > 3 and not sys.argv[3].startswith('--') else 0.7
    max_tokens = int(sys.argv[4]) if len(sys.argv) > 4 and not sys.argv[4].startswith('--') else 2048
    stream = '--stream' in sys.argv
    
    # 调用 API
    if stream:
        query_glm5(prompt, system_prompt, temperature, max_tokens, stream=True)
    else:
        result = query_glm5(prompt, system_prompt, temperature, max_tokens, stream=False)
        
        if not result.get("success"):
            print(result.get("error"))
            sys.exit(1)
        
        # 输出结果
        print("🤖 GLM-5.2 回复:\n")
        print(result["response"])
        print("\n" + "="*50)
        
        # 显示使用情况
        if "usage" in result:
            usage = result["usage"]
            print(f"📊 Token 使用:")
            print(f"   输入: {usage['input_tokens']} tokens")
            print(f"   输出: {usage['output_tokens']} tokens")
            print(f"   总计: {usage['total_tokens']} tokens")


if __name__ == "__main__":
    main()
