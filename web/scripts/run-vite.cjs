const { spawn } = require("node:child_process");
const path = require("node:path");

const projectRoot = path.resolve(__dirname, "..");
const wrapperPath = path.join(__dirname, "esbuild-wrapper.cmd");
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

process.env.ESBUILD_BINARY_PATH = wrapperPath;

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
