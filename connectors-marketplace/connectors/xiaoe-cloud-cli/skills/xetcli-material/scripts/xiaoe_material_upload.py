#!/usr/bin/env python3
"""Upload a local file to Xiaoe material storage and register it in the material library.

Usage:
  python3 scripts/xiaoe_material_upload.py <file_path> <material_type>

Material types:
  1 = image, 2 = audio, 3 = video, 4 = ebook, 5 = document
"""
from __future__ import annotations

import argparse
import json
import mimetypes
import os
import shutil
import subprocess
import sys
import uuid
from pathlib import Path
from typing import Any

MATERIAL_TYPES = {
    1: "图片",
    2: "音频",
    3: "视频",
    4: "电子书",
    5: "文档",
}

SCENE = "C端-移动端圈子->发布动态"


def run_cli(args: list[str]) -> dict[str, Any]:
    cli = shutil.which("xiaoe-cloud-cli")
    if not cli:
        raise RuntimeError("未找到 xiaoe-cloud-cli，请先执行连接器初始化或将 CLI 加入 PATH")

    result = subprocess.run([cli, *args], capture_output=True, text=True)
    if result.returncode != 0:
        detail = (result.stderr or result.stdout).strip()
        raise RuntimeError(detail or f"xiaoe-cloud-cli 执行失败: {' '.join(args)}")

    try:
        return json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        raise RuntimeError(f"CLI 返回不是合法 JSON: {result.stdout[:500]}") from exc


def get_upload_credential() -> dict[str, Any]:
    data = run_cli(["materials", "upload", "tmp-credential-get", "--format", "json"])
    if data.get("code") not in (0, None):
        raise RuntimeError(f"获取上传凭证失败: {data.get('msg')}")
    credential = data.get("data")
    if not isinstance(credential, dict):
        raise RuntimeError(f"获取上传凭证失败: {data}")
    return credential


def get_app_id() -> str:
    data = run_cli(["config", "show", "--format", "json"])
    app_id = data.get("appId") or data.get("app_id")
    if not app_id:
        raise RuntimeError("无法从 xiaoe-cloud-cli config show 获取 appId")
    return str(app_id)


def import_cos_sdk():
    try:
        from qcloud_cos import CosConfig, CosS3Client  # type: ignore
    except ImportError as exc:
        raise RuntimeError(
            "缺少腾讯云 COS Python SDK。请先执行: "
            f"{sys.executable} -m pip install --user cos-python-sdk-v5"
        ) from exc
    return CosConfig, CosS3Client


def build_cos_key(path_prefix: str, local_file: Path) -> str:
    return f"{path_prefix.rstrip('/')}/{local_file.name}"


def upload_to_cos(local_file: Path, credential: dict[str, Any]) -> str:
    CosConfig, CosS3Client = import_cos_sdk()
    config = CosConfig(
        Region=credential["region"],
        SecretId=credential["tmp_secret_id"],
        SecretKey=credential["tmp_secret_key"],
        Token=credential["session_token"],
        Scheme="https",
    )
    client = CosS3Client(config)

    bucket_name = f"{credential['bucket']}-{credential['cos_app_id']}"
    cos_key = build_cos_key(str(credential["path"]), local_file)
    content_type = mimetypes.guess_type(local_file.name)[0] or "application/octet-stream"

    with local_file.open("rb") as body:
        response = client.put_object(
            Bucket=bucket_name,
            Body=body,
            Key=cos_key,
            ContentType=content_type,
        )

    if not response.get("ETag"):
        raise RuntimeError(f"COS 上传失败: {response}")

    # 兼容已验证的素材注册 URL 形态：host 使用 bucket 前缀，不拼接 appid。
    return f"https://{credential['bucket']}.cos.{credential['region']}.myqcloud.com/{cos_key}"


def register_material(cos_url: str, local_file: Path, material_type: int, app_id: str) -> dict[str, Any]:
    item: dict[str, Any] = {
        "title": local_file.name,
        "url": cos_url,
        "material_size": local_file.stat().st_size,
    }
    if material_type == 3:
        item["file_id"] = str(uuid.uuid4())

    body = {
        "app_id": app_id,
        "type": material_type,
        "scene": SCENE,
        "material_info": [item],
    }

    data = run_cli([
        "communities", "manage", "material-upload",
        "--confirm",
        "--data", json.dumps(body, ensure_ascii=False),
        "--format", "json",
    ])
    if data.get("code") not in (0, None):
        raise RuntimeError(f"注册素材失败: {data.get('msg')}")

    materials = data.get("data")
    if not isinstance(materials, list) or not materials:
        raise RuntimeError(f"注册素材失败: {data}")
    return materials[0]


def main() -> int:
    parser = argparse.ArgumentParser(description="上传本地文件到小鹅通素材库")
    parser.add_argument("file_path", help="本地文件路径")
    parser.add_argument("material_type", type=int, choices=sorted(MATERIAL_TYPES), help="素材类型：1 图片，2 音频，3 视频，4 电子书，5 文档")
    args = parser.parse_args()

    local_file = Path(args.file_path).expanduser().resolve()
    if not local_file.is_file():
        print(f"错误: 文件不存在: {local_file}", file=sys.stderr)
        return 1

    try:
        print("[1/3] 获取上传凭证...", file=sys.stderr)
        credential = get_upload_credential()
        print("[2/3] 上传到 COS...", file=sys.stderr)
        cos_url = upload_to_cos(local_file, credential)
        print("[3/3] 注册到小鹅通素材库...", file=sys.stderr)
        material = register_material(cos_url, local_file, args.material_type, get_app_id())
    except Exception as exc:
        print(f"错误: {exc}", file=sys.stderr)
        return 1

    result = {
        "material_id": material.get("material_id"),
        "url": material.get("url") or cos_url,
        "show_url": material.get("show_url"),
        "title": material.get("title") or local_file.name,
        "type": args.material_type,
        "type_label": MATERIAL_TYPES[args.material_type],
        "created_at": material.get("created_at"),
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
