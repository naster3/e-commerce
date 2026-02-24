import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import zlib from 'node:zlib';

const rootDir = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const distDir = path.join(rootDir, 'dist');
const assetsDir = path.join(distDir, 'assets');
const manifestPath = path.join(distDir, '.vite', 'manifest.json');
const budgetPath = path.join(rootDir, 'perf-budget.json');

function readJson(filePath) {
  return JSON.parse(fs.readFileSync(filePath, 'utf8'));
}

function gzipBytes(filePath) {
  const buffer = fs.readFileSync(filePath);
  return zlib.gzipSync(buffer, { level: 9 }).length;
}

function kb(bytes) {
  return Number((bytes / 1024).toFixed(2));
}

function fail(message) {
  console.error(`\n[perf:budget] ${message}`);
  process.exit(1);
}

if (!fs.existsSync(assetsDir)) {
  fail(`No build assets found at ${assetsDir}. Run "pnpm build" first.`);
}

if (!fs.existsSync(budgetPath)) {
  fail(`Missing budget file: ${budgetPath}`);
}

const budget = readJson(budgetPath);
const assetFiles = fs.readdirSync(assetsDir);
const jsFiles = assetFiles.filter((file) => file.endsWith('.js'));
const cssFiles = assetFiles.filter((file) => file.endsWith('.css'));

const totalJsGzipBytes = jsFiles.reduce(
  (acc, file) => acc + gzipBytes(path.join(assetsDir, file)),
  0
);
const totalCssGzipBytes = cssFiles.reduce(
  (acc, file) => acc + gzipBytes(path.join(assetsDir, file)),
  0
);

let entryFiles = [];
if (fs.existsSync(manifestPath)) {
  const manifest = readJson(manifestPath);
  entryFiles = Object.values(manifest)
    .filter((entry) => entry && entry.isEntry && entry.file && String(entry.file).endsWith('.js'))
    .map((entry) => String(entry.file));
}

if (entryFiles.length === 0) {
  const indexLike = jsFiles.filter((file) => /^index-.*\.js$/i.test(file));
  entryFiles = indexLike.map((file) => `assets/${file}`);
}

const entryJsGzipBytes = entryFiles.reduce((acc, file) => {
  const filePath = path.join(distDir, file);
  return fs.existsSync(filePath) ? acc + gzipBytes(filePath) : acc;
}, 0);

const actual = {
  entryJsGzipKb: kb(entryJsGzipBytes),
  totalJsGzipKb: kb(totalJsGzipBytes),
  totalCssGzipKb: kb(totalCssGzipBytes),
};

console.log('\n[perf:budget] Build bundle metrics (gzip):');
console.table([
  {
    metric: 'entryJsGzipKb',
    actual: actual.entryJsGzipKb,
    budget: budget.bundle.entryJsGzipKb,
  },
  {
    metric: 'totalJsGzipKb',
    actual: actual.totalJsGzipKb,
    budget: budget.bundle.totalJsGzipKb,
  },
  {
    metric: 'totalCssGzipKb',
    actual: actual.totalCssGzipKb,
    budget: budget.bundle.totalCssGzipKb,
  },
]);

const violations = [];
if (actual.entryJsGzipKb > budget.bundle.entryJsGzipKb) {
  violations.push(
    `entryJsGzipKb=${actual.entryJsGzipKb}kb exceeds ${budget.bundle.entryJsGzipKb}kb`
  );
}
if (actual.totalJsGzipKb > budget.bundle.totalJsGzipKb) {
  violations.push(
    `totalJsGzipKb=${actual.totalJsGzipKb}kb exceeds ${budget.bundle.totalJsGzipKb}kb`
  );
}
if (actual.totalCssGzipKb > budget.bundle.totalCssGzipKb) {
  violations.push(
    `totalCssGzipKb=${actual.totalCssGzipKb}kb exceeds ${budget.bundle.totalCssGzipKb}kb`
  );
}

if (violations.length > 0) {
  fail(`Budget violations:\n- ${violations.join('\n- ')}`);
}

console.log('[perf:budget] OK');
