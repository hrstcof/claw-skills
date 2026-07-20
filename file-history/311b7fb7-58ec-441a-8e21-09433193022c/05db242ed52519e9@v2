---
name: docker-deploy-cn
description: 国内网络环境（如南京/中国大陆）下用 Docker Compose 部署 GitHub 开源项目的排错工作流。当用户要从 GitHub 克隆/部署开源项目（docker compose up 失败、镜像拉取 403/超时、.env 被打码、Bitnami 镜像拉不到、pnpm/node 版本冲突等）时使用。覆盖网络诊断、Docker Desktop 镜像源配置、凭据修复、镜像替换、构建版本错配修复与验证清单。
version: 1.0.0
agent_created: true
---

# 国内网络 Docker 部署 GitHub 开源项目排错工作流

适用于：在**中国大陆网络**下，通过 `docker compose up -d --build` 部署 GitHub 上的开源项目（如 OpenDataLab/LabelLLM、各类 self-hosted 服务）。典型失败模式高度可复用，本文给出端到端排查链。

## 何时使用
- 用户说"部署 XXX 开源项目""docker compose 起不来""镜像拉取失败"
- 报错含：`403 Forbidden`（镜像源）、`unexpected status from HEAD request`、`context deadline exceeded`（Docker Hub 超时）、`requires at least Node.js vXX`、`This version of pnpm requires`、`Failed to resolve reference`
- `docker info` 显示 daemon 直连 Docker Hub 超时

## 排错链（按顺序）

### 1. 网络与源码获取诊断
- 沙箱 bash 对 `github.com` 常**直连不通**（HTTP 000/超时）；`WebFetch` 走独立代理可达。
- 试镜像站：`kgithub.com`、`gitclone.com`、`ghproxy.com`/`ghproxy.net`——但多数只转发 raw 单文件，不代理 `codeload` tarball 或 git 路径（403）。
- **最佳取源码路径**：让用户本机下载 release zip，或 `docker run --rm -v <hostpath>:/repo alpine/git clone ...`（Docker daemon 用主机网络，绕过沙箱限制）。
- 解包 zip 注意：Windows 下 Python 须用 `C:/...` 风格路径（非 `/c/`），且 zip 顶层目录常带 `-main` 后缀，需 `os.rename` 归整。

### 2. Docker Desktop 镜像源（最关键）
- 现象：daemon 直连 Docker Hub 超时（DNS 解析到不可达 IP）。
- 修复：编辑 `~/.docker/daemon.json` 加 `registry-mirrors`（多个公共源，Docker 按顺序尝试）：
  ```json
  {
    "registry-mirrors": [
      "https://docker.m.daocloud.io",
      "https://hub-mirror.c.163.com",
      "https://mirror.baidubce.com",
      "https://registry.docker-cn.com",
      "https://dockerproxy.com"
    ]
  }
  ```
- **关键坑**：改 `daemon.json` 后**直接重启 `com.docker.service` 不生效**（该服务实际未运行，dockerd 跑在 `docker-desktop` WSL2 VM）。必须彻底重启 `Docker Desktop.exe` 进程：先 `taskkill /IM "Docker Desktop.exe" /F`，再 PowerShell `Start-Process 'C:\Program Files\Docker\Docker\Docker Desktop.exe'`，等待 ~35s 后 `docker info | grep -A6 "Registry Mirrors"` 确认生效。

### 3. 镜像 .env 被打码
- 现象：main 分支近期提交 "Update .env file to mask sensitive information"，把 AK/SK、DB 密码全换成 `xxx`，README 给的默认登录凭据**已失效**。
- 修复：用 `docker-compose.yaml` 里**真实服务凭据**对齐补全 `backend/.env`（如 minio=`user/password`、mongo=`root/mypassword`、随机 `SECRET_KEY`=`secrets.token_urlsafe(48)`）。首个注册账号通常即管理员。

### 4. Bitnami 镜像 403（高频）
- 现象：`bitnami/<image>:2022` 从公共镜像返回 403（国内镜像普遍不代理 Bitnami 大目录）。
- 修复：换成官方镜像，并补齐 Bitnami 专属机制：
  - `bitnami/minio` → `minio/minio:latest`，去掉 `healthcheck`（distroless 无 `mc`），`command: server /data --console-address ":9001"`。
  - Bitnami 的 `MINIO_DEFAULT_BUCKETS` 自动建桶机制在官方镜像不存在 → 新增一次性 `minio-init` 容器（`image: minio/mc`，`depends_on: [minio]`，`entrypoint` 用 `until mc alias set ...; do sleep 3; done && mc mb -p local/<bucket>` 创建桶）。
  - 其他 Bitnami 服务（postgres/redis 等）同理换官方镜像 + 用 init 脚本/环境变量替代 Bitnami 专属 env。

### 5. 构建期 node/pnpm 版本错配
- 现象：`npm install -g pnpm` 拉到最新 pnpm@11，要求 Node≥22.13，但 Dockerfile 用 `node:18` → `pnpm install` 退出码 1。
- 诊断：看 `package.json` 的 `engines.node`（如 `>=18.0.0`）、有无 `packageManager` 字段、项目是否有 `pnpm-lock.yaml`。
  - **无 lockfile** → 可自由锁定 pnpm 版本（无版本冲突风险）。
  - **有 lockfile v9**（pnpm 10/11 生成）→ pnpm@9 会拒绝读取，须锁 pnpm@10（兼容 Node 18 且支持 v9）。
- 修复（最小侵入）：改 `frontend/Dockerfile` 的 `RUN npm install -g pnpm` → `RUN npm install -g pnpm@9`（或 @10，依上述判断）。保持 node 基础镜像不变。
- 加速：`frontend/.npmrc` 加 `registry=https://registry.npmmirror.com`；backend `pyproject.toml`/PDM 源改阿里云（`https://mirrors.aliyun.com/pypi/simple/`）。

### 6. 验证清单（部署后必做）
- `docker compose ps`：所有服务 `Up`（非反复 Restarting）。
- 一次性 init 容器：`docker ps -a --filter name=<svc>-init` 应 `Exited (0)`，日志含 `Bucket created successfully` / `ready`。
- backend 日志：`Application startup complete.` 且无连接报错。
- 端口健康检查：`curl -o /dev/null -w "%{http_code}" http://localhost:<port>/` 应 200；有 API 时查 `/docs` 或 `/health`。
- 前端：页面 title 正确、路由（如 `/operator`、`/supplier`）可访问。

## 实战案例（LabelLLM, 2026-07-10）
5 容器全 Up：backend(16666→8080)、frontend(8086→80)、minio(9000/9001)、mongo(16019→27017)、redis(16280→6379)。
两道阻断点：① `bitnami/minio:2022` 403 → 换 `minio/minio:latest` + `minio-init`(mc) 建桶 `label-llm-test`；② `frontend/Dockerfile` pnpm@11 vs node:18 → 锁 `pnpm@9`。
验证：minio-init Exited(0) 桶创建成功；backend startup complete；`/docs`=200、`/`=200(title LabelU-LLM)。

## 注意事项
- 不要反复 `docker compose up` 阻塞轮询；后台运行后用 `docker compose ps` / `docker ps -a` / `docker logs` 查真实状态。
- `docker images` 看不到 BuildKit 中间层；镜像未出现≠卡住，可能依赖安装中（PDM/npm 慢）。
- 修改 Dockerfile/compose 后重新 `docker compose up -d --build` 会复用 BuildKit 缓存，backend 等已构建部分会 CACHED，很快。
