import { useEffect, useRef, useState } from 'react'
import { Camera, CirclePlay, Pause, Play, RotateCcw, X } from 'lucide-react'
import { decompressFrames, parseGIF } from 'gifuct-js'
import { apiRequest } from './patientApi'
import './movementGuide.css'

const guides = {
  flexion_codo: {
    name:'Flexión de codo', plane:'Sagital', view:'De perfil',
    setup:'Coloca el lado evaluado hacia la cámara. Mantén visibles el hombro, el codo y la muñeca.',
    action:'Con el brazo junto al tronco, dobla el codo acercando el antebrazo al hombro. Vuelve a la posición inicial.',
    formula:'180° menos el ángulo interior del codo.',
  },
  abduccion_hombro: {
    name:'Abducción de hombro', plane:'Frontal', view:'De frente',
    setup:'Sitúate frente a la cámara. Deja espacio lateral y mantén visibles la cadera, el hombro y el codo.',
    action:'Desde el costado, eleva el brazo hacia un lado sin inclinar el tronco. Vuelve a la posición inicial.',
    formula:'Ángulo entre el tronco y el brazo, con vértice en el hombro.',
  },
}
type Code = keyof typeof guides
type Sample = {angulo:number; geometrico:number; duracion:number}
type Clip = {angles: Sample[]; patches:{image:ImageData; x:number; y:number}[]}

async function loadClip(code:Code):Promise<Clip>{
  const [file,angles]=await Promise.all([
    fetch('/guias/'+code+'.gif',{signal:AbortSignal.timeout(10000)}),
    apiRequest<Sample[]>('/angulos/guia/'+code)
  ])
  if(!file.ok)throw Error()
  const gif=parseGIF(await file.arrayBuffer())
  const decoded=decompressFrames(gif,true)
  if(decoded.length!==angles.length || gif.lsd.width!==512 || gif.lsd.height!==480)throw Error()
  // Los GIF locales usan disposición 1: conservar el lienzo entre parches opacos.
  const patches=decoded.map(({dims,patch,disposalType,delay},i)=>{
    if(disposalType!==1 || delay!==angles[i].duracion)throw Error()
    return {x:dims.left,y:dims.top,image:new ImageData(new Uint8ClampedArray(patch),dims.width,dims.height)}
  })
  return {angles,patches}
}

function Player({code}:{code:Code}){
  const canvas=useRef<HTMLCanvasElement>(null)
  const [clip,setClip]=useState<Clip>()
  const [frame,setFrame]=useState(0)
  const [playing,setPlaying]=useState(()=>!window.matchMedia('(prefers-reduced-motion: reduce)').matches)
  const [failed,setFailed]=useState(false)
  const [retry,setRetry]=useState(0)
  const previous=useRef(-1)
  const info=guides[code]
  useEffect(()=>{
    let active=true
    loadClip(code).then(value=>{if(active)setClip(value)}).catch(()=>{if(active)setFailed(true)})
    return ()=>{active=false}
  },[code,retry])
  useEffect(()=>{
    const ctx=canvas.current?.getContext('2d')
    if(!clip||!ctx)return
    const start=previous.current<frame?previous.current+1:0
    for(let i=start;i<=frame;i++){
      const patch=clip.patches[i]
      ctx.putImageData(patch.image,patch.x,patch.y)
    }
    previous.current=frame
    if(!playing)return
    const timer=window.setTimeout(()=>setFrame((frame+1)%clip.angles.length),clip.angles[frame].duracion)
    return ()=>window.clearTimeout(timer)
  },[clip,frame,playing])
  const angle=clip?.angles[frame]
  const degrees=(value:number)=>value.toLocaleString('es-BO',{maximumFractionDigits:1})+'°'
  return <div className="guide-body">
    <div className="guide-player">
      {failed?<div role="alert">No se pudo cargar el ejemplo.<button onClick={()=>{setFailed(false);setRetry(retry+1)}}>Reintentar</button></div>:
      <>
        <canvas ref={canvas} width={512} height={480} role="img" aria-label={info.name+' del lado derecho. '+info.action}/>
        {!clip&&<p role="status">Cargando demostración…</p>}
        <div className="guide-controls">
          <button disabled={!clip} aria-label={playing?'Pausar':'Reproducir'} onClick={()=>setPlaying(!playing)}>
            {playing?<Pause size={18}/>:<Play size={18}/>}
          </button>
          <input aria-label="Fotograma de la guía" type="range" min={0} max={(clip?.angles.length??1)-1}
            value={frame} disabled={!clip} onChange={e=>{setPlaying(false);setFrame(Number(e.target.value))}}/>
          <button disabled={!clip} aria-label="Reiniciar" onClick={()=>{setFrame(0);setPlaying(true)}}><RotateCcw size={18}/></button>
        </div>
      </>}
    </div>
    <div className="guide-instructions">
      <div className="guide-view"><Camera size={18}/>{info.view} · Plano {info.plane.toLowerCase()}</div>
      <h3>Posición de la cámara</h3><p>{info.setup}</p>
      <h3>Movimiento</h3><p>{info.action}</p>
      <div className="guide-angle">
        <div>Ángulo del ejemplo <b data-testid="guide-angle">{angle?degrees(angle.angulo):'—'}</b></div>
        <p>{info.formula}</p>
        {angle&&code==='flexion_codo'&&<small>Ángulo interior · {degrees(angle.geometrico)}</small>}
      </div>
    </div>
  </div>
}

function GuideDialog({initial,close}:{initial:Code;close:()=>void}){
  const ref=useRef<HTMLDialogElement>(null)
  const [selected,setSelected]=useState(initial)
  useEffect(()=>{
    const node=ref.current!
    node.showModal()
    return ()=>node.close()
  },[])
  return <dialog className="movement-guide" ref={ref} onCancel={close} aria-labelledby="guide-title">
    <div className="guide-heading">
      <h2 id="guide-title">Guía de movimiento</h2>
      <button aria-label="Cerrar guía" onClick={close}><X size={22}/></button>
    </div>
    <div className="guide-options">{(Object.keys(guides) as Code[]).map(key=>
      <button key={key} aria-pressed={key===selected} onClick={()=>setSelected(key)}>{guides[key].name}</button>)}</div>
    <Player key={selected} code={selected}/>
    <p className="guide-caption">Demostración del lado derecho. La amplitud es ilustrativa. Sigue las indicaciones del fisioterapeuta sin forzar el movimiento.</p>
  </dialog>
}

export function GuideButton({code}:{code?:string}){
  const [open,setOpen]=useState(false)
  const initial=code==='abduccion_hombro'?'abduccion_hombro':'flexion_codo'
  return <>
    <button className="guide-launch" aria-haspopup="dialog" aria-label={code?'Ver guía de '+guides[initial].name:'Guía de movimiento'}
      onClick={()=>setOpen(true)}><CirclePlay size={19}/>{code?'Ver guía':'Guía de movimiento'}</button>
    {open&&<GuideDialog initial={initial} close={()=>setOpen(false)}/>}
  </>
}
