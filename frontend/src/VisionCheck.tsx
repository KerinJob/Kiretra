import { useState } from 'react'
import { ScanLine, Play, CheckCircle2, LoaderCircle } from 'lucide-react'
import './visionCheck.css'

type Reading = {
  movimiento:'flexion_codo'|'abduccion_hombro'
  lado:'D'|'I'
  angulo:number|null
  incidencia:string|null
}
type Frame = {
  indice:number
  puntos:number
  tiempo_ms:number
  reloj:string
  lecturas:Reading[]
}
type Check = {
  mediapipe:string
  opencv:string
  algoritmo:string
  fotogramas:Frame[]
}

const movements = {flexion_codo:'Flexión de codo',abduccion_hombro:'Abducción de hombro'}
function value(frame:Frame, movement:string, side:string) {
  const item=frame.lecturas.find(r=>r.movimiento===movement && r.lado===side)
  if(item?.angulo==null)return 'Sin lectura'
  return item.angulo.toLocaleString('es-BO',{minimumFractionDigits:1,maximumFractionDigits:1})+'°'
}

export function VisionCheck({expired}:{expired:(message:string)=>void}){
  const [data,setData]=useState<Check>()
  const [index,setIndex]=useState(0)
  const [busy,setBusy]=useState(false)
  const [error,setError]=useState('')
  async function run(){
    setBusy(true)
    setError('')
    setData(undefined)
    try{
      const res=await fetch('/api/vision/comprobar',{method:'POST',headers:{'X-Kiretra':'1'},signal:AbortSignal.timeout(60000)})
      if(res.status===401)return expired('La sesión terminó. Vuelve a ingresar.')
      const result=await res.json()
      if(!res.ok){setError(result.detail||'No se completó la prueba.');return}
      setData(result)
      setIndex(2)
    }catch{
      setError('No se recibió el resultado. Revisa el servidor local y vuelve a intentarlo.')
    }finally{setBusy(false)}
  }
  const frame=data?.fotogramas[index]
  const valid=data?.fotogramas.filter(f=>f.lecturas.every(r=>r.angulo!==null)).length
  return <section className="box vision-check" aria-labelledby="vision-heading">
    <div className="vision-title"><ScanLine size={24}/><h2 id="vision-heading">Visión computacional</h2></div>
    <p>Prueba local de MediaPipe con dos cuadros vacíos y cuatro de una imagen de referencia. No utiliza la cámara ni fichas de pacientes.</p>
    <button className="primary" disabled={busy} onClick={run}>
      {busy?<LoaderCircle className="animate-spin" size={16}/>:<Play size={16}/>}
      {busy?'Procesando…':data?'Repetir prueba':'Probar detección'}
    </button>
    {error&&<p role="alert">{error}</p>}
    {data&&frame&&<>
      <div className="vision-notice" role="status"><CheckCircle2 size={18}/>
        {data.fotogramas.length} fotogramas procesados · {valid} con todas las lecturas</div>
      <h3>Revisar fotograma</h3>
      <div className="vision-timeline">{data.fotogramas.map(f=>
        <button key={f.indice} aria-pressed={f.indice===index} onClick={()=>setIndex(f.indice)}>
          {f.tiempo_ms} ms
        </button>)}</div>
      <div className="vision-frame">
        <strong>{frame.puntos?frame.puntos+' puntos detectados':'Sin persona detectada'}</strong>
        <small>{frame.reloj==='video'?'Tiempo del video':'Tiempo estimado'}</small>
      </div>
      <table aria-label="Ángulos del fotograma de prueba">
        <thead><tr><th>Movimiento</th><th>Derecho</th><th>Izquierdo</th></tr></thead>
        <tbody>{Object.entries(movements).map(([key,label])=>
          <tr key={key}><th scope="row">{label}</th><td>{value(frame,key,'D')}</td><td>{value(frame,key,'I')}</td></tr>
        )}</tbody>
      </table>
      <p className="vision-info">Valores de prueba sin validez clínica. El clip temporal se elimina al finalizar.</p>
      <small>MediaPipe {data.mediapipe} · OpenCV {data.opencv} · {data.algoritmo}</small>
    </>}
  </section>
}
