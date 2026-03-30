import { test } from '@playwright/test';

const GUEST_CART_KEY = 'naster_guest_cart_v1';

const seedGuestCart = [
  {
    id: 'SKU-NOVA-001__nosize__nocolor',
    sku: 'SKU-NOVA-001',
    name: 'NOVA Essential Tee',
    qty: 1,
    unit_price: { amount: '1590.00', currency: 'DOP' },
    subtotal: { amount: '1590.00', currency: 'DOP' },
    total: { amount: '1590.00', currency: 'DOP' },
    metadata: {
      image: '/placeholder.svg',
      size: 'M',
      color: 'Negro',
    },
  },
];

test.describe('UX audit captures', () => {
  test('capture storefront key screens', async ({ page }, testInfo) => {
    const outDir = '../.runtime/tmp/ux-audit';
    const prefix = testInfo.project.name;

    await page.goto('/');
    await page.screenshot({ path: `${outDir}/${prefix}-home.png`, fullPage: true });

    await page.goto('/catalogo');
    await page.screenshot({ path: `${outDir}/${prefix}-catalog.png`, fullPage: true });

    await page.goto('/product/naster-flow-dress');
    await page.screenshot({ path: `${outDir}/${prefix}-product.png`, fullPage: true });

    await page.goto('/');
    await page.evaluate(
      ({ guestKey, guestItems }) => {
        window.localStorage.setItem(guestKey, JSON.stringify(guestItems));
      },
      { guestKey: GUEST_CART_KEY, guestItems: seedGuestCart }
    );

    await page.goto('/cart');
    await page.screenshot({ path: `${outDir}/${prefix}-cart.png`, fullPage: true });

    await page.goto('/checkout');
    await page.screenshot({ path: `${outDir}/${prefix}-checkout.png`, fullPage: true });
  });
});
