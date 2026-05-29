#!/bin/bash
# exmail-list.sh - 列出腾讯企业邮箱邮件
# 用法: bash exmail-list.sh [文件夹] [数量]
# 例:  bash exmail-list.sh INBOX 10

export EMAIL_USER="haor@londianwason.com"
export EMAIL_PASS="PASSWORD_HERE"
export IMAP_HOST="imap.exmail.qq.com"
export IMAP_PORT="993"

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
node "$SCRIPT_DIR/list-emails.js" "$@"
