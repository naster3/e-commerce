const { spawn } = require("node:child_process");
const fs = require("node:fs");
const path = require("node:path");

const projectRoot = path.resolve(__dirname, "..");
const runtimeRoot = path.resolve(projectRoot, "..", ".runtime", "sanity-home");
const configRoot = path.join(runtimeRoot, ".config");
const cacheRoot = path.join(runtimeRoot, ".cache");
const dataRoot = path.join(runtimeRoot, ".local", "share");

for (const dir of [runtimeRoot, configRoot, cacheRoot, dataRoot]) {
  fs.mkdirSync(dir, { recursive: true });
}

process.env.HOME = runtimeRoot;
process.env.USERPROFILE = runtimeRoot;
process.env.XDG_CONFIG_HOME = configRoot;
process.env.XDG_CACHE_HOME = cacheRoot;
process.env.XDG_DATA_HOME = dataRoot;
process.env.SANITY_DISABLE_UPDATE_CHECK = "true";

const sanityCliPath = path.join(
  projectRoot,
  "node_modules",
  ".pnpm",
  "@sanity+cli@3.99.0_@types+n_d30ec1739fc39fe268128380dc77937d",
  "node_modules",
  "@sanity",
  "cli",
  "lib",
  "run.js",
);

const args = process.argv.slice(2);
const child = spawn(process.execPath, [sanityCliPath, ...args], {
  cwd: projectRoot,
  stdio: "inherit",
  env: process.env,
});

child.on("exit", (code, signal) => {
  if (signal) {
    process.kill(process.pid, signal);
    return;
  }
  process.exit(code ?? 0);
});
