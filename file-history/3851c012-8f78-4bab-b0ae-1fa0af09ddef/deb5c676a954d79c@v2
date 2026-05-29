#!/usr/bin/env node
// list-emails.js - 列出 exmail 邮件，输出 JSON（正确解码）
// 用法: node list-emails.js [folder] [limit]
// 例: node list-emails.js INBOX 10

const Imap = require('imap');
const { simpleParser } = require('mailparser');

const USER = process.env.EMAIL_USER;
const PASS = process.env.EMAIL_PASS;
const IMAP_HOST = process.env.IMAP_HOST || 'imap.exmail.qq.com';
const IMAP_PORT = parseInt(process.env.IMAP_PORT) || 993;
const folder = process.argv[2] || 'INBOX';
const limit = parseInt(process.argv[3]) || 10;

if (!USER || !PASS) {
  console.error('ERROR: EMAIL_USER and EMAIL_PASS env vars required');
  process.exit(1);
}

const imap = new Imap({
  user: USER,
  password: PASS,
  host: IMAP_HOST,
  port: IMAP_PORT,
  tls: true,
  tlsOptions: { rejectUnauthorized: false }
});

const results = [];
let pending = 0;
let fetched = 0;
let done = false;

function maybeDone() {
  if (done) return;
  if (pending === 0 && fetched > 0) {
    done = true;
    imap.end();
    console.log(JSON.stringify(results.reverse(), null, 2));
  }
}

imap.once('ready', () => {
  imap.openBox(folder, false, (err, box) => {
    if (err) { console.error('ERROR:', err.message); process.exit(1); }
    const count = Math.min(limit, box.messages.total);
    if (count === 0) { console.log(JSON.stringify([])); imap.end(); return; }
    const f = imap.seq.fetch(box.messages.total - count + 1 + ':' + box.messages.total, {
      bodies: '',
      struct: true
    });
    f.on('message', (msg, seqno) => {
      let buf = Buffer.alloc(0);
      msg.on('body', (stream) => {
        stream.on('data', (chunk) => { buf = Buffer.concat([buf, chunk]); });
      });
      msg.once('end', () => {
        pending++;
        fetched++;
        simpleParser(buf, (err, mail) => {
          pending--;
          if (!err && mail) {
            let fromStr = '';
            if (mail.from && mail.from.value && mail.from.value.length > 0) {
              const v = mail.from.value[0];
              fromStr = v.name ? v.name + ' <' + v.address + '>' : v.address;
            }
            let toStr = '';
            if (mail.to && mail.to.value && mail.to.value.length > 0) {
              const v = mail.to.value[0];
              toStr = v.name ? v.name + ' <' + v.address + '>' : v.address;
            }
            results.push({
              seqno,
              from: fromStr,
              to: toStr,
              subject: mail.subject || '',
              date: mail.date ? mail.date.toISOString() : ''
            });
          }
          maybeDone();
        });
      });
    });
    f.once('error', (ex) => { console.error('ERROR:', ex.message); process.exit(1); });
    f.once('end', () => {
      // all fetch requests issued; check after a short delay
      setTimeout(maybeDone, 3000);
    });
  });
});
imap.once('error', (ex) => { console.error('ERROR:', ex.message); process.exit(1); });
imap.connect();
