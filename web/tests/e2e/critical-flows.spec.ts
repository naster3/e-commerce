import { expect, test } from '@playwright/test';

const GUEST_CART_KEY = 'naster_guest_cart_v1';
const ACCESS_TOKEN_KEY = 'access_token';
const AUTH_TOKEN_KEY = 'auth_token';
const REFRESH_TOKEN_KEY = 'refresh_token';
const USER_KEY = 'user';

const seedGuestCart = [
  {
    id: 'SKU-NOVA-001__nosize__nocolor',
    sku: 'SKU-NOVA-001',
    name: 'NOVA Essential Tee',
    qty: 1,
    unit_price: { amount: '1590.00', currency: 'DOP' },
    subtotal: { amount: '1590.00', currency: 'DOP' },
    total: { amount: '1590.00', currency: 'DOP' },
    metadata: {},
  },
];

test.beforeEach(async ({ page }) => {
  await page.addInitScript(
    ({
      guestKey,
      accessTokenKey,
      authTokenKey,
      refreshTokenKey,
      userKey,
    }) => {
      window.localStorage.removeItem(guestKey);
      window.localStorage.removeItem(accessTokenKey);
      window.localStorage.removeItem(authTokenKey);
      window.localStorage.removeItem(refreshTokenKey);
      window.localStorage.removeItem(userKey);
    },
    {
      guestKey: GUEST_CART_KEY,
      accessTokenKey: ACCESS_TOKEN_KEY,
      authTokenKey: AUTH_TOKEN_KEY,
      refreshTokenKey: REFRESH_TOKEN_KEY,
      userKey: USER_KEY,
    }
  );
});

test('home -> catalogo navigation works', async ({ page }) => {
  await page.goto('/');

  await expect(page.getByRole('link', { name: /carrito/i })).toBeVisible();
  await expect(page.getByPlaceholder(/buscar producto/i)).toBeVisible();

  await page.getByRole('link', { name: /comprar ahora/i }).click();
  await expect(page).toHaveURL(/\/catalogo$/);
  await expect(page.getByRole('button', { name: /filtros/i })).toBeVisible();
});

test('commerce protected route redirects to login when no session', async ({ page }) => {
  await page.goto('/commerce/orders');
  await expect(page).toHaveURL(/\/commerce\/login$/);
  await expect(page.getByRole('heading', { name: /iniciar sesi/i })).toBeVisible();
});

test('guest checkout validates and confirms order', async ({ page }) => {
  await page.addInitScript(
    ({ guestKey, guestItems }) => {
      window.localStorage.setItem(guestKey, JSON.stringify(guestItems));
    },
    { guestKey: GUEST_CART_KEY, guestItems: seedGuestCart }
  );

  await page.goto('/checkout');
  await expect(page.getByRole('heading', { name: /checkout/i })).toBeVisible();
  await expect(page.locator('aside').getByText(/^total final$/i)).toBeVisible();

  await page.getByRole('button', { name: /pagar ahora/i }).click();
  await expect(page.getByText(/ingresa tu nombre/i)).toBeVisible();
  await expect(page.getByText(/debes aceptar terminos/i)).toBeVisible();

  await page.getByRole('textbox', { name: /^Nombre$/ }).fill('Ana');
  await page.getByRole('textbox', { name: /^Apellido$/ }).fill('Lopez');
  await page.getByRole('textbox', { name: /^Correo$/ }).fill('ana.lopez@example.com');
  await page.getByRole('textbox', { name: /^Telefono$/ }).fill('8091234567');
  await page.getByRole('textbox', { name: /^Direccion$/ }).fill('Av. Winston Churchill 123');
  await page.getByRole('textbox', { name: /^Ciudad$/ }).fill('Santo Domingo');
  await page.getByRole('textbox', { name: /^Provincia$/ }).fill('Distrito Nacional');

  await page.getByPlaceholder('Nombre en tarjeta').fill('Ana Lopez');
  await page.getByPlaceholder('Numero de tarjeta').fill('4242424242424242');
  await page.getByPlaceholder('MM/AA').fill('12/30');
  await page.getByPlaceholder('CVV').fill('123');

  await page.getByLabel(/acepto terminos/i).check();
  await page.getByRole('button', { name: /pagar ahora/i }).click();

  await expect(page).toHaveURL(/\/order-success\//);
  await expect(page.getByRole('heading', { name: /pedido confirmado/i })).toBeVisible();
});
