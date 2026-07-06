#!/usr/bin/env python3
"""
测试 NVIDIA API 连接

使用方法：
1. 设置环境变量：export NVIDIA_API_KEY="nvapi-你的key"
2. 运行脚本：python test_connection.py
"""

import os
import sys

try:
    from openai import OpenAI
except ImportError:
    print("❌ 未找到 openai 模块")
    print("请运行: pip install openai")
    sys.exit(1)


def test_connection():
    """测试 API 连接"""
    
    print("🧪 NVIDIA API 连接测试")
    print("="*50)
    
    # 检查 API Key
    api_key = os.getenv("NVIDIA_API_KEY")
    if not api_key:
        print("❌ 未设置 NVIDIA_API_KEY 环境变量\n")
        print("请先设置 API Key:")
        print("  # Linux/Mac")
        print("  export NVIDIA_API_KEY='nvapi-你的key'\n")
        print("  # Windows PowerShell")
        print("  $env:NVIDIA_API_KEY='nvapi-你的key'\n")
        print("  # 永久设置 (Linux/Mac)")
        print("  echo \"export NVIDIA_API_KEY='nvapi-你的key'\" >> ~/.bashrc")
        return False
    
    # 隐藏部分 Key 用于显示
    masked_key = api_key[:10] + "..." + api_key[-5:] if len(api_key) > 20 else "***"
    print(f"✅ 找到 API Key: {masked_key}")
    
    try:
        # 初始化客户端
        print("\n📡 正在连接 NVIDIA API...")
        client = OpenAI(
            base_url="https://integrate.api.nvidia.com/v1",
            api_key=api_key,
            timeout=120.0  # 增加到 120 秒
        )
        
        # 测试简单请求
        print("🚀 正在调用 GLM-5.2...")
        response = client.chat.completions.create(
            model="z-ai/glm-5.2",
            messages=[{"role": "user", "content": "用一句话介绍你自己"}],
            max_tokens=100,
            stream=False
        )
        
        # 显示结果
        print("\n" + "="*50)
        print("✅ API 连接成功！")
        print("="*50)
        print(f"\n🤖 GLM-5.2 回复:")
        print(response.choices[0].message.content)
        
        print(f"\n📊 Token 使用情况:")
        print(f"   输入 tokens: {response.usage.prompt_tokens}")
        print(f"   输出 tokens: {response.usage.completion_tokens}")
        print(f"   总计 tokens: {response.usage.total_tokens}")
        
        print("\n🎉 测试通过！你现在可以正常使用 NVIDIA GLM-5.2 了。")
        return True
        
    except Exception as e:
        print(f"\n❌ API 连接失败!")
        print(f"\n错误类型: {type(e).__name__}")
        print(f"错误信息: {str(e)}")
        print("\n常见解决方案:")
        print("1. 检查 NVIDIA_API_KEY 是否正确")
        print("2. 检查网络连接")
        print("3. 确认 API Key 是否有效")
        print("4. 检查是否超过速率限制")
        print("5. 如果使用代理，请确认代理设置")
        return False


if __name__ == "__main__":
    success = test_connection()
    sys.exit(0 if success else 1)
