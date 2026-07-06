import { ensurePythonEnv, getPackageRoot, installBundledSkills } from "../lib/runtime.mjs";

const packageRoot = getPackageRoot(import.meta.url);

try {
  console.log("[qingflow-mcp] Bootstrapping Python runtime...");
  ensurePythonEnv(packageRoot, { commandName: "qingflow-app-user-mcp" });
  console.log("[qingflow-mcp] Python runtime is ready.");
  const skills = installBundledSkills(packageRoot);
  if (!skills.skipped) {
    console.log(`[qingflow-mcp] Installed skills to ${skills.destination}: ${skills.installed.join(", ")}`);
  }
} catch (error) {
  console.error(`[qingflow-mcp] postinstall failed: ${error.message}`);
  process.exit(1);
}
