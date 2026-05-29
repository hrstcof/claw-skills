#!/usr/bin/env node
// send-email.js —— 通过 SMTP 发送邮件
// 用法: node send-email.js <to> <subject> <body>
// 例: node send-email.js someone@qq.com "Hello" "This is the body"

const nodemailer = require('nodemailer');

const USER = process.env.EMAIL_USER;
const PASS = process.env.EMAIL_PASS;
const SMTP_HOST = process.env.SMTP_HOST || 'smtp.exmail.qq.com';
const SMTP_PORT = parseInt(process.env.SMTP_PORT) || 465;

if (!USER || !PASS) {
  console.error('ERROR: EMAIL_USER and EMAIL_PASS env vars required');
  process.exit(1);
}

const to = process.argv[2];
const subject = process.argv[3] || '(no subject)';
const body = process.argv[4] || '';

if (!to) {
  console.error('Usage: node send-email.js <to> <subject> <body>');
  process.exit(1);
}

const transporter = nodemailer.createTransport({
  host: SMTP_HOST,
  port: SMTP_PORT,
  secure: true,
  auth: { user: USER, pass: PASS }
});

transporter.sendMail({ from: USER, to, subject, text: body }, (err, info) => {
  if (err) { console.error('ERROR:', err.message); process.exit(1); }
  console.log(JSON.stringify({ ok: true, messageId: info.messageId, accepted: info.accepted }));
});
