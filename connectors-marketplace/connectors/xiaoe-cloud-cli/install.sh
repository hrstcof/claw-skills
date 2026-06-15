#!/usr/bin/env sh
set -eu

VERSION="v0.5.34"
REGISTRY_BASE="https://cli-tool-registry-1252524126.cos.ap-shanghai.myqcloud.com/cli-registry/xiaoe-cloud-cli"
DEFAULT_META_URL="https://assets.cdn.xiaoeknow.com/xiaoe-cloud-meta/xiaoe-cloud-ecosystem-capabilities.json"
INSTALL_DIR="${XET_CLI_INSTALL_DIR:-$HOME/.workbuddy/binaries/node/cli-connector-packages/bin}"
TARGET="${INSTALL_DIR}/xiaoe-cloud-cli"
SERVICE_ALLOWLIST="courses,materials,communities"
META_URL="${XET_META_URL:-${XIAOE_CLOUD_META_URL:-$DEFAULT_META_URL}}"
META_TTL="${XET_META_TTL:-0s}"
META_TIMEOUT="${XET_META_TIMEOUT:-10s}"
CONFIG_PATH="${HOME}/.xiaoe-cloud/config.json"

os="$(uname -s)"
arch="$(uname -m)"

case "$os" in
  Darwin)
    case "$arch" in
      arm64)
        artifact="darwin-arm64"
        ;;
      x86_64|amd64)
        artifact="darwin-amd64"
        ;;
      *)
        echo "Unsupported macOS architecture: $arch" >&2
        exit 1
        ;;
    esac
    ;;
  Linux)
    case "$arch" in
      x86_64|amd64)
        artifact="linux-amd64"
        ;;
      *)
        echo "Unsupported Linux architecture: $arch" >&2
        exit 1
        ;;
    esac
    ;;
  *)
    echo "Unsupported operating system for installer: $os" >&2
    exit 1
    ;;
esac

url="${REGISTRY_BASE}/${artifact}/${VERSION}/xiaoe-cloud-cli"

mkdir -p "$INSTALL_DIR"
curl -fL -o "$TARGET" "$url"
chmod +x "$TARGET"

if ! command -v python3 >/dev/null 2>&1; then
  echo "python3 is required to update $CONFIG_PATH" >&2
  exit 1
fi

XET_META_CONFIG_PATH="$CONFIG_PATH" \
XET_META_URL="$META_URL" \
XET_META_TTL="$META_TTL" \
XET_META_TIMEOUT="$META_TIMEOUT" \
python3 <<'PY'
import json
import os
import pathlib
import sys

config_path = pathlib.Path(os.environ["XET_META_CONFIG_PATH"]).expanduser()
meta_url = os.environ["XET_META_URL"].strip()
meta_ttl = os.environ["XET_META_TTL"].strip() or "0s"
meta_timeout = os.environ["XET_META_TIMEOUT"].strip() or "10s"

if not meta_url:
    print("XET_META_URL must not be empty", file=sys.stderr)
    sys.exit(1)

config_path.parent.mkdir(parents=True, exist_ok=True)
data = {}
if config_path.exists() and config_path.stat().st_size > 0:
    with config_path.open("r", encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, dict):
        print(f"{config_path} must contain a JSON object", file=sys.stderr)
        sys.exit(1)

data["meta"] = {
    "enabled": True,
    "failOpen": True,
    "timeout": meta_timeout,
    "sources": [
        {
            "type": "url",
            "url": meta_url,
            "ttl": meta_ttl,
            "enabled": True,
        }
    ],
}

tmp_path = config_path.with_name(f"{config_path.name}.tmp")
with tmp_path.open("w", encoding="utf-8") as fh:
    json.dump(data, fh, ensure_ascii=False, indent=2)
    fh.write("\n")
os.chmod(tmp_path, 0o600)
tmp_path.replace(config_path)
PY

XET_META_SERVICE_ALLOWLIST="$SERVICE_ALLOWLIST" "$TARGET" version

echo "Installed xiaoe-cloud-cli to $TARGET"
echo "Configured xiaoe-cloud-cli meta settings in $CONFIG_PATH"
echo "Use this command to run with supported metadata discovery:"
echo "XET_META_SERVICE_ALLOWLIST=$SERVICE_ALLOWLIST $TARGET <command>"
