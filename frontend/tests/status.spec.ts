import { test, expect } from '@playwright/test'
import { execFileSync } from 'node:child_process'

function fixture(...args: string[]) {
  return execFileSync('../.venv/Scripts/python.exe', ['../backend/browser_fixture.py', ...args], {encoding:'utf8'})
}

test('F01 · sesión, perfil, catálogo, recuperación y cierre en móvil', async ({page}) => {
  test.setTimeout(90000)
  const account = JSON.parse(fixture())
  try {
    await page.goto('/#perfil')
    await expect(page.getByRole('heading',{name:'Iniciar sesión'})).toBeVisible()
    await page.getByLabel('Usuario').fill(account.username)
    await page.getByLabel('Contraseña',{exact:true}).fill('clave-incorrecta')
    await page.getByText('Ingresar',{exact:true}).click()
    await expect(page.getByRole('alert')).toContainText('incorrectos')
    await page.locator('#pass').fill(account.password)
    await page.getByText('Ingresar',{exact:true}).click()
    await expect(page.getByText('Hola, Ana')).toBeVisible()
    await expect(page.getByText('Flexión de codo')).toBeVisible()
    await expect(page.getByText('Abducción de hombro')).toBeVisible()
    await page.getByText('Mi perfil').click()
    await page.reload()
    await expect(page.getByText(account.username)).toBeVisible()
    await page.getByText('Estado del sistema').click()
    await expect(page.getByText('Sistema conectado')).toBeVisible()
    const retry = page.getByRole('button',{name:'Volver a comprobar'})
    await page.route('**/api/movimientos', route => route.fulfill({status:503}))
    await retry.click()
    await expect(page.getByText('Sin conexión')).toBeVisible()
    await page.unroute('**/api/movimientos')
    await retry.click()
    await expect(page.getByText('Sistema conectado')).toBeVisible()
    await page.setViewportSize({width:375,height:812})
    expect(await page.evaluate(()=>document.body.scrollWidth)).toBeLessThanOrEqual(375)
    await page.getByLabel('Abrir menú').click()
    await page.getByText('Cerrar sesión').click()
    await page.reload()
    await expect(page.getByText('Iniciar sesión')).toBeVisible()
    expect(await page.evaluate(()=>document.body.scrollWidth)).toBeLessThanOrEqual(375)
  } finally {
    fixture(account.id)
  }
})
