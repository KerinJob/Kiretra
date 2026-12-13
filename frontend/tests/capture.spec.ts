import { test, expect } from '@playwright/test'
import { execFileSync } from 'node:child_process'

const python='../.venv/Scripts/python.exe'
function fixture(...args:string[]) {
  return execFileSync(python,['../backend/browser_fixture.py',...args],{encoding:'utf8'})
}

test('F05 · consentimiento, cámara denegada, archivo, grabación y liberación',async({page},info)=>{
  test.setTimeout(180000)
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
    await modal.getByRole('combobox').selectOption('abduccion_hombro')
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
    await expect(analyze).toBeEnabled()
    await modal.getByText('Girar · 0°').click()
    await modal.getByText('Espejo').click()
    await expect(modal.getByText('Espejo')).toHaveAttribute('aria-pressed','true')
    for(let i=1;i<4;i++)await modal.getByText('Girar · '+i*90+'°').click()
    await modal.getByText('Espejo').click()
    await analyze.click()
    await expect(modal.getByText(/4 de 4 fotogramas/)).toBeVisible({timeout:60000})
    await modal.getByText('Descartar y repetir').click()
    await page.setViewportSize({width:375,height:812})
    await modal.getByText('Usar cámara').click()
    await modal.getByText('Grabar',{exact:true}).click()
    await modal.getByRole('button',{name:/Detener · [1-9]/}).click()
    await expect(page.locator('body')).toHaveAttribute('data-track','ended')
    await expect(analyze).toBeEnabled()
    await analyze.click()
    await expect(modal.getByText('Sin lectura válida. Repite la toma.')).toBeVisible({timeout:60000})
    expect(await modal.evaluate(n=>n.scrollWidth<=n.clientWidth)).toBeTruthy()
    await page.screenshot({path:info.outputPath('toma.png')})
    page.on('dialog',d=>d.accept())
    await modal.getByLabel('Cerrar captura').click()
    await post('agenda/sesiones/'+session.id+'/cerrar',{version:record.version})
    await page.reload()
    await expect(page.getByText('Completada',{exact:true})).toBeVisible()
    await expect(page.getByText('Capturar video')).toHaveCount(0)
  }finally{fixture(account.id)}
})
