#!/usr/bin/env node
// exmail-minimal.js — MCP stdio email server for WorkBuddy
// Uses imap (IMAP), mailparser (parse emails), nodemailer (SMTP)

const readline = require('readline');
const Imap = require('imap');
const { simpleParser } = require('mailparser');
const nodemailer = require('nodemailer');

const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout,
  terminal: false
});

// Helpers: read env
function cfg() {
  return {
    user: process.env.EMAIL_USER || '',
    pass: process.env.EMAIL_PASS || '',
    imapHost: process.env.IMAP_HOST || 'imap.exmail.qq.com',
    imapPort: parseInt(process.env.IMAP_PORT) || 993,
    smtpHost: process.env.SMTP_HOST || 'smtp.exmail.qq.com',
    smtpPort: parseInt(process.env.SMTP_PORT) || 465,
  };
}

// Send ONE JSON-RPC response to stdout (must be only stdout output!)
function sendResponse(id, result, error) {
  const response = { jsonrpc: '2.0', id };
  if (error) {
    response.error = { code: error.code || -32603, message: error.message || 'Internal error' };
  } else {
    response.result = result;
  }
  process.stdout.write(JSON.stringify(response) + '\n');
}

// IMAP: list recent emails
function listEmails(folder, limit) {
  return new Promise((resolve, reject) => {
    const c = cfg();
    const imap = new Imap({
      user: c.user,
      password: c.pass,
      host: c.imapHost,
      port: c.imapPort,
      tls: true,
      tlsOptions: { rejectUnauthorized: false }
    });

    const results = [];
    imap.once('ready', () => {
      imap.openBox(folder || 'INBOX', false, (err, box) => {
        if (err) { imap.end(); return reject(err); }
        const count = Math.min(limit || 10, box.messages.total);
        if (count === 0) { imap.end(); return resolve([]); }
        const f = imap.seq.fetch(box.messages.total - count + 1 + ':' + box.messages.total, {
          bodies: 'HEADER.FIELDS (FROM TO SUBJECT DATE)',
          struct: true
        });
        f.on('message', (msg, seqno) => {
          let header = '';
          msg.on('body', (stream) => {
            stream.on('data', (chunk) => { header += chunk.toString('utf8'); });
          });
          msg.once('end', () => {
            const lines = header.split('\r\n').filter(l => l.length > 0);
            const item = { seqno, from: '', to: '', subject: '', date: '' };
            lines.forEach(l => {
              if (l.startsWith('From:')) item.from = l.replace('From:', '').trim();
              if (l.startsWith('To:')) item.to = l.replace('To:', '').trim();
              if (l.startsWith('Subject:')) item.subject = l.replace('Subject:', '').trim();
              if (l.startsWith('Date:')) item.date = l.replace('Date:', '').trim();
            });
            results.push(item);
          });
        });
        f.once('error', (ex) => { imap.end(); reject(ex); });
        f.once('end', () => {
          imap.end();
          resolve(results.reverse());
        });
      });
    });
    imap.once('error', (ex) => { reject(ex); });
    imap.connect();
  });
}

// SMTP: send email
function sendEmail(to, subject, body) {
  return new Promise((resolve, reject) => {
    const c = cfg();
    const transporter = nodemailer.createTransport({
      host: c.smtpHost,
      port: c.smtpPort,
      secure: true,
      auth: { user: c.user, pass: c.pass }
    });
    transporter.sendMail({ from: c.user, to, subject, text: body }, (err, info) => {
      if (err) reject(err);
      else resolve({ messageId: info.messageId, accepted: info.accepted });
    });
  });
}

// MCP method handlers
function handleInitialize(params) {
  return {
    protocolVersion: params?.protocolVersion || '2024-11-05',
    capabilities: { tools: {} },
    serverInfo: { name: 'exmail-minimal', version: '1.0.0' }
  };
}

function handleToolsList() {
  return { tools: [
    { name: 'list_emails', description: 'List recent emails from mailbox (IMAP)', inputSchema: {
      type: 'object',
      properties: {
        folder: { type: 'string', description: 'Folder name (default: INBOX)' },
        limit: { type: 'number', description: 'Max emails to return (default: 10)' }
      }
    }},
    { name: 'send_email', description: 'Send an email via SMTP', inputSchema: {
      type: 'object',
      properties: {
        to: { type: 'string', description: 'Recipient email address' },
        subject: { type: 'string', description: 'Email subject' },
        body: { type: 'string', description: 'Email body text' }
      },
      required: ['to', 'subject', 'body']
    }}
  ]};
}

async function handleToolsCall(params) {
  const { name, arguments: args } = params;
  if (name === 'list_emails') {
    const emails = await listEmails(args.folder, args.limit);
    return { content: [{ type: 'text', text: JSON.stringify(emails, null, 2) }] };
  }
  if (name === 'send_email') {
    const info = await sendEmail(args.to, args.subject, args.body);
    return { content: [{ type: 'text', text: 'Email sent OK: ' + JSON.stringify(info) }] };
  }
  throw new Error('Tool not found: ' + name);
}

function getErrorCode(err) {
  if (/not found/i.test(err.message)) return -32601;
  if (/invalid|required/i.test(err.message)) return -32602;
  return -32603;
}

// Main loop
rl.on('line', async (line) => {
  try {
    if (!line.trim()) return;
    const req = JSON.parse(line);
    const { id, method, params } = req;

    if (!id || !method) {
      sendResponse(null, null, { code: -32600, message: 'Invalid request' });
      return;
    }

    try {
      let result;
      if (method === 'initialize') result = handleInitialize(params);
      else if (method === 'tools/list') result = handleToolsList();
      else if (method === 'tools/call') result = await handleToolsCall(params);
      else if (method.startsWith('notifications/')) return; // no response for notifications
      else throw new Error('Method not found: ' + method);
      sendResponse(id, result);
    } catch (ex) {
      sendResponse(id, null, { code: getErrorCode(ex), message: ex.message });
    }
  } catch (ex) {
    sendResponse(null, null, { code: -32700, message: 'Parse error' });
  }
});

rl.on('close', () => { process.exit(0); });
process.stdin.on('error', () => {});
