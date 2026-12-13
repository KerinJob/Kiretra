import { useLayoutEffect, useState, type RefObject } from 'react'
import { Eye, EyeOff, Play, Pause } from 'lucide-react'
import './videoOverlay.css'

type Point = [number,number]
type Frame = {
  calidad:number|null
  comprobante?:string
  tiempo_ms:number
  angulo:number|null
  incidencia:string|null
  puntos:[Point,Point,Point]|null
}
export type Report = {
  intento_id:string; numero:number; repeticion:number
  ventanas:{inicio:number;fin:number;cuadro:number;variacion:number}[]
  ancho:number; alto:number; duracion_ms:number; fotogramas:number; validos:number
  incidencias:Record<string,number>; movimiento:'flexion_codo'|'abduccion_hombro'
  referencias:string[]; lado:'D'|'I'; cuadros:Frame[]
}

export const reasons: Record<string,string>={
  video_invalido:'Video no válido', error_modelo:'Error del modelo', interrumpido:'Análisis interrumpido',
  sin_lectura:'Sin lectura válida', sin_persona:'Sin persona detectada', varias_personas:'Varias personas',
  punto_ausente:'Punto corporal ausente', confianza_insuficiente:'Visibilidad o presencia insuficiente',
  calidad_no_disponible:'Calidad desconocida', coordenada_invalida:'Coordenada inválida',
  fuera_de_cuadro:'Punto fuera del encuadre', segmento_degenerado:'Segmento demasiado corto',
}

// El fotograma se presenta hasta la siguiente marca, incluso en video de tasa variable.
export function indexAt(frames:Frame[],ms:number){
  let lo=0, hi=frames.length
  while(lo<hi){
    const mid=(lo+hi)>>>1
    if(frames[mid].tiempo_ms<=ms)lo=mid+1
    else hi=mid
  }
  return Math.max(0,lo-1)
}

type VideoRef = RefObject<HTMLVideoElement|null>
export function useClipFrame(video:VideoRef,report?:Report){
  const [index,setIndex]=useState(0)
  useLayoutEffect(()=>{
    const node=video.current
    if(!node||!report){setIndex(0);return}
    const update=(seconds:number)=>{
      const start=node.seekable.length?node.seekable.start(0):0
      setIndex(indexAt(report.cuadros,Math.round((seconds-start)*1000)))
    }
    const sync=()=>update(node.currentTime)
    const pending=()=>setIndex(-1)
    const finish=()=>setIndex(report.cuadros.length-1)
    sync()
    node.addEventListener('seeking',pending)
    node.addEventListener('seeked',sync)
    node.addEventListener('ended',finish)
    let handle=0
    const native=typeof node.requestVideoFrameCallback==='function'
    const draw:VideoFrameRequestCallback=(_,meta)=>{
      if(!node.seeking)update(meta.mediaTime)
      handle=node.requestVideoFrameCallback(draw)
    }
    const tick=()=>{
      if(!node.paused&&!node.seeking)sync()
      handle=requestAnimationFrame(tick)
    }
    handle=native?node.requestVideoFrameCallback(draw):requestAnimationFrame(tick)
    return ()=>{
      if(native)node.cancelVideoFrameCallback(handle)
      else cancelAnimationFrame(handle)
      node.removeEventListener('seeking',pending)
      node.removeEventListener('seeked',sync)
      node.removeEventListener('ended',finish)
    }
  },[video,report])
  return index
}

export const degrees=(angle:number)=>angle.toLocaleString('es-BO',{minimumFractionDigits:1,maximumFractionDigits:1})+'°'

export function Overlay({report,index}:{report:Report;index:number}){
  const frame=report.cuadros[index]
  if(!frame)return null
  if(frame.angulo===null||!frame.puntos||frame.incidencia){
    return <div className="unreadable" data-testid="no-angle">{reasons[frame.incidencia??'']??'Sin lectura válida'}</div>
  }
  const angle=frame.angulo
  const {ancho:w,alto:h}=report
  const [a,b,c]=frame.puntos.map(([x,y])=>[x*w,y*h])
  const elbow=report.movimiento==='flexion_codo'
  // Para el codo, el cero es la prolongación del brazo más allá del vértice.
  const sign=elbow?-1:1
  const from=Math.atan2(sign*(a[1]-b[1]),sign*(a[0]-b[0]))
  const to=Math.atan2(c[1]-b[1],c[0]-b[0])
  const sweep=Math.atan2(Math.sin(to-from),Math.cos(to-from))>=0?1:0
  const scale=Math.min(Math.max(w,h)/450,Math.min(w,h)/175)
  const radius=Math.min(52*scale,.48*Math.hypot(a[0]-b[0],a[1]-b[1]),.48*Math.hypot(c[0]-b[0],c[1]-b[1]))
  const polar=(angle:number,r=radius)=>[b[0]+Math.cos(angle)*r,b[1]+Math.sin(angle)*r]
  const boundary=polar(from,radius*1.25)
  const arc='M '+polar(from).join(' ')+' A '+radius+' '+radius+' 0 0 '+sweep+' '+polar(to).join(' ')
  const labelX=b[0]<w/2?w-94*scale:10*scale
  const labelY=b[1]<h*.22?h-46*scale:10*scale
  return <svg className="pose-lines" viewBox={'0 0 '+w+' '+h} preserveAspectRatio="xMidYMid meet"
    role="img" aria-label={'Ángulo estimado: '+degrees(frame.angulo)} data-frame={index}>
    <g fill="none" strokeLinejoin="round" strokeLinecap="round">
      {[true,false].map(outline=><g key={String(outline)} stroke={outline?'#092c25':'#aaff83'} strokeWidth={(outline?5.5:2.8)*scale}>
        <polyline points={[a,b,c].map(p=>p.join(',')).join(' ')}/>
        {elbow&&<line x1={b[0]} y1={b[1]} x2={boundary[0]} y2={boundary[1]} strokeDasharray={5*scale+' '+4*scale}/>}
        {angle>0&&<path d={arc} stroke={outline?'#132d28':'#ffdd62'}/>}
      </g>)}
      {[a,b,c].map(([x,y],i)=><circle key={i} cx={x} cy={y} r={(i===1?6:4.5)*scale}
        stroke="#123a31" strokeWidth={2*scale} fill={i===1?'#ffdf6d':'#fff'}/>)}
    </g>
    <g transform={'translate('+labelX+' '+labelY+') scale('+scale+')'}>
      <rect width="84" height="36" rx="9" fill="#092d26" opacity=".94"/>
      <text x="42" y="25" textAnchor="middle" fontSize="20" fontWeight="650" fill="white">{degrees(frame.angulo)}</text>
    </g>
  </svg>
}

export function goToFrame(video:VideoRef,report:Report,index:number){
  const node=video.current
  const frame=report.cuadros[index]
  if(!node||!frame)return
  node.pause()
  const next=report.cuadros[index+1]?.tiempo_ms??report.duracion_ms
  const start=node.seekable.length?node.seekable.start(0):0
  node.currentTime=start+(frame.tiempo_ms+Math.min(10,Math.max(0,next-frame.tiempo_ms)/2))/1000
}

export function ReviewControls({report,index,video,visible,toggle,playing,playPause}:{
  report:Report; index:number; video:VideoRef; visible:boolean; toggle:()=>void; playing:boolean; playPause:()=>void
}){
  const frame=report.cuadros[index]
  const end=report.duracion_ms
  const ms=frame?.tiempo_ms??0
  const fmt=(n:number)=>(n/1000).toFixed(2).replace('.',',')+' s'
  return <div className="review-controls">
    <div className="timeline">
      <button aria-label={playing?'Pausar':'Reproducir'} className="pose-play" onClick={playPause}>
        {playing?<Pause size={16}/>:<Play size={16}/>}
      </button>
      <span>{fmt(ms)}</span>
      <input type="range" aria-label="Posición del video" min={0} max={Math.max(1,end-1)} step={1}
        value={ms} aria-valuetext={fmt(ms)} onChange={event=>{
          const node=video.current
          if(node){
            node.pause()
            node.currentTime=(node.seekable.length?node.seekable.start(0):0)+Number(event.target.value)/1000
          }
        }}/>
      <span>{fmt(end)}</span>
    </div>
    <div className="frame-steps">
      <button disabled={index<=0} onClick={()=>goToFrame(video,report,index-1)}>‹ Anterior</button>
      <span>{frame?'Cuadro '+(index+1)+' de '+report.fotogramas:'Buscando…'}</span>
      <button disabled={!frame||index===report.cuadros.length-1} onClick={()=>goToFrame(video,report,index+1)}>Siguiente ›</button>
    </div>
    <div className="care-flex">
      <button className="toggle-pose" aria-pressed={visible} onClick={toggle}>
        {visible?<EyeOff size={16}/>:<Eye size={16}/>}{visible?'Ocultar trazado':'Mostrar trazado'}
      </button>
    </div>
  </div>
}

export function FrameSummary({report,index}:{report:Report; index:number}){
  const frame=report.cuadros[index]
  return <section className="frame-summary">
    <span>Ángulo estimado · {report.lado==='D'?'Derecho':'Izquierdo'}</span>
    <strong data-testid="current-angle">{frame?.angulo!=null?degrees(frame.angulo):'—'}</strong>
    {frame?.incidencia?<p className="issue">{reasons[frame.incidencia]??'Sin lectura válida'}</p>:
      <p>{report.movimiento==='flexion_codo'?'Hombro · Codo · Muñeca':'Cadera · Hombro · Codo'}</p>}
    {frame?.calidad!=null&&<small>Visibilidad y presencia mínimas · {Math.floor(frame.calidad*100)} %</small>}
    {frame?.puntos&&<div className="overlay-key"><span>Segmentos</span><span>Arco angular</span></div>}
  </section>
}
