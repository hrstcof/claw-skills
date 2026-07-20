---
name: mineru-setup
description: 安装并配置 MinerU Document Extractor（ClawHub zip 技能 + mineru-open-api CLI + Token 鉴权）。重点解决 JWT Token 转录误差导致的 401 鉴权失败，以及 Windows 下 $USERPROFILE 与 Git Bash $HOME 路径不一致问题。
---

# MinerU 安装与鉴权排错

当用户要安装 MinerU Document Extractor Skill，或遇到 `mineru-open-api` 调用返回 `HTTP 401 / A0202 user authenticate failed` 时使用本技能。

## 一、安装组件

1. **解压技能包**（若来自 ClawHub 的 zip）：
   ```bash
   mkdir -p /tmp/mu && cd /tmp/mu && unzip -o ~/Desktop/skill.zip
   mkdir -p ~/.workbuddy/skills/mineru-document-extractor
   cp <解压目录>/SKILL.md ~/.workbuddy/skills/mineru-document-extractor/
   cp <解压目录>/_meta.json ~/.workbuddy/skills/mineru-document-extractor/
   ```
2. **安装 CLI**（用受管 node 运行时，避免污染系统环境）：
   ```bash
   /c/Users/hrstc/.workbuddy/binaries/node/versions/22.22.2/npm.cmd install -g mineru-open-api
   ```

## 二、Token 配置（关键：避免转录误差）

**绝对不要**在对话里复制粘贴 Token 后再用 heredoc / echo 写入——单字符偏差（尤其 JWT 签名段的 `.` 后部分）会让服务端签名校验失败，返回 401，且本地格式校验（`auth --verify` 仅验本地格式）**无法发现该问题**。

正确做法（字节级，零转录）：
1. 让用户把 Token 整行存成文件（如 `Desktop/mineru_token.txt`，无引号、无多余换行）。
2. 用 Python 读取该文件，strip 后写入 `~/.mineru/config.yaml`，强制纯 LF：
   ```python
   import os, re
   TOKEN_FILE = r'C:\Users\hrstc\Desktop\mineru_token.txt'
   CONFIG = os.path.join(os.environ['USERPROFILE'], '.mineru', 'config.yaml')
   token = re.sub(r'[^A-Za-z0-9._\-=]', '', open(TOKEN_FILE, encoding='utf-8').read().strip())
   os.makedirs(os.path.dirname(CONFIG), exist_ok=True)
   with open(CONFIG, 'w', newline='\n', encoding='utf-8') as f:
       f.write('token: "%s"\n' % token)
   ```
3. 校验：配置文件字节**不得含 `\r`**（Windows 记事本保存可能带 CRLF，会引发 401）。

## 三、路径陷阱（Windows）

- Git Bash 下 `~/` 可能解析为 `/c/Users/hrstc`，但 `mineru-open-api auth --show` 实际读取的是 **`$USERPROFILE\.mineru\config.yaml`**（Windows 原生路径）。
- 写入与读取一律用 `os.path.join(os.environ['USERPROFILE'], ...)` 而非 `$HOME`，避免"以为写对、其实写错目录"的假象。

## 四、401 排错决策树

按序排除，不要跳步：

1. **链路是否正常**：先跑免 Token 的 `mineru-open-api flash-extract <远程URL>`。若成功 → 网络/CLI 正常，问题在 Token。
2. **Token 是否被服务端接受**：用 `extract` / `crawl`（需 Token）实测。返回 401 `A0202` → Token 未被服务端接受。
3. **是否 CRLF 污染**：`python -c "print(b'\r' in open(CONFIG,'rb').read())"` → 若为 True，按第二节重写为 LF。
4. **是否转录误差**：最稳妥是让用户提供 Token 文件，字节级读取写入（第二节）。若文件写入后仍 401 → **确证为账号/服务端侧问题**（Token 角色 `ROLE_REGISTER` 仍可能被服务端拒绝、账号未开通 API 权限、Token 失效），需用户在 https://mineru.net/apiManage/token 重新生成并检查账号状态。

## 五、JWT Payload 快速校验

```python
import base64, json
p = token.split('.')[1] + '=' * (-len(token.split('.')[1]) % 4)
print(json.loads(base64.urlsafe_b64decode(p)))
```
- `exp` 过期时间（Unix 秒），未过期才有效。
- `rol`：旧版 `ROLE_REGSTER` 疑似未激活角色，会 401；`ROLE_REGISTER` 为已注册。
- `iss` 应为 `OpenXLab`。

## 六、常用命令

```bash
mineru-open-api flash-extract file.pdf -o ./out/        # 免 Token，Markdown
mineru-open-api extract file.pdf -f html -o ./out/      # 需 Token，多格式
mineru-open-api crawl https://url -o ./out/             # 需 Token，网页转 MD
mineru-open-api auth --show                             # 显示 Token 来源
```
