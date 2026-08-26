#!/usr/bin/env python3
"""
GLM-5.2 Web UI v4 - 支持文档上传
"""

import os
import gradio as gr
from openai import OpenAI
from dotenv import load_dotenv
import io

# 加载配置
script_dir = os.path.dirname(os.path.abspath(__file__))
skill_dir = os.path.dirname(script_dir)
env_path = os.path.join(skill_dir, '.env')
if os.path.exists(env_path):
    load_dotenv(env_path)
    print(f"[OK] Loaded config from: {env_path}")

NVIDIA_API_KEY = os.getenv('NVIDIA_API_KEY')
OPENROUTER_API_KEY = os.getenv('OPENROUTER_API_KEY')


def get_client(api_choice):
    if api_choice == "OpenRouter":
        if not OPENROUTER_API_KEY:
            return None, "OpenRouter API Key not configured"
        return OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=OPENROUTER_API_KEY,
            timeout=120.0
        ), "OpenRouter"
    else:
        if not NVIDIA_API_KEY:
            return None, "NVIDIA API Key not configured"
        return OpenAI(
            base_url="https://integrate.api.nvidia.com/v1",
            api_key=NVIDIA_API_KEY,
            timeout=120.0
        ), "NVIDIA"


def read_uploaded_file(file_obj):
    """读取上传的文件内容"""
    if file_obj is None:
        return ""

    try:
        file_path = file_obj.name if hasattr(file_obj, 'name') else str(file_obj)
        
        # 根据文件扩展名处理
        ext = os.path.splitext(file_path)[1].lower()
        
        if ext == '.pdf':
            # PDF 文件 - 尝试用 pypdf2
            try:
                import PyPDF2
                with open(file_path, 'rb') as f:
                    reader = PyPDF2.PdfReader(f)
                    text = "\n".join([page.extract_text() or "" for page in reader.pages])
                return text
            except ImportError:
                return "[ERROR] 读取PDF需要安装 PyPDF2，请运行: pip install PyPDF2"
            except Exception as e:
                return f"[ERROR] 读取PDF失败: {e}"
        
        elif ext in ['.docx', '.doc']:
            return "[ERROR] Word文档暂不支持，请转为.txt或.pdf后上传"
        
        elif ext in ['.txt', '.md', '.py', '.js', '.java', '.cpp', '.c', '.h', 
                       '.html', '.css', '.json', '.xml', '.yaml', '.yml', '.csv']:
            # 文本文件
            for enc in ['utf-8', 'gbk', 'gb2312', 'latin-1']:
                try:
                    with open(file_path, 'r', encoding=enc) as f:
                        return f.read()
                except UnicodeDecodeError:
                    continue
            return "[ERROR] 无法识别文件编码"
            
        else:
            return f"[ERROR] 不支持的文件类型: {ext}"
            
    except Exception as e:
        return f"[ERROR] 读取文件失败: {e}"


def chat(user_input, history, api_choice, system_prompt, temperature, max_tokens, stream, doc_text):
    """聊天函数 - 支持文档上下文"""
    client, status = get_client(api_choice)
    if not client:
        return history + [
            {"role": "assistant", "content": f"ERROR: {status}"}
        ]

    try:
        messages = []
        if system_prompt.strip():
            messages.append({"role": "system", "content": system_prompt})

        # 添加历史
        for msg in history:
            messages.append({"role": msg["role"], "content": msg["content"]})

        # 构建当前用户输入（包含文档内容）
        current_msg = user_input or ""
        if doc_text and doc_text.strip() and not doc_text.startswith("[ERROR]"):
            current_msg = f"{current_msg}\n\n以下是上传的文档内容：\n```\n{doc_text[:50000]}\n```\n\n请基于以上文档内容回答问题。"
        
        messages.append({"role": "user", "content": current_msg})

        if stream:
            response = client.chat.completions.create(
                model="z-ai/glm-5.2",
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=True
            )
            full_response = ""
            for chunk in response:
                delta = chunk.choices[0].delta
                if hasattr(delta, 'content') and delta.content:
                    full_response += delta.content
                    yield history + [
                        {"role": "user", "content": user_input or "[上传了文档]"},
                        {"role": "assistant", "content": full_response}
                    ]
            yield history + [
                {"role": "user", "content": user_input or "[上传了文档]"},
                {"role": "assistant", "content": full_response}
            ]
        else:
            response = client.chat.completions.create(
                model="z-ai/glm-5.2",
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=False
            )
            reply = response.choices[0].message.content
            usage = f"\n\n---\nTokens: {response.usage.prompt_tokens} in + {response.usage.completion_tokens} out = {response.usage.total_tokens}"
            return history + [
                {"role": "user", "content": user_input or "[上传了文档]"},
                {"role": "assistant", "content": reply + usage}
            ]

    except Exception as e:
        return history + [
            {"role": "user", "content": user_input or ""},
            {"role": "assistant", "content": f"ERROR: {e}"}
        ]


def clear_history():
    return []


print("=" * 50)
print("GLM-5.2 Web UI v4 (with document upload)")
print(f"NVIDIA: {'OK' if NVIDIA_API_KEY else 'MISSING'}")
print(f"OpenRouter: {'OK' if OPENROUTER_API_KEY else 'MISSING'}")
print("=" * 50)

with gr.Blocks(title="GLM-5.2 Chat") as demo:
    gr.Markdown(
        "# GLM-5.2 Chat Assistant\n"
        "**Powered by Z.ai & NVIDIA/OpenRouter**\n\n"
        "💡 支持上传.txt/.md/.pdf文件作为上下文"
    )

    with gr.Row():
        api_choice = gr.Radio(
            choices=["NVIDIA", "OpenRouter"],
            value="NVIDIA" if NVIDIA_API_KEY else "OpenRouter",
            label="API Provider"
        )

    system_prompt = gr.Textbox(label="System Prompt (optional)", placeholder="You are a helpful AI assistant...", lines=2)

    # 文件上传区域
    with gr.Accordion("📎 Upload Document (optional)", open=False):
        file_upload = gr.File(
            label="Upload .txt / .md / .pdf / code files",
            file_types=[".txt", ".md", ".pdf", ".py", ".js", ".java", ".csv", ".json"],
            type="filepath"
        )
        upload_status = gr.Textbox(label="File Content Preview", lines=6, interactive=False)
    
    chatbot = gr.Chatbot(label="Chat", height=500)

    with gr.Row():
        user_input = gr.Textbox(label="Your message", placeholder="Type your message here...", lines=3, scale=4)
        send_btn = gr.Button("Send", variant="primary", scale=1)

    with gr.Accordion("Advanced Settings", open=False):
        with gr.Row():
            temperature = gr.Slider(0.0, 2.0, value=0.7, step=0.1, label="Temperature")
            max_tokens = gr.Slider(100, 16384, value=4096, step=100, label="Max Tokens")
        stream = gr.Checkbox(label="Stream output", value=True)

    clear_btn = gr.Button("Clear History", variant="secondary")

    # 文件上传处理
    def handle_file_upload(file_obj):
        if file_obj is None:
            return ""
        text = read_uploaded_file(file_obj)
        # 截取预览（最多500字符）
        preview = text[:500] + ("..." if len(text) > 500 else "")
        return text, preview

    file_state = gr.State("")  # 存储文档全文

    file_upload.change(
        fn=handle_file_upload,
        inputs=[file_upload],
        outputs=[file_state, upload_status]
    )

    send_btn.click(
        fn=chat,
        inputs=[user_input, chatbot, api_choice, system_prompt, temperature, max_tokens, stream, file_state],
        outputs=[chatbot]
    )
    user_input.submit(
        fn=chat,
        inputs=[user_input, chatbot, api_choice, system_prompt, temperature, max_tokens, stream, file_state],
        outputs=[chatbot]
    )
    clear_btn.click(fn=clear_history, outputs=[chatbot])

if __name__ == "__main__":
    import socket
    def find_free_port(start=7860, max_tries=10):
        for port in range(start, start + max_tries):
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.bind(("0.0.0.0", port))
                s.close()
                return port
            except OSError:
                continue
        return start

    port = find_free_port(7860, 10)
    print(f"Open: http://localhost:{port}")
    demo.launch(server_name="0.0.0.0", server_port=port, share=False, theme=gr.themes.Soft())
