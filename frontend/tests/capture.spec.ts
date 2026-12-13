import { test, expect } from '@playwright/test'
import { execFileSync } from 'node:child_process'

const python='../.venv/Scripts/python.exe'
function fixture(...args:string[]) {
  return execFileSync(python,['../backend/browser_fixture.py',...args],{encoding:'utf8'})
}

test('F05 · consentimiento, cámara denegada, archivo, grabación y liberación',async({page},info)=>{
  test.setTimeout(300000)
  page.setDefaultTimeout(20000)
  const account=JSON.parse(fixture())
  const headers={'X-Kiretra':'1'}
  async function post(path:string,data:object){
    const res=await page.request.post('/api/'+path,{headers,data})
    expect(res.ok()).toBeTruthy()
    return res.json()
  }
  try{
    await post('login',{usuario:account.username,clave:account.password})
    const patient=await post('pacientes',{nombres:'Toma',apellidos:account.username,responsable_id:account.id})
    const session=await post('agenda/sesiones',{paciente_id:patient.id,atendio_id:account.id})
    const record=await post('sesiones/'+session.id+'/evaluaciones',{motivo:'Control de movimiento',version:1})
    await page.addInitScript(()=>{
      let first=true
      Object.defineProperty(navigator.mediaDevices,'getUserMedia',{value:async(options:MediaStreamConstraints)=>{
        if(options.audio!==false)throw Error('La captura no debe pedir audio')
        if(first){first=false;throw new DOMException('Sin permiso','NotAllowedError')}
        const canvas=document.createElement('canvas')
        canvas.width=320;canvas.height=240
        const ctx=canvas.getContext('2d')!
        const stream=canvas.captureStream(10)
        const track=stream.getVideoTracks()[0]
        const timer=setInterval(()=>{
          if(track.readyState==='ended'){
            clearInterval(timer);document.body.dataset.track='ended';return
          }
          ctx.fillStyle='#103f36'
          ctx.fillRect(0,0,320,240)
          ctx.fillStyle='#adf2ac'
          ctx.fillRect((performance.now()/10)%300,100,20,20)
        },50)
        return stream
      }})
    })
    await page.goto('/#sesiones/'+session.id)
    await page.getByText('Capturar video').click()
    const modal=page.getByRole('dialog')
    const proceed=modal.getByRole('button',{name:'Confirmar y continuar'})
    await expect(proceed).toBeDisabled()
    await expect(page.locator('input[type=file]')).toHaveCount(0)
    await modal.getByLabel('Movimiento',{exact:true}).selectOption('abduccion_hombro')
    await modal.getByLabel('Uso de la toma').selectOption('piloto')
    await modal.getByLabel('Izquierdo').check()
    await modal.getByLabel('Referencia del consentimiento').fill('A')
    await expect(modal.getByRole('alert')).toContainText('64 caracteres')
    await modal.getByLabel('Referencia del consentimiento').fill('P-01-TEST')
    await expect(proceed).toBeDisabled()
    await modal.getByRole('checkbox').check()
    await page.screenshot({path:info.outputPath('consentimiento.png')})
    await proceed.click()
    await modal.getByText('Usar cámara').click()
    await expect(modal.getByRole('alert')).toContainText('denegado')
    const picker=page.locator('input[type=file]')
    await picker.setInputFiles({name:'invalido.mp4',mimeType:'video/mp4',buffer:Buffer.from('error')})
    await expect(modal.getByRole('alert')).toContainText('reproducir')
    await modal.getByText('Descartar y repetir').click()
    const buffer=execFileSync(python,['-c',"import sys;sys.path.insert(0,'../backend');from test_capture import video,sample_image;sys.stdout.buffer.write(video('libx264',image=sample_image()[:666]))"])
    await picker.setInputFiles({name:'prueba.mp4',mimeType:'video/mp4',buffer})
    const analyze=modal.getByRole('button',{name:'Analizar toma'})
    await expect(analyze).toBeDisabled()
    await modal.getByLabel(/Ya anoté/).check()
    await expect(analyze).toBeEnabled()
    await modal.getByText('Girar · 0°').click()
    await modal.getByText('Espejo').click()
    await expect(modal.getByText('Espejo')).toHaveAttribute('aria-pressed','true')
    for(let i=1;i<4;i++)await modal.getByText('Girar · '+i*90+'°').click()
    await modal.getByText('Espejo').click()
    await analyze.click()
    await expect(modal.getByText(/4 de 4 fotogramas/)).toBeVisible({timeout:60000})
    await expect(modal.locator('.pose-lines circle')).toHaveCount(3)
    await expect(modal.locator('.pose-lines path')).toHaveCount(2)
    await expect(modal.getByTestId('current-angle')).toContainText('°')
    await page.screenshot({path:info.outputPath('analisis.png')})
    await modal.getByText('Ocultar trazado').click()
    await expect(modal.locator('.pose-lines')).toHaveCount(0)
    await modal.getByText('Mostrar trazado').click()
    await modal.getByRole('button',{name:'Reproducir'}).click()
    await expect(modal.getByText('Cuadro 4 de 4')).toBeVisible()
    await modal.getByRole('slider').fill('100')
    await expect(modal.getByText('Cuadro 2 de 4')).toBeVisible()
    await modal.getByText(/Sin propuesta estable/).waitFor()
    await modal.getByText('Siguiente ›').click()
    await expect(modal.getByText('Cuadro 3 de 4')).toBeVisible()
    await modal.getByText('‹ Anterior').click()
    await modal.getByText('Seleccionar cuadro 2').click()
    await expect(modal.getByText(/Selección ·/)).toBeVisible()
    await modal.getByText('Siguiente ›').click()
    await modal.getByText('Ver selección').click()
    await expect(modal.getByText('Cuadro 2 de 4')).toBeVisible()
    // Prueba determinista del visor con el mismo MP4 y resultados sintéticos.
    await modal.getByText('Girar · 0°').click()
    await modal.getByText('Espejo').click()
    await expect(modal.getByText(/Selección ·/)).toHaveCount(0)
    await expect(modal.locator('.pose-lines')).toHaveCount(0)
    await expect(analyze).toBeDisabled()
    await modal.getByLabel(/Ya anoté/).check()
    await modal.getByLabel('Motivo del reintento').selectOption('orientacion')
    const routePattern='**/api/capturas/*/analizar?*'
    await page.route(routePattern,route=>route.fulfill({json:{
      ancho:666,alto:1000,duracion_ms:400,fotogramas:4,validos:3,incidencias:{sin_persona:1},
      movimiento:'abduccion_hombro',lado:'I',referencias:['cadera','hombro','codo'],
      ventanas:[{inicio:2,fin:3,cuadro:2,variacion:0}],
      cuadros:[
        {tiempo_ms:0,angulo:0,puntos:[[.5,.8],[.5,.5],[.5,.7]],incidencia:null},
        {tiempo_ms:100,angulo:null,puntos:null,incidencia:'sin_persona'},
        {tiempo_ms:200,angulo:90,puntos:[[.5,.8],[.5,.5],[.9,.5]],incidencia:null},
        {tiempo_ms:300,angulo:90,puntos:[[.5,.8],[.5,.5],[.9,.5]],incidencia:null},
      ],
    }}))
    await analyze.click()
    await expect(modal.getByText(/3 de 4 fotogramas/)).toBeVisible()
    await modal.getByText('Ir a la propuesta').click()
    await expect(modal.getByText('Cuadro 3 de 4')).toBeVisible()
    await modal.getByText(/Delimitar tramo/).click()
    await modal.getByText('Marcar fin').click()
    await expect(modal.getByText(/Sin propuesta estable/)).toBeVisible()
    await modal.getByText('Todo el video').click()
    await expect(modal.getByText('Ir a la propuesta')).toBeVisible()
    const seek=modal.getByRole('slider')
    await seek.fill('0')
    await expect(modal.getByTestId('current-angle')).toHaveText(/^0[.,]0°$/)
    await expect(modal.locator('.pose-lines circle')).toHaveCount(3)
    await seek.fill('100')
    await expect(modal.getByTestId('no-angle')).toBeVisible()
    await expect(modal.getByText('Seleccionar cuadro 2')).toBeDisabled()
    await expect(modal.locator('.pose-lines')).toHaveCount(0)
    await seek.fill('200')
    await expect(modal.getByTestId('current-angle')).toHaveText(/^90[.,]0°$/)
    const frame=await modal.locator('.clip-frame video').boundingBox()
    const end=await modal.locator('.pose-lines circle').last().boundingBox()
    expect(Math.abs(end!.x+end!.width/2-(frame!.x+frame!.width/2+frame!.height*.666*.4))).toBeLessThan(2)
    expect(Math.abs(end!.y+end!.height/2-(frame!.y+frame!.height/2))).toBeLessThan(2)
    await page.unroute(routePattern)
    await modal.getByText('Descartar y repetir').click()
    await page.setViewportSize({width:375,height:812})
    await modal.getByText('Usar cámara').click()
    await modal.getByText('Grabar',{exact:true}).click()
    await modal.getByRole('button',{name:/Detener · [1-9]/}).click()
    await expect(page.locator('body')).toHaveAttribute('data-track','ended')
    await expect(analyze).toBeDisabled()
    await modal.getByLabel(/Ya anoté/).check()
    await expect(analyze).toBeDisabled()
    await modal.getByLabel('Motivo del reintento').selectOption('seguimiento')
    await expect(analyze).toBeEnabled()
    await analyze.click()
    await expect(modal.getByText('Sin lectura válida. Repite la toma.')).toBeVisible({timeout:60000})
    expect(await modal.evaluate(n=>n.scrollWidth<=n.clientWidth)).toBeTruthy()
    await expect(modal.locator('.pose-lines')).toHaveCount(0)
    await expect(modal.getByTestId('current-angle')).toHaveText('—')
    await page.screenshot({path:info.outputPath('toma.png')})
    page.on('dialog',d=>d.accept())
    await modal.getByLabel('Cerrar captura').click()
    const measurements=page.getByRole('region',{name:'Mediciones de la evaluación'})
    await expect(measurements).toContainText('2 intentos')
    await expect(measurements).toContainText('Sin lectura')
    await page.setViewportSize({width:1280,height:800})
    await page.getByText('Capturar video').click()
    await modal.getByLabel('Movimiento',{exact:true}).selectOption('abduccion_hombro')
    await modal.getByLabel('Uso de la toma').selectOption('habitual')
    await modal.getByLabel('Izquierdo').check()
    await modal.getByLabel('Repetición',{exact:true}).selectOption('1')
    await modal.getByLabel('Referencia del consentimiento').fill('P-02-TEST')
    await modal.getByRole('checkbox').check()
    await proceed.click()
    await picker.setInputFiles({name:'prueba.mp4',mimeType:'video/mp4',buffer})
    await expect(analyze).toBeDisabled()
    await modal.getByLabel('Motivo del reintento').selectOption('encuadre')
    await analyze.click()
    await expect(modal.getByText(/4 de 4 fotogramas/)).toBeVisible({timeout:60000})
    await modal.getByText('Siguiente ›').click()
    await modal.getByText('Seleccionar cuadro 2').click()
    const angle=await modal.getByTestId('current-angle').innerText()
    const localUrl=await modal.locator('.clip-frame video').getAttribute('src')
    expect(localUrl).toMatch(/^blob:/)
    const readable=()=>page.evaluate(async url=>{
      try{return (await fetch(url!)).ok}catch{return false}
    },localUrl)
    expect(await readable()).toBeTruthy()
    await modal.getByText('Confirmar y guardar').click()
    await expect(measurements.locator('summary')).toContainText(angle)
    expect(await readable()).toBeFalsy()
    await post('agenda/sesiones/'+session.id+'/cerrar',{version:record.version})
    await page.reload()
    await expect(page.getByText('Completada',{exact:true})).toBeVisible()
    await expect(page.getByText('Capturar video')).toHaveCount(0)
    await measurements.locator('summary').click()
    await expect(measurements).toContainText('Intento 3 · Confirmado · '+angle)
    await expect(measurements).toContainText('Cuadro 2 · 100 ms')
    await expect(measurements).toContainText('Sin persona detectada')
    await expect(measurements).toContainText('Corregir encuadre')
    await measurements.scrollIntoViewIfNeeded()
    await page.screenshot({path:info.outputPath('mediciones.png')})
    await page.setViewportSize({width:375,height:812})
    expect(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBeTruthy()
  }finally{fixture(account.id)}
})
