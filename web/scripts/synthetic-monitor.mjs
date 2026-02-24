import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from '@playwright/test';

const rootDir = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const budgetPath = path.join(rootDir, 'perf-budget.json');
const reportPath = path.join(rootDir, 'reports', 'synthetic-monitor.json');
const targetUrl = process.env.SYNTHETIC_BASE_URL || 'http://127.0.0.1:4173';

function readBudget() {
  const raw = fs.readFileSync(budgetPath, 'utf8');
  return JSON.parse(raw);
}

function fail(message) {
  console.error(`\n[perf:synthetic] ${message}`);
  process.exit(1);
}

if (!fs.existsSync(budgetPath)) {
  fail(`Missing budget file: ${budgetPath}`);
}

const budget = readBudget();

const browser = await chromium.launch({ headless: true });
const page = await browser.newPage();

await page.addInitScript(() => {
  window.__syntheticMetrics = { lcp: 0 };
  try {
    const observer = new PerformanceObserver((entryList) => {
      const entries = entryList.getEntries();
      const lastEntry = entries[entries.length - 1];
      if (lastEntry && lastEntry.startTime) {
        window.__syntheticMetrics.lcp = Math.max(window.__syntheticMetrics.lcp, lastEntry.startTime);
      }
    });
    observer.observe({ type: 'largest-contentful-paint', buffered: true });
    document.addEventListener(
      'visibilitychange',
      () => {
        if (document.visibilityState === 'hidden') {
          observer.takeRecords();
          observer.disconnect();
        }
      },
      { once: true }
    );
  } catch {
    window.__syntheticMetrics.lcp = 0;
  }
});

const response = await page.goto(targetUrl, {
  waitUntil: 'domcontentloaded',
  timeout: Number(process.env.SYNTHETIC_TIMEOUT_MS || 30_000),
});

if (!response || !response.ok()) {
  await browser.close();
  fail(`Target URL did not return 2xx: ${targetUrl}`);
}

await page.waitForLoadState('networkidle');
await page.waitForTimeout(1500);

const metrics = await page.evaluate(() => {
  const nav = performance.getEntriesByType('navigation')[0];
  const lcp = window.__syntheticMetrics?.lcp ?? 0;
  if (!nav) {
    return { ttfbMs: 0, lcpMs: Number(lcp.toFixed(2)) };
  }
  const ttfbMs = Number((nav.responseStart - nav.requestStart).toFixed(2));
  return {
    ttfbMs,
    lcpMs: Number(lcp.toFixed(2)),
  };
});

await browser.close();

const result = {
  generatedAt: new Date().toISOString(),
  targetUrl,
  metrics,
  budgets: budget.webVitals,
  pass: metrics.lcpMs <= budget.webVitals.lcpMs && metrics.ttfbMs <= budget.webVitals.ttfbMs,
};

fs.mkdirSync(path.dirname(reportPath), { recursive: true });
fs.writeFileSync(reportPath, JSON.stringify(result, null, 2), 'utf8');

console.log('\n[perf:synthetic] Metrics');
console.table([
  { metric: 'LCP (ms)', actual: metrics.lcpMs, budget: budget.webVitals.lcpMs },
  { metric: 'TTFB (ms)', actual: metrics.ttfbMs, budget: budget.webVitals.ttfbMs },
]);
console.log(`[perf:synthetic] report: ${reportPath}`);

if (!result.pass) {
  const failures = [];
  if (metrics.lcpMs > budget.webVitals.lcpMs) {
    failures.push(`LCP ${metrics.lcpMs}ms > ${budget.webVitals.lcpMs}ms`);
  }
  if (metrics.ttfbMs > budget.webVitals.ttfbMs) {
    failures.push(`TTFB ${metrics.ttfbMs}ms > ${budget.webVitals.ttfbMs}ms`);
  }
  fail(`Budget violations:\n- ${failures.join('\n- ')}`);
}

console.log('[perf:synthetic] OK');
