#!/bin/bash
# exmail-send.sh - 通过腾讯企业邮箱发送邮件
# 用法: bash exmail-send.sh <收件人> <主题> <正文>
# 例:  bash exmail-send.sh someone@qq.com "Hello" "This is body"

export EMAIL_USER="haor@londianwason.com"
export EMAIL_PASS="PASSWORD_HERE"
export SMTP_HOST="smtp.exmail.qq.com"
export SMTP_PORT="465"

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
node "$SCRIPT_DIR/send-email.js" "$@"
