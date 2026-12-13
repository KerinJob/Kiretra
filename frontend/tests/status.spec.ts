import { test, expect } from '@playwright/test'

test('muestra datos reales, informa una caída y recupera la conexión', async ({ page }) => {
  await page.goto('/')
  await expect(page.getByText('Sistema conectado')).toBeVisible()
  await expect(page.getByText('Flexión de codo')).toBeVisible()
  await expect(page.getByText('Abducción de hombro')).toBeVisible()
  await page.setViewportSize({width: 375, height: 812})
  expect(await page.evaluate(() => document.body.scrollWidth)).toBeLessThanOrEqual(375)
  const retry = page.getByRole('button', {name: 'Volver a comprobar'})
  await page.route('**/api/health', route => route.fulfill({status:503}))
  await retry.click()
  await expect(page.getByText('Base de datos sin conexión')).toBeVisible()
  await expect(page.getByText('Flexión de codo')).toHaveCount(0)
  await page.unroute('**/api/health')
  await retry.click()
  await expect(page.getByText('Sistema conectado')).toBeVisible()
})
