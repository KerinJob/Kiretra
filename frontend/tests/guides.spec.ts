import { test, expect } from '@playwright/test'
import { execFileSync } from 'node:child_process'

function fixture(...args:string[]) {
  return execFileSync('../.venv/Scripts/python.exe',['../backend/browser_fixture.py',...args],{encoding:'utf8'})
}

test('Guías GIF · ángulos, pausa, teclado y móvil',async({page},info)=>{
  test.setTimeout(100000)
  page.setDefaultTimeout(12000)
  const account=JSON.parse(fixture())
  try {
    await page.emulateMedia({reducedMotion:'reduce'})
    await page.goto('/')
    await page.locator('#user').fill(account.username)
    await page.locator('#pass').fill(account.password)
    await page.locator('.primary').click()
    await page.getByRole('button',{name:'Ver guía de Flexión de codo'}).click()
    const modal=page.getByRole('dialog')
    const angle=modal.getByTestId('guide-angle')
    const scrub=modal.getByRole('slider')
    const marker = (x:number,y:number)=>modal.locator('canvas').evaluate((node,point)=>{
      const [r,g,b]=node.getContext('2d')!.getImageData(point.x,point.y,1,1).data
      return r>180 && g>235 && b<160
    },{x,y})
    await expect(angle).toHaveText('0°')
    await expect.poll(()=>marker(199,388)).toBeTruthy()
    await expect(modal.getByLabel('Reproducir')).toBeVisible()
    await scrub.fill('30')
    await expect(angle).toHaveText('120°')
    await expect.poll(()=>marker(293,225)).toBeTruthy()
    await expect(modal.getByText('Ángulo interior · 60°')).toBeVisible()
    await page.screenshot({path:info.outputPath('elbow.png')})
    await modal.getByLabel('Reiniciar').click()
    await expect(angle).toHaveText('0°')
    await expect(angle).not.toHaveText('0°')
    await modal.getByLabel('Pausar').click()
    await expect(modal.getByLabel('Reproducir')).toBeVisible()
    await modal.getByRole('button',{name:'Abducción de hombro'}).click()
    await expect(angle).toHaveText('0°')
    await scrub.fill('30')
    await expect(angle).toHaveText('90°')
    await expect.poll(()=>marker(173,158)).toBeTruthy()
    await page.setViewportSize({width:375,height:812})
    expect(await modal.evaluate(el=>el.scrollWidth<=el.clientWidth)).toBeTruthy()
    await page.screenshot({path:info.outputPath('shoulder.png')})
    await scrub.press('Home')
    await expect(angle).toHaveText('0°')
    await page.keyboard.press('Escape')
    await expect(modal).toHaveCount(0)
    await page.getByRole('button',{name:'Ver guía de Abducción de hombro'}).click()
    await expect(modal.getByRole('button',{name:'Abducción de hombro'})).toHaveAttribute('aria-pressed','true')
    await expect(angle).toHaveText('0°')
    await modal.getByLabel('Cerrar guía').click()
  } finally {
    fixture(account.id)
  }
})
