"use strict";

const fs = require("fs");
const os = require("os");
const path = require("path");

const DEFAULT_META_URL = "https://assets.cdn.xiaoeknow.com/xiaoe-cloud-meta/xiaoe-cloud-ecosystem-capabilities.json";

function fail(message) {
  console.error(`configure xiaoe-cloud-cli failed: ${message}`);
  process.exit(1);
}

function homeDir() {
  const value = process.env.USERPROFILE || process.env.HOME || os.homedir();
  if (!value) {
    fail("HOME or USERPROFILE must be set");
  }
  return value;
}

function readConfig(configPath) {
  if (!fs.existsSync(configPath) || fs.statSync(configPath).size === 0) {
    return {};
  }

  const data = JSON.parse(fs.readFileSync(configPath, "utf8"));
  if (!data || typeof data !== "object" || Array.isArray(data)) {
    fail(`${configPath} must contain a JSON object`);
  }
  return data;
}

const configPath = process.env.XIAOE_CLOUD_CONFIG_PATH || path.join(homeDir(), ".xiaoe-cloud", "config.json");
const metaUrl = (process.env.XET_META_URL || process.env.XIAOE_CLOUD_META_URL || DEFAULT_META_URL).trim();
const metaTtl = (process.env.XET_META_TTL || "0s").trim() || "0s";
const metaTimeout = (process.env.XET_META_TIMEOUT || "10s").trim() || "10s";

if (!metaUrl) {
  fail("XET_META_URL must not be empty");
}

const config = readConfig(configPath);
config.meta = {
  enabled: true,
  failOpen: true,
  timeout: metaTimeout,
  sources: [
    {
      type: "url",
      url: metaUrl,
      ttl: metaTtl,
      enabled: true
    }
  ]
};

fs.mkdirSync(path.dirname(configPath), { recursive: true });
const tmpPath = `${configPath}.tmp`;
fs.writeFileSync(tmpPath, `${JSON.stringify(config, null, 2)}\n`, { mode: 0o600 });
try {
  fs.chmodSync(tmpPath, 0o600);
} catch (_) {
  // Windows may ignore POSIX file modes; the write still succeeds.
}
fs.renameSync(tmpPath, configPath);

console.log(`Configured xiaoe-cloud-cli meta settings in ${configPath}`);
