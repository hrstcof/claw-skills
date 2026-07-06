#!/usr/bin/env python3
"""
NVIDIA / OpenRouter GLM-5.2 查询脚本 (Windows 编码修复版)
支持环境变量和 .env 文件配置
修复 Windows 控制台的 ASCII 编码问题
"""

import os
import sys
import json
import time
from pathlib import Path

# ============ Windows 编码修复 ============
# 修复 Windows 控制台无法显示中文的问题
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')
# ============================================

# 尝试加载 .env 文件
def load_env_file():
    """从 .env 文件加载环境变量"""
    env_file = Path(__file__).parent.parent / ".env"
    
    if env_file.exists():
        print(f"📄 找到 .env 文件: {env_file}")
        with open(env_file, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    key = key.strip()
                    value = value.strip().strip('"').strip("'")
                    os.environ[key] = value
                    print(f"   ✅ 加载: {key}")
        print()


load_env_file()


from openai import OpenAI


def create_client(use_openrouter=False, timeout=120.0):
    """创建 API 客户端"""
    
    if use_openrouter:
        # 使用 OpenRouter
        api_key = os.getenv("OPENROUTER_API_KEY")
        if not api_key:
            return None, "❌ 未设置 OPENROUTER_API_KEY 环境变量或 .env 文件"
        
        client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key,
            timeout=timeout
        )
        model = "z-ai/glm-5.2"
        provider = "OpenRouter"
        
    else:
        # 使用 NVIDIA
        api_key = os.getenv("NVIDIA_API_KEY")
        if not api_key:
            return None, "❌ 未设置 NVIDIA_API_KEY 环境变量或 .env 文件"
        
        client = OpenAI(
            base_url="https://integrate.api.nvidia.com/v1",
            api_key=api_key,
            timeout=timeout
        )
        model = "z-ai/glm-5.2"
        provider = "NVIDIA"
    
    return client, model, provider


def query_glm5(
    prompt: str,
    system_prompt: str = "",
    temperature: float = 0.7,
    max_tokens: int = 2048,
    stream: bool = False,
    use_openrouter: bool = False,
    max_retries: int = 3
) -> dict:
    """
    查询 GLM-5.2 模型（支持自动重试）
    """
    
    # 创建客户端
    result = create_client(use_openrouter)
    if len(result) == 2:
        return {"success": False, "error": result[1]}
    
    client, model, provider = result
    
    print(f"📡 使用 {provider} API")
    print(f"🤖 模型: {model}")
    print(f"⏱️  超时设置: 120 秒\n")
    
    # 构建消息
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": prompt})
    
    # 重试循环
    for attempt in range(max_retries):
        try:
            if stream:
                return stream_response(client, messages, temperature, max_tokens, model)
            else:
                return normal_response(client, messages, temperature, max_tokens, model)
                
        except Exception as e:
            error_msg = str(e)
            print(f"\n⚠️  尝试 {attempt + 1}/{max_retries} 失败")
            print(f"   错误: {error_msg}")
            
            if attempt < max_retries - 1:
                wait_time = 2 ** attempt  # 指数退避
                print(f"   {wait_time} 秒后重试...\n")
                time.sleep(wait_time)
            else:
                return {
                    "success": False,
                    "error": f"❌ 所有重试均失败\n最后错误: {error_msg}\n\n"
                            f"建议：\n"
                            f"1. 检查网络连接\n"
                            f"2. 尝试使用 OpenRouter (便宜且稳定)\n"
                            f"3. 检查 API Key 是否有效\n"
                            f"4. 如果使用代理，请确认代理设置"
                }
    
    return {"success": False, "error": "未知错误"}


def normal_response(client, messages, temperature, max_tokens, model):
    """普通响应（非流式）"""
    print("🚀 正在调用 API...\n", flush=True)
    
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens,
        stream=False
    )
    
    print("✅ 响应成功！\n", flush=True)
    
    return {
        "success": True,
        "response": response.choices[0].message.content,
        "model": model,
        "usage": {
            "input_tokens": response.usage.prompt_tokens,
            "output_tokens": response.usage.completion_tokens,
            "total_tokens": response.usage.total_tokens
        }
    }


def stream_response(client, messages, temperature, max_tokens, model):
    """流式响应"""
    print("🚀 正在调用 API (流式)...\n", flush=True)
    print("🤖 GLM-5.2 回复中...\n", flush=True)
    
    response = client.chat.completions.create(
        model=model,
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
                # Windows 编码修复：强制 flush
                sys.stdout.write(content)
                sys.stdout.flush()
                full_response += content
    
    print("\n\n✅ 响应完成！\n", flush=True)
    
    return {
        "success": True,
        "response": full_response,
        "model": model,
        "stream": True
    }


def test_connection(use_openrouter=False):
    """测试 API 连接"""
    print("🧪 NVIDIA / OpenRouter API 连接测试")
    print("=" * 60)
    
    result = create_client(use_openrouter)
    if len(result) == 2:
        print(result[1])
        return False
    
    client, model, provider = result
    
    print(f"✅ 找到 API Key ({provider})")
    print(f"🤖 模型: {model}")
    print(f"\n📡 正在连接 {provider} API...")
    
    try:
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": "用一句话介绍你自己"}],
            max_tokens=100,
            stream=False
        )
        
        print("\n" + "=" * 60)
        print("✅ API 连接成功！")
        print("=" * 60)
        print(f"\n🤖 GLM-5.2 回复:")
        print(response.choices[0].message.content)
        
        print(f"\n📊 Token 使用情况:")
        print(f"   输入: {response.usage.prompt_tokens} tokens")
        print(f"   输出: {response.usage.completion_tokens} tokens")
        print(f"   总计: {response.usage.total_tokens} tokens")
        
        print(f"\n🎉 测试通过！你现在可以正常使用 GLM-5.2 了。")
        return True
        
    except Exception as e:
        print(f"\n❌ API 连接失败!")
        print(f"\n错误类型: {type(e).__name__}")
        print(f"错误信息: {str(e)}")
        return False


def main():
    """命令行接口"""
    
    # 检查是否为测试模式
    if len(sys.argv) == 2 and sys.argv[1] == "--test":
        use_openrouter = "--openrouter" in sys.argv
        success = test_connection(use_openrouter)
        sys.exit(0 if success else 1)
    
    # 显示帮助
    if len(sys.argv) < 2 or sys.argv[1] in ['-h', '--help', 'help']:
        print("""
NVIDIA / OpenRouter GLM-5.2 查询工具 (Windows 编码修复版)
====================================================================

用法:
  python glm5_query_v3.py <prompt> [options]

参数:
  prompt               用户提示词（必需）
  
选项:
  --system <text>     系统提示词
  --temperature <num>  温度参数 0-2（默认: 0.7）
  --max-tokens <num>  最大输出token数（默认: 2048）
  --stream             启用流式输出
  --openrouter        使用 OpenRouter API（推荐）
  --test              测试 API 连接
  --test --openrouter 测试 OpenRouter 连接
  --help, -h          显示帮助

示例:
  # 测试连接
  python glm5_query_v3.py --test
  python glm5_query_v3.py --test --openrouter

  # 基础用法
  python glm5_query_v3.py "解释量子计算"

  # 使用 OpenRouter (更稳定且便宜)
  python glm5_query_v3.py "生成代码" --openrouter

  # 流式输出
  python glm5_query_v3.py "写文章" --stream --openrouter

配置文件:
  可以在 skill 根目录创建 .env 文件:
    NVIDIA_API_KEY=nvapi-你的key
    OPENROUTER_API_KEY=sk-or-v1-你的key

环境变量:
  NVIDIA_API_KEY       NVIDIA API 密钥
  OPENROUTER_API_KEY  OpenRouter API 密钥

获取 API Key:
  NVIDIA:      https://build.nvidia.com/z-ai/glm-5.2
  OpenRouter:   https://openrouter.ai/models/z-ai/glm-5.2

价格对比 (每100万token):
  NVIDIA:      $1.40 输入 / $4.40 输出
  OpenRouter:   $0.56 输入 / $1.76 输出  (便宜 60%+)

编码问题修复:
  如果看到 'ascii' codec can't encode 错误，
  这个脚本已经自动修复了 Windows 控制台编码问题。
        """)
        sys.exit(0)
    
    # 解析参数（简化版）
    prompt = sys.argv[1]
    system_prompt = ""
    temperature = 0.7
    max_tokens = 2048
    stream = False
    use_openrouter = False
    
    # 简单参数解析
    i = 2
    while i < len(sys.argv):
        if sys.argv[i] == "--system" and i + 1 < len(sys.argv):
            system_prompt = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == "--temperature" and i + 1 < len(sys.argv):
            temperature = float(sys.argv[i + 1])
            i += 2
        elif sys.argv[i] == "--max-tokens" and i + 1 < len(sys.argv):
            max_tokens = int(sys.argv[i + 1])
            i += 2
        elif sys.argv[i] == "--stream":
            stream = True
            i += 1
        elif sys.argv[i] == "--openrouter":
            use_openrouter = True
            i += 1
        else:
            i += 1
    
    # 调用 API
    if stream:
        query_glm5(prompt, system_prompt, temperature, max_tokens, stream=True, use_openrouter=use_openrouter)
    else:
        result = query_glm5(prompt, system_prompt, temperature, max_tokens, stream=False, use_openrouter=use_openrouter)
        
        if not result.get("success"):
            print(result.get("error"))
            sys.exit(1)
        
        # 输出结果
        print("🤖 GLM-5.2 回复:\n")
        print(result["response"])
        print("\n" + "=" * 60)
        
        # 显示使用情况
        if "usage" in result:
            usage = result["usage"]
            print(f"📊 Token 使用:")
            print(f"   输入: {usage['input_tokens']} tokens")
            print(f"   输出: {usage['output_tokens']} tokens")
            print(f"   总计: {usage['total_tokens']} tokens")


if __name__ == "__main__":
    main()
