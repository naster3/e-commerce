import { expect, test } from '@playwright/test';

test.describe('motion audit captures', () => {
  test('capture key animation states', async ({ page }, testInfo) => {
    const prefix = testInfo.project.name;
    const shot = (name: string) => testInfo.outputPath(`${prefix}-${name}.png`);

    await page.goto('/');
    if (testInfo.project.name !== 'mobile') {
      await page.setViewportSize({ width: 1440, height: 1200 });
    }
    await page.waitForTimeout(150);
    await page.screenshot({ path: shot('hero-initial'), fullPage: false });

    await page.waitForTimeout(850);
    await page.screenshot({ path: shot('hero-settled'), fullPage: false });

    await page.mouse.wheel(0, 220);
    await page.waitForTimeout(220);
    await page.screenshot({ path: shot('hero-scroll-metrics'), fullPage: false });

    if (testInfo.project.name === 'mobile') {
      await page.evaluate(() => window.scrollTo({ top: 0, behavior: 'instant' }));
      await page.waitForTimeout(180);
    }

    await page.locator('button[aria-label="Abrir buscador"]').click();
    await page.waitForTimeout(220);
    await page.screenshot({ path: shot('search-open'), fullPage: false });

    await page.goto('/catalogo');
    await page.waitForTimeout(250);
    await page.getByRole('button', { name: /filtros/i }).click();
    await page.waitForTimeout(240);
    await page.screenshot({ path: shot('catalog-filters-open'), fullPage: false });

    const firstProductLink = page.locator('a[href^="/product/"]').first();
    await expect(firstProductLink).toBeVisible();
    const href = await firstProductLink.getAttribute('href');
    if (!href) {
      throw new Error('No se encontro un href de producto para la auditoria de motion');
    }

    await page.goto(href);
    await page.waitForTimeout(300);
    await page.getByRole('button', { name: /descripcion/i }).scrollIntoViewIfNeeded();
    await page.mouse.wheel(0, 420);
    await page.waitForTimeout(160);
    await page.getByRole('button', { name: /resenas/i }).click();
    await page.waitForTimeout(260);
    await page.screenshot({ path: shot('product-reviews-tab'), fullPage: false });

    await page.getByRole('button', { name: /envios y devoluciones/i }).click();
    await page.waitForTimeout(260);
    await page.screenshot({ path: shot('product-shipping-tab'), fullPage: false });
  });
});
