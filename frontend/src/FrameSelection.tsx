import { useState, type RefObject } from 'react'
import { apiRequest } from './patientApi'
import { degrees, goToFrame, type Report } from './VideoOverlay'

type Choice = {cuadro:number; tiempo_ms:number; angulo:number}
const time=(ms:number)=>(ms/1000).toFixed(3).replace('.',',')+' s'

export function FrameSelection({video,report,index,playing,authorization}:{
  video:RefObject<HTMLVideoElement|null>; report:Report; index:number; playing:boolean; authorization:string
}){
  const frames=report.cuadros
  const last=frames.length-1
  const [start,setStart]=useState(0)
  const [end,setEnd]=useState(last)
  const [choice,setChoice]=useState<Choice>()
  const [busy,setBusy]=useState(false)
  const [error,setError]=useState('')
  const proposal=report.ventanas.find(w=>w.inicio>=start&&w.fin<=end)
  const frame=frames[index]
  const outside=index<start||index>end
  const locked=busy||playing||!frame
  const disabled=locked||outside||frame?.angulo==null||!frame.comprobante

  async function confirm(){
    if(disabled||!video.current?.paused||video.current.seeking)return
    setBusy(true)
    setError('')
    try{
      setChoice(await apiRequest<Choice>('/capturas/'+authorization+'/confirmar',{comprobante:frame.comprobante}))
    }catch(err){setError((err as Error).message)}
    finally{setBusy(false)}
  }

  if(choice)return <section className="selection confirmed">
    <strong role="status">Confirmado · {degrees(choice.angulo)}</strong>
    <span>Cuadro {choice.cuadro+1} · {time(choice.tiempo_ms)}</span>
    <span>Selección temporal. Se pierde al cerrar o modificar la toma.</span>
    <div className="selection-actions">
      <button onClick={()=>goToFrame(video,report,choice.cuadro)}>Ver selección</button>
      <button onClick={()=>setChoice(undefined)}>Cambiar</button>
    </div>
  </section>

  return <section className="selection">
    {proposal?<><strong>Propuesta · Cuadro {proposal.cuadro+1}</strong>
      <span>{time(frames[proposal.inicio].tiempo_ms)} – {time(frames[proposal.fin].tiempo_ms)} · Variación {degrees(proposal.variacion)}</span>
      <button onClick={()=>goToFrame(video,report,proposal.cuadro)}>Ir a la propuesta</button>
    </>:<span>Sin propuesta estable. Elige un cuadro válido de la posición objetivo o repite la toma.</span>}
    <details>
      <summary>Delimitar tramo · {start+1} a {end+1}</summary>
      <p>Pausa en cada límite y marca el tramo de la posición objetivo.</p>
      <div className="selection-actions">
        <button disabled={locked||index>end} onClick={()=>setStart(index)}>Marcar inicio</button>
        <button disabled={locked||index<start} onClick={()=>setEnd(index)}>Marcar fin</button>
        <button disabled={busy} onClick={()=>{setStart(0);setEnd(last)}}>Todo el video</button>
      </div>
    </details>
    {playing?<span>Pausa para confirmar.</span>:frame&&outside?<span>Fuera del tramo marcado.</span>:null}
    <button className="primary" disabled={disabled} onClick={confirm}>
      {busy?'Verificando…':'Confirmar cuadro'+(frame?' '+(index+1):'')}
    </button>
    {error&&<span role="alert">{error}</span>}
  </section>
}
