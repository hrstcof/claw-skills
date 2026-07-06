#!/usr/bin/env python3
"""
NVIDIA GLM-5.2 查询工具 - 终极编码修复版
完全避免 Windows PowerShell 编码问题
"""

import os
import sys
import json
import argparse
from datetime import datetime

# ============================================================
# 终极编码修复 - 必须在导入其他模块之前执行
# ============================================================

# 强制设置标准输出/错误为 UTF-8
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

# 设置环境变量（影响子进程）
os.environ['PYTHONIOENCODING'] = 'utf-8'
os.environ['PYTHONLEGACYWINDOWSSTDIO'] = '0'

# 现在可以安全导入其他模块
from openai import OpenAI
from dotenv import load_dotenv


def safe_print(msg, file=None):
    """安全打印 - 避免编码错误"""
    if file is None:
        file = sys.stdout
    
    try:
        # 尝试直接打印
        print(msg, file=file)
    except UnicodeEncodeError:
        # 如果失败，转换为 ASCII 安全的表示
        safe_msg = msg.encode('ascii', errors='replace').decode('ascii')
        print(safe_msg, file=file)


def load_config():
    """加载配置"""
    # 查找 .env 文件
    script_dir = os.path.dirname(os.path.abspath(__file__))
    skill_dir = os.path.dirname(script_dir)
    env_path = os.path.join(skill_dir, '.env')
    
    if os.path.exists(env_path):
        load_dotenv(env_path)
        safe_print(f"[INFO] Loaded .env file: {env_path}")
    
    # 获取 API Keys
    nvidia_key = os.getenv('NVIDIA_API_KEY')
    openrouter_key = os.getenv('OPENROUTER_API_KEY')
    
    return {
        'nvidia_key': nvidia_key,
        'openrouter_key': openrouter_key
    }


def query_glm5(prompt, system_prompt="", api="nvidia", 
               temperature=0.7, max_tokens=2048, 
               stream=False, save=False):
    """
    查询 GLM-5.2
    
    Args:
        prompt: 用户提示词
        system_prompt: 系统提示词
        api: API 类型 (nvidia/openrouter)
        temperature: 温度参数
        max_tokens: 最大 token 数
        stream: 是否流式输出
        save: 是否保存响应到文件
    """
    
    # 加载配置
    config = load_config()
    
    # 选择 API
    if api == "openrouter":
        api_key = config['openrouter_key']
        base_url = "https://openrouter.ai/api/v1"
        api_name = "OpenRouter"
    else:
        api_key = config['nvidia_key']
        base_url = "https://integrate.api.nvidia.com/v1"
        api_name = "NVIDIA"
    
    if not api_key:
        safe_print(f"[ERROR] No API key found for {api_name}")
        safe_print(f"[INFO] Please set {api.upper()}_API_KEY in .env file")
        return None
    
    safe_print(f"[INFO] Using {api_name} API")
    safe_print(f"[INFO] Model: z-ai/glm-5.2")
    
    try:
        # 初始化客户端
        client = OpenAI(
            base_url=base_url,
            api_key=api_key,
            timeout=120.0
        )
        
        # 构建消息
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        safe_print(f"[INFO] Sending request...")
        
        if stream:
            # 流式输出
            safe_print(f"[INFO] Streaming response...")
            
            response = client.chat.completions.create(
                model="z-ai/glm-5.2",
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=True
            )
            
            # 收集完整响应
            full_response = ""
            
            for chunk in response:
                if hasattr(chunk.choices[0].delta, 'content'):
                    content = chunk.choices[0].delta.content
                    if content:
                        full_response += content
                        # 使用 safe_print 避免编码错误
                        safe_print(content, end="", file=sys.stderr)
            
            safe_print("", file=sys.stderr)
            
            result = {
                "success": True,
                "response": full_response,
                "api": api_name
            }
            
        else:
            # 非流式
            safe_print(f"[INFO] Waiting for response...")
            
            response = client.chat.completions.create(
                model="z-ai/glm-5.2",
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=False
            )
            
            result = {
                "success": True,
                "response": response.choices[0].message.content,
                "usage": {
                    "input_tokens": response.usage.prompt_tokens,
                    "output_tokens": response.usage.completion_tokens,
                    "total_tokens": response.usage.total_tokens
                },
                "api": api_name
            }
            
            # 显示 token 使用
            if "usage" in result:
                safe_print(f"[INFO] Token usage:")
                safe_print(f"  Input: {result['usage']['input_tokens']}")
                safe_print(f"  Output: {result['usage']['output_tokens']}")
                safe_print(f"  Total: {result['usage']['total_tokens']}")
        
        # 保存响应到文件
        if save and result.get("success"):
            save_response_to_file(result["response"], prompt)
        
        return result
        
    except Exception as e:
        safe_print(f"[ERROR] API request failed!")
        safe_print(f"[ERROR] Error type: {type(e).__name__}")
        
        # 安全地打印错误信息
        error_msg = str(e)
        try:
            safe_print(f"[ERROR] Error message: {error_msg}")
        except:
            safe_print(f"[ERROR] Error message: [Cannot display - encoding issue]")
        
        return {
            "success": False,
            "error": str(e),
            "error_type": type(e).__name__
        }


def save_response_to_file(response, prompt):
    """保存响应到文件（UTF-8 编码）"""
    try:
        # 生成文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"glm5_response_{timestamp}.txt"
        
        # 保存到脚本目录
        script_dir = os.path.dirname(os.path.abspath(__file__))
        filepath = os.path.join(script_dir, filename)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write("=" * 80 + "\n")
            f.write("GLM-5.2 Response\n")
            f.write("=" * 80 + "\n\n")
            f.write(f"Prompt: {prompt}\n\n")
            f.write("Response:\n")
            f.write(response)
            f.write("\n\n" + "=" * 80)
        
        safe_print(f"[INFO] Response saved to: {filename}")
        safe_print(f"[INFO] Open this file to see the full response")
        
    except Exception as e:
        safe_print(f"[WARNING] Failed to save response: {e}")


def test_connection(api="nvidia"):
    """测试 API 连接"""
    safe_print("=" * 60)
    safe_print("[TEST] NVIDIA / OpenRouter API Connection Test")
    safe_print("=" * 60)
    
    config = load_config()
    
    if api == "openrouter":
        api_key = config['openrouter_key']
        api_name = "OpenRouter"
    else:
        api_key = config['nvidia_key']
        api_name = "NVIDIA"
    
    if not api_key:
        safe_print(f"[ERROR] No API key found for {api_name}")
        safe_print(f"[INFO] Please set {api.upper()}_API_KEY in .env file")
        return False
    
    safe_print(f"[INFO] API Key found ({api_name})")
    safe_print(f"[INFO] Model: z-ai/glm-5.2")
    safe_print(f"[INFO] Connecting to {api_name} API...")
    
    result = query_glm5(
        prompt="Reply with: OK",
        system_prompt="You are a helpful assistant",
        api=api,
        temperature=0.1,
        max_tokens=50,
        stream=False,
        save=True
    )
    
    if result and result.get("success"):
        safe_print("")
        safe_print("=" * 60)
        safe_print("[SUCCESS] API connection successful!")
        safe_print("=" * 60)
        safe_print("[INFO] Test response saved to file")
        safe_print("[SUCCESS] Test passed! You can now use GLM-5.2.")
        return True
    else:
        safe_print("")
        safe_print("[ERROR] Test failed!")
        return False


def main():
    """命令行接口"""
    parser = argparse.ArgumentParser(
        description="Query GLM-5.2 via NVIDIA or OpenRouter API",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python glm5_query_v5.py --test                          # Test connection
  python glm5_query_v5.py "Explain AI"                    # Basic query
  python glm5_query_v5.py "Write code" --stream --save    # Stream + save
  python glm5_query_v5.py "Hello" --api openrouter        # Use OpenRouter
        """
    )
    
    parser.add_argument("prompt", nargs="?", help="Prompt for GLM-5.2")
    parser.add_argument("--system", "-s", default="", help="System prompt")
    parser.add_argument("--api", "-a", choices=["nvidia", "openrouter"], 
                       default="nvidia", help="API to use")
    parser.add_argument("--temperature", "-t", type=float, default=0.7, 
                       help="Temperature (0-2)")
    parser.add_argument("--max-tokens", "-m", type=int, default=2048, 
                       help="Max tokens")
    parser.add_argument("--stream", action="store_true", 
                       help="Stream output")
    parser.add_argument("--save", action="store_true", 
                       help="Save response to file")
    parser.add_argument("--test", action="store_true", 
                       help="Test connection")
    
    args = parser.parse_args()
    
    # 测试模式
    if args.test:
        success = test_connection(args.api)
        sys.exit(0 if success else 1)
    
    # 需要 prompt
    if not args.prompt:
        parser.print_help()
        sys.exit(1)
    
    # 查询
    result = query_glm5(
        prompt=args.prompt,
        system_prompt=args.system,
        api=args.api,
        temperature=args.temperature,
        max_tokens=args.max_tokens,
        stream=args.stream,
        save=args.save or not args.stream  # 非流式默认保存
    )
    
    if result and result.get("success"):
        # 非流式且需要保存到文件（已经保存）
        if not args.stream and args.save:
            pass  # 已经保存
        elif not args.stream:
            # 显示在控制台（可能编码错误）
            safe_print("\nResponse:")
            safe_print(result["response"])
        
        sys.exit(0)
    else:
        sys.exit(1)


if __name__ == "__main__":
    main()
