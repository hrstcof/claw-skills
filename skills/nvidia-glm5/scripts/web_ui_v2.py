#!/usr/bin/env python3
"""
GLM-5.2 Web UI - 使用 Gradio 创建的友好界面 (兼容 Gradio 6.0+)

功能：
- 💬 聊天界面
- 🎛️ 参数调节（temperature, max_tokens）
- 📊 Token 使用统计
- 🌐 支持 NVIDIA 和 OpenRouter API
- 🌊 流式输出
"""

import os
import sys
import gradio as gr
from openai import OpenAI
from dotenv import load_dotenv

# 加载配置
script_dir = os.path.dirname(os.path.abspath(__file__))
skill_dir = os.path.dirname(script_dir)
env_path = os.path.join(skill_dir, '.env')

if os.path.exists(env_path):
    load_dotenv(env_path)
    print(f"✅ Loaded config from: {env_path}")

# 获取 API Keys
NVIDIA_API_KEY = os.getenv('NVIDIA_API_KEY')
OPENROUTER_API_KEY = os.getenv('OPENROUTER_API_KEY')


def get_client(api_choice):
    """获取 OpenAI 客户端"""
    if api_choice == "OpenRouter":
        if not OPENROUTER_API_KEY:
            return None, "❌ OpenRouter API Key 未配置"
        client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=OPENROUTER_API_KEY,
            timeout=120.0
        )
        return client, "✅ 使用 OpenRouter API"
    else:
        if not NVIDIA_API_KEY:
            return None, "❌ NVIDIA API Key 未配置"
        client = OpenAI(
            base_url="https://integrate.api.nvidia.com/v1",
            api_key=NVIDIA_API_KEY,
            timeout=120.0
        )
        return client, "✅ 使用 NVIDIA API"


def chat(user_input, history, api_choice, system_prompt, temperature, max_tokens, stream):
    """聊天函数"""
    
    # 获取客户端
    client, status_msg = get_client(api_choice)
    if not client:
        yield history + [[user_input, status_msg]]
        return
    
    try:
        # 构建消息历史
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        
        # 添加历史对话（兼容新旧格式）
        for h in history:
            if isinstance(h, (list, tuple)) and len(h) == 2:
                # 旧格式：[user, assistant]
                messages.append({"role": "user", "content": h[0]})
                messages.append({"role": "assistant", "content": h[1]})
            elif isinstance(h, dict):
                # 新格式：{"role": ..., "content": ...}
                messages.append(h)
        
        # 添加当前输入
        messages.append({"role": "user", "content": user_input})
        
        # 调用 API
        if stream:
            # 流式输出
            response = client.chat.completions.create(
                model="z-ai/glm-5.2",
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=True
            )
            
            # 收集完整响应
            full_response = ""
            
            # 更新界面
            for chunk in response:
                if hasattr(chunk.choices[0].delta, 'content'):
                    content = chunk.choices[0].delta.content
                    if content:
                        full_response += content
                        # 实时更新
                        yield history + [[user_input, full_response]]
            
            # 最终返回
            yield history + [[user_input, full_response]]
            
        else:
            # 非流式
            response = client.chat.completions.create(
                model="z-ai/glm-5.2",
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=False
            )
            
            assistant_reply = response.choices[0].message.content
            
            # 显示 token 使用
            usage_info = f"\n\n---\n📊 Token 使用: {response.usage.prompt_tokens} in + {response.usage.completion_tokens} out = {response.usage.total_tokens} total"
            assistant_reply += usage_info
            
            yield history + [[user_input, assistant_reply]]
        
    except Exception as e:
        error_msg = f"❌ 错误: {str(e)}"
        yield history + [[user_input, error_msg]]


def clear_history():
    """清空历史"""
    return []


# ============================================================
# 创建 Gradio 界面（兼容 Gradio 6.0+）
# ============================================================

print("=" * 60)
print("🚀 启动 GLM-5.2 Web UI")
print("=" * 60)
print(f"✅ NVIDIA API: {'已配置' if NVIDIA_API_KEY else '❌ 未配置'}")
print(f"✅ OpenRouter API: {'已配置' if OPENROUTER_API_KEY else '❌ 未配置'}")
print("=" * 60)

# 创建界面（不在 Blocks 构造函数中传递 theme 和 css）
with gr.Blocks() as demo:
    
    gr.Markdown(
        """
        # 🤖 GLM-5.2 聊天助手
        **Powered by Z.ai & NVIDIA/OpenRouter**
        
        支持长上下文（1M tokens）、代码生成、工具调用等高级功能。
        """
    )
    
    # API 选择
    with gr.Row():
        api_choice = gr.Radio(
            choices=["NVIDIA", "OpenRouter"],
            value="NVIDIA" if NVIDIA_API_KEY else "OpenRouter",
            label="🌐 选择 API",
            info="OpenRouter 更便宜（便宜60%+）且国内访问更稳定"
        )
    
    # 系统提示词
    system_prompt = gr.Textbox(
        label="🎯 系统提示词（可选）",
        placeholder="例如：你是一个高级Python工程师，代码要包含详细注释",
        value="",
        lines=2
    )
    
    # 聊天界面（移除 show_copy_button 参数）
    chatbot = gr.Chatbot(
        label="💬 对话",
        height=600
    )
    
    # 用户输入
    with gr.Row():
        user_input = gr.Textbox(
            label="📝 输入你的问题",
            placeholder="在这里输入你的问题，按 Enter 发送...",
            lines=3,
            scale=4
        )
        send_btn = gr.Button("🚀 发送", variant="primary", scale=1)
    
    # 参数调节
    with gr.Accordion("⚙️ 高级参数", open=False):
        with gr.Row():
            temperature = gr.Slider(
                minimum=0.0,
                maximum=2.0,
                value=0.7,
                step=0.1,
                label="🌡️ Temperature（温度）",
                info="控制随机性：0=确定性，2=非常随机"
            )
            max_tokens = gr.Slider(
                minimum=100,
                maximum=16384,
                value=4096,
                step=100,
                label="📏 Max Tokens（最大输出）",
                info="最大输出 token 数"
            )
        stream = gr.Checkbox(
            label="🌊 流式输出",
            value=True,
            info="实时显示生成过程"
        )
    
    # 按钮行
    with gr.Row():
        clear_btn = gr.Button("🗑️ 清空对话", variant="secondary")
        example_btn1 = gr.Button("💡 示例：代码生成", variant="secondary", size="sm")
        example_btn2 = gr.Button("💡 示例：文档总结", variant="secondary", size="sm")
        example_btn3 = gr.Button("💡 示例：翻译", variant="secondary", size="sm")
    
    # 示例
    with gr.Accordion("📚 更多示例", open=False):
        gr.Examples(
            examples=[
                ["用Python实现快速排序算法，包含详细注释"],
                ["解释什么是Transformer架构"],
                ["将以下英文翻译成中文：Hello, how are you today?"],
                ["分析这段代码的性能瓶颈：[粘贴代码]"],
                ["写一篇关于人工智能的短文"]
            ],
            inputs=user_input
        )
    
    # 事件绑定
    send_btn.click(
        fn=chat,
        inputs=[user_input, chatbot, api_choice, system_prompt, temperature, max_tokens, stream],
        outputs=[chatbot],
        api_name="chat"
    )
    
    user_input.submit(
        fn=chat,
        inputs=[user_input, chatbot, api_choice, system_prompt, temperature, max_tokens, stream],
        outputs=[chatbot]
    )
    
    clear_btn.click(
        fn=clear_history,
        outputs=[chatbot]
    )
    
    # 示例按钮
    example_btn1.click(
        lambda: "用Python实现LRU缓存，包含详细注释和测试用例",
        outputs=[user_input]
    )
    
    example_btn2.click(
        lambda: "请总结以下文档的核心观点：[粘贴文档内容]",
        outputs=[user_input]
    )
    
    example_btn3.click(
        lambda: "将以下英文翻译成中文：[粘贴英文]",
        outputs=[user_input]
    )

# 启动（在 launch() 中传递 theme 和 css）
if __name__ == "__main__":
    print("🌐 访问以下地址打开 Web 界面：")
    print("   Local: http://localhost:7860")
    print("   Network: http://0.0.0.0:7860")
    print("=" * 60)
    
    demo.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,  # 改为 True 可生成公网链接
        debug=False,
        theme=gr.themes.Soft(),
        css="""
        footer {display: none !important;}
        .chatbot {height: 600px;}
        """
    )
