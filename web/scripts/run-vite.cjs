const { spawn } = require("node:child_process");
const fs = require("node:fs");
const path = require("node:path");

const projectRoot = path.resolve(__dirname, "..");
const esbuildExePath = path.join(
  projectRoot,
  "node_modules",
  ".pnpm",
  "@esbuild+win32-x64@0.21.5",
  "node_modules",
  "@esbuild",
  "win32-x64",
  "esbuild.exe",
);
const viteCliPath = path.join(
  projectRoot,
  "node_modules",
  ".pnpm",
  "vite@5.4.21_@types+node@25.2.0",
  "node_modules",
  "vite",
  "bin",
  "vite.js",
);

const args = process.argv.slice(2);

if (process.platform === "win32" && fs.existsSync(esbuildExePath)) {
  process.env.ESBUILD_BINARY_PATH = esbuildExePath;
}

const child = spawn(process.execPath, [viteCliPath, ...args], {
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
