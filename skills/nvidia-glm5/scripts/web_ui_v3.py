#!/usr/bin/env python3
"""
GLM-5.2 Web UI - 完全兼容 Gradio 6.0+
"""

import os
import gradio as gr
from openai import OpenAI
from dotenv import load_dotenv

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
        return OpenAI(base_url="https://openrouter.ai/api/v1",
                      api_key=OPENROUTER_API_KEY, timeout=120.0), "OpenRouter"
    else:
        if not NVIDIA_API_KEY:
            return None, "NVIDIA API Key not configured"
        return OpenAI(base_url="https://integrate.api.nvidia.com/v1",
                      api_key=NVIDIA_API_KEY, timeout=120.0), "NVIDIA"


def chat(user_input, history, api_choice, system_prompt, temperature, max_tokens, stream):
    """chat function - history is list of dicts: [{"role":"user/assistant","content":"..."}]"""
    client, status = get_client(api_choice)
    if not client:
        return history + [{"role": "assistant", "content": f"ERROR: {status}"}]

    try:
        messages = []
        if system_prompt.strip():
            messages.append({"role": "system", "content": system_prompt})

        # history is already in {"role","content"} format from Gradio 6.0+
        for msg in history:
            messages.append({"role": msg["role"], "content": msg["content"]})
        messages.append({"role": "user", "content": user_input})

        if stream:
            response = client.chat.completions.create(
                model="z-ai/glm-5.2", messages=messages,
                temperature=temperature, max_tokens=max_tokens, stream=True
            )
            full_response = ""
            for chunk in response:
                delta = chunk.choices[0].delta
                if hasattr(delta, 'content') and delta.content:
                    full_response += delta.content
                    # yield must use dict format for Gradio 6.0+
                    yield history + [
                        {"role": "user", "content": user_input},
                        {"role": "assistant", "content": full_response}
                    ]
            yield history + [
                {"role": "user", "content": user_input},
                {"role": "assistant", "content": full_response}
            ]
        else:
            response = client.chat.completions.create(
                model="z-ai/glm-5.2", messages=messages,
                temperature=temperature, max_tokens=max_tokens, stream=False
            )
            reply = response.choices[0].message.content
            usage = f"\n\n---\nTokens: {response.usage.prompt_tokens} in + {response.usage.completion_tokens} out = {response.usage.total_tokens}"
            return history + [
                {"role": "user", "content": user_input},
                {"role": "assistant", "content": reply + usage}
            ]

    except Exception as e:
        return history + [
            {"role": "user", "content": user_input},
            {"role": "assistant", "content": f"ERROR: {e}"}
        ]


def clear_history():
    return []


print("=" * 50)
print("GLM-5.2 Web UI v3 (Gradio 6.0+)")
print(f"NVIDIA: {'OK' if NVIDIA_API_KEY else 'MISSING'}")
print(f"OpenRouter: {'OK' if OPENROUTER_API_KEY else 'MISSING'}")
print("=" * 50)

with gr.Blocks(title="GLM-5.2 Chat") as demo:
    gr.Markdown("# GLM-5.2 Chat Assistant\n**Powered by Z.ai & NVIDIA/OpenRouter**")

    with gr.Row():
        api_choice = gr.Radio(
            choices=["NVIDIA", "OpenRouter"],
            value="NVIDIA" if NVIDIA_API_KEY else "OpenRouter",
            label="API Provider"
        )

    system_prompt = gr.Textbox(label="System Prompt (optional)", placeholder="You are a helpful AI assistant...", lines=2)

    chatbot = gr.Chatbot(label="Chat", height=600)

    with gr.Row():
        user_input = gr.Textbox(label="Your message", placeholder="Type your message here...", lines=3, scale=4)
        send_btn = gr.Button("Send", variant="primary", scale=1)

    with gr.Accordion("Advanced Settings", open=False):
        with gr.Row():
            temperature = gr.Slider(0.0, 2.0, value=0.7, step=0.1, label="Temperature")
            max_tokens = gr.Slider(100, 16384, value=4096, step=100, label="Max Tokens")
        stream = gr.Checkbox(label="Stream output", value=True)

    clear_btn = gr.Button("Clear History", variant="secondary")

    send_btn.click(fn=chat,
                   inputs=[user_input, chatbot, api_choice, system_prompt, temperature, max_tokens, stream],
                   outputs=[chatbot])
    user_input.submit(fn=chat,
                      inputs=[user_input, chatbot, api_choice, system_prompt, temperature, max_tokens, stream],
                      outputs=[chatbot])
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
        return start  # fallback

    port = find_free_port(7860, 10)
    print(f"Open: http://localhost:{port}")
    demo.launch(server_name="0.0.0.0", server_port=port, share=False, theme=gr.themes.Soft())
