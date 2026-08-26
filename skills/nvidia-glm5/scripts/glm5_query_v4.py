#!/usr/bin/env python3
"""
NVIDIA / OpenRouter GLM-5.2 查询脚本 (完全避免编码问题版)
- 自动检测编码问题
- 支持保存到文件
- 避免直接在控制台输出中文
"""

import os
import sys
import json
import time
from pathlib import Path
from datetime import datetime

# =========== 编码安全处理 ===========
def safe_print(*args, **kwargs):
    """安全的 print 函数，避免编码错误"""
    try:
        print(*args, **kwargs)
    except UnicodeEncodeError:
        # 如果控制台无法显示，保存到文件
        msg = " ".join(str(arg) for arg in args)
        log_to_file(msg)
        # 输出英文提示
        print("[Output saved to file - encoding issue with console]")

def log_to_file(msg, filename="glm5_output.log"):
    """将消息保存到文件"""
    with open(filename, "a", encoding="utf-8") as f:
        f.write(msg + "\n")

# ============================================


# 尝试加载 .env 文件
def load_env_file():
    """从 .env 文件加载环境变量"""
    env_file = Path(__file__).parent.parent / ".env"
    
    if env_file.exists():
        safe_print(f"[INFO] Found .env file: {env_file}")
        with open(env_file, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    key = key.strip()
                    value = value.strip().strip('"').strip("'")
                    os.environ[key] = value
                    safe_print(f"[INFO] Loaded: {key}")
        safe_print("")


load_env_file()


from openai import OpenAI


def create_client(use_openrouter=False, timeout=120.0):
    """创建 API 客户端"""
    
    if use_openrouter:
        api_key = os.getenv("OPENROUTER_API_KEY")
        if not api_key:
            return None, "ERROR: OPENROUTER_API_KEY not set"
        
        client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=api_key,
            timeout=timeout
        )
        model = "z-ai/glm-5.2"
        provider = "OpenRouter"
        
    else:
        api_key = os.getenv("NVIDIA_API_KEY")
        if not api_key:
            return None, "ERROR: NVIDIA_API_KEY not set"
        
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
    save_to_file: bool = False,
    max_retries: int = 3
) -> dict:
    """
    查询 GLM-5.2 模型
    """
    
    result = create_client(use_openrouter)
    if len(result) == 2:
        return {"success": False, "error": result[1]}
    
    client, model, provider = result
    
    safe_print(f"[INFO] Using {provider} API")
    safe_print(f"[INFO] Model: {model}")
    safe_print(f"[INFO] Timeout: 120s\n")
    
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.append({"role": "user", "content": prompt})
    
    for attempt in range(max_retries):
        try:
            if stream:
                return stream_response(client, messages, temperature, max_tokens, model, save_to_file)
            else:
                return normal_response(client, messages, temperature, max_tokens, model, save_to_file)
                
        except Exception as e:
            error_msg = str(e)
            safe_print(f"\n[WARN] Attempt {attempt + 1}/{max_retries} failed")
            safe_print(f"       Error: {error_msg}")
            
            if attempt < max_retries - 1:
                wait_time = 2 ** attempt
                safe_print(f"       Retrying in {wait_time}s...\n")
                time.sleep(wait_time)
            else:
                return {
                    "success": False,
                    "error": f"ERROR: All retries failed\nLast error: {error_msg}"
                }
    
    return {"success": False, "error": "Unknown error"}


def normal_response(client, messages, temperature, max_tokens, model, save_to_file):
    """普通响应"""
    safe_print("[INFO] Calling API...\n")
    
    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens,
        stream=False
    )
    
    safe_print("[SUCCESS] Response received!\n")
    
    result = {
        "success": True,
        "response": response.choices[0].message.content,
        "model": model,
        "usage": {
            "input_tokens": response.usage.prompt_tokens,
            "output_tokens": response.usage.completion_tokens,
            "total_tokens": response.usage.total_tokens
        }
    }
    
    # 保存到文件（避免编码问题）
    if save_to_file:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"glm5_response_{timestamp}.txt"
        with open(filename, "w", encoding="utf-8") as f:
            f.write(result["response"])
        safe_print(f"[INFO] Response saved to: {filename}")
    
    return result


def stream_response(client, messages, temperature, max_tokens, model, save_to_file):
    """流式响应"""
    safe_print("[INFO] Calling API (streaming)...\n")
    safe_print("[OUTPUT] GLM-5.2 response:\n")
    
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
                # 尝试输出到控制台
                try:
                    sys.stdout.write(content)
                    sys.stdout.flush()
                except UnicodeEncodeError:
                    pass  # 忽略控制台的编码错误
                full_response += content
    
    safe_print("\n\n[SUCCESS] Response complete!\n")
    
    # 保存到文件
    if save_to_file or True:  # 总是保存
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"glm5_response_{timestamp}.txt"
        with open(filename, "w", encoding="utf-8") as f:
            f.write(full_response)
        safe_print(f"[INFO] Response saved to: {filename}")
        safe_print(f"[INFO] Open this file to see the full response")
    
    return {
        "success": True,
        "response": full_response,
        "model": model,
        "stream": True,
        "output_file": filename
    }


def test_connection(use_openrouter=False):
    """测试 API 连接"""
    safe_print("=" * 60)
    safe_print("[TEST] NVIDIA / OpenRouter API Connection Test")
    safe_print("=" * 60)
    
    result = create_client(use_openrouter)
    if len(result) == 2:
        safe_print(result[1])
        return False
    
    client, model, provider = result
    
    safe_print(f"[INFO] API Key found ({provider})")
    safe_print(f"[INFO] Model: {model}")
    safe_print(f"\n[INFO] Connecting to {provider} API...")
    
    try:
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": "Introduce yourself in one sentence"}],
            max_tokens=100,
            stream=False
        )
        
        safe_print("\n" + "=" * 60)
        safe_print("[SUCCESS] API connection successful!")
        safe_print("=" * 60)
        
        # 响应内容保存到文件（避免编码问题）
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"glm5_test_response_{timestamp}.txt"
        with open(filename, "w", encoding="utf-8") as f:
            f.write("GLM-5.2 Response:\n\n")
            f.write(response.choices[0].message.content)
            f.write(f"\n\nToken usage:\n")
            f.write(f"  Input: {response.usage.prompt_tokens} tokens\n")
            f.write(f"  Output: {response.usage.completion_tokens} tokens\n")
            f.write(f"  Total: {response.usage.total_tokens} tokens\n")
        
        safe_print(f"\n[INFO] Test response saved to: {filename}")
        safe_print(f"[INFO] Open this file to see the model's response")
        safe_print(f"\n[SUCCESS] Test passed! You can now use GLM-5.2.")
        return True
        
    except Exception as e:
        safe_print(f"\n[ERROR] API connection failed!")
        safe_print(f"\nError: {str(e)}")
        return False


def main():
    """命令行接口"""
    
    if len(sys.argv) == 2 and sys.argv[1] == "--test":
        use_openrouter = "--openrouter" in sys.argv
        success = test_connection(use_openrouter)
        sys.exit(0 if success else 1)
    
    if len(sys.argv) < 2 or sys.argv[1] in ['-h', '--help', 'help']:
        print("""
NVIDIA / OpenRouter GLM-5.2 Query Tool (Encoding-Safe Version)
====================================================================

Usage:
  python glm5_query_v4.py <prompt> [options]

Options:
  --system <text>     System prompt
  --temperature <num>  Temperature 0-2 (default: 0.7)
  --max-tokens <num>  Max output tokens (default: 2048)
  --stream             Enable streaming output
  --save               Save response to file
  --openrouter        Use OpenRouter API
  --test               Test API connection
  --help, -h          Show help

Examples:
  # Test connection
  python glm5_query_v4.py --test

  # Basic usage (response saved to file automatically)
  python glm5_query_v4.py "Explain quantum computing" --save

  # Streaming output
  python glm5_query_v4.py "Write an article" --stream --save

Config file:
  Create .env file in skill root:
    NVIDIA_API_KEY=nvapi-your-key
    OPENROUTER_API_KEY=sk-or-v1-your-key

Environment variables:
  NVIDIA_API_KEY       NVIDIA API key
  OPENROUTER_API_KEY  OpenRouter API key

Get API Key:
  NVIDIA:      https://build.nvidia.com/z-ai/glm-5.2
  OpenRouter:   https://openrouter.ai/models/z-ai/glm-5.2

Price comparison (per 1M tokens):
  NVIDIA:      $1.40 input / $4.40 output
  OpenRouter:   $0.56 input / $1.76 output  (60%+ cheaper)
        """)
        sys.exit(0)
    
    # Parse arguments
    prompt = sys.argv[1]
    system_prompt = ""
    temperature = 0.7
    max_tokens = 2048
    stream = False
    use_openrouter = False
    save_to_file = False
    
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
        elif sys.argv[i] == "--save":
            save_to_file = True
            i += 1
        else:
            i += 1
    
    # Always save to file to avoid encoding issues
    save_to_file = True
    
    result = query_glm5(
        prompt, system_prompt, temperature, max_tokens,
        stream=stream, use_openrouter=use_openrouter,
        save_to_file=save_to_file
    )
    
    if not result.get("success"):
        print(result.get("error"))
        sys.exit(1)
    

if __name__ == "__main__":
    main()
