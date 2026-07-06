#!/usr/bin/env node

import { getPackageRoot, spawnServer } from "../lib/runtime.mjs";

const packageRoot = getPackageRoot(import.meta.url);

spawnServer(packageRoot, process.argv.slice(2), "qingflow-app-user-mcp", { allowRuntimeBootstrap: false });
