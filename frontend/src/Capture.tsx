import { useEffect, useRef, useState, type FormEvent } from 'react'
import { Camera, CheckCircle2, CircleStop, FileVideo, FlipHorizontal, LockKeyhole, Pause, Play, RotateCw, ScanLine, TriangleAlert, Video, X } from 'lucide-react'
import { apiRequest } from './patientApi'
import type { Evaluation, Session } from './sessionApi'
import { GuideButton } from './MovementGuide'
import './capture.css'
import { retryReasons } from './Measurements'
import { FrameSelection } from './FrameSelection'
import { FrameSummary, Overlay, ReviewControls, reasons, useClipFrame, type Report } from './VideoOverlay'

export type StoredClip={id:string; blob:Blob; movimiento:string; lado:string; referencia:string}
type Props = {session:Session; evaluation:Evaluation; close:()=>void; source?:StoredClip}
type Authorization = {id:string; expira:string}
type Clip = {blob:Blob; url:string; label:string; mime:string}
const MAX_BYTES=40*1024*1024

export function Capture({session,evaluation,close,source}:Props){
  const dialog=useRef<HTMLDialogElement>(null)
  const live=useRef<HTMLVideoElement>(null)
  const preview=useRef<HTMLVideoElement>(null)
  const input=useRef<HTMLInputElement>(null)
  const stream=useRef<MediaStream|null>(null)
  const recorder=useRef<MediaRecorder|null>(null)
  const timer=useRef<number|undefined>(undefined)
  const generation=useRef(0)
  const objectUrl=useRef('')
  const abort=useRef<AbortController|null>(null)
  const [movement,setMovement]=useState(source?.movimiento??'flexion_codo')
  const [repeat,setRepeat]=useState<number>()
  const [retry,setRetry]=useState(false)
  const [reason,setReason]=useState('')
  const [saving,setSaving]=useState(false)
  const [side,setSide]=useState(source?.lado??'')
  const [reference,setReference]=useState(source?.referencia??'')
  const [agreed,setAgreed]=useState(false)
  const [auth,setAuth]=useState<Authorization>()
  const [camera,setCamera]=useState<'off'|'waiting'|'ready'|'recording'>('off')
  const [seconds,setSeconds]=useState(0)
  const [clip,setClip]=useState<Clip>()
  const [playing,setPlaying]=useState(false)
  const [ready,setReady]=useState(false)
  const [turn,setTurn]=useState(0)
  const [mirror,setMirror]=useState(false)
  const [report,setReport]=useState<Report>()
  const [mode,setMode]=useState(source?'habitual':'')
  const [manual,setManual]=useState(false)
  const [visible,setVisible]=useState(true)
  const index=useClipFrame(preview,report)
  const [error,setError]=useState('')
  const [busy,setBusy]=useState(false)
  const [expired,setExpired]=useState(false)
  const same=evaluation.intentos.filter(i=>i.movimiento===movement&&i.lado===side)
  const next=same.reduce((n,i)=>Math.max(n,i.repeticion+1),1)
  const repetition=repeat??next
  const confirmed=new Set(same.filter(i=>i.estado==='confirmado').map(i=>i.repeticion))
  const options=[...new Set(same.map(i=>i.repeticion))].filter(n=>!confirmed.has(n))
  const needsReason=retry||repetition!==next
  const elbow=movement==='flexion_codo'
  const validRef=/^[A-Za-z0-9][A-Za-z0-9._/-]{2,63}$/.test(reference.trim())

  function release(){
    generation.current++
    window.clearInterval(timer.current)
    const capture=recorder.current
    if(capture){
      capture.onstop=null
      capture.ondataavailable=null
      capture.onerror=null
      if(capture.state!=='inactive')capture.stop()
    }
    recorder.current=null
    stream.current?.getTracks().forEach(track=>track.stop())
    stream.current=null
    if(live.current)live.current.srcObject=null
    if(objectUrl.current)URL.revokeObjectURL(objectUrl.current)
    objectUrl.current=''
    abort.current?.abort()
    abort.current=null
  }
  function discard(){
    release()
    setManual(false);setVisible(true)
    setClip(undefined);setCamera('off');setReport(undefined);setError('')
    setPlaying(false);setReady(false);setTurn(0);setMirror(false);setBusy(false)
  }
  async function dropReview(nextAction:()=>void){
    if(saving)return
    if(auth&&report?.intento_id&&report.validos){
      setSaving(true)
      try{
        await apiRequest('/capturas/'+auth.id+'/descartar',{intento_id:report.intento_id})
      }catch(err){
        setError((err as Error).message)
        return
      }finally{setSaving(false)}
    }
    nextAction()
  }
  function leave(){
    if(saving)return
    if((clip||camera==='recording')&&!window.confirm('¿Cerrar la revisión? Se conservarán los intentos analizados.'))return
    release();close()
  }
  useEffect(()=>{
    const node=dialog.current!
    node.showModal()
    const hidden=()=>{if(document.hidden && (stream.current || live.current))discard()}
    document.addEventListener('visibilitychange',hidden)
    window.addEventListener('pagehide',release)
    return ()=>{
      document.removeEventListener('visibilitychange',hidden)
      window.removeEventListener('pagehide',release)
      release();node.close()
    }
  },[])
  useEffect(()=>{
    if(!auth)return
    const timeout=window.setTimeout(()=>{
      discard();setExpired(true);setAuth(undefined);setAgreed(false)
    },Math.max(0,Date.parse(auth.expira)-Date.now()))
    return ()=>clearTimeout(timeout)
  },[auth])

  useEffect(()=>{
    if(camera==='ready'&&live.current&&stream.current)live.current.srcObject=stream.current
  },[camera])

  async function authorize(e:FormEvent<HTMLFormElement>){
    e.preventDefault()
    if(!agreed||!side||!mode||busy)return
    setBusy(true);setError('');setExpired(false)
    try{
      setAuth(await apiRequest<Authorization>('/capturas/autorizar',{
        evaluacion_id:evaluation.id,version:session.version,movimiento:movement,lado:side,repeticion:repetition,
        referencia:reference.trim(),modalidad:mode,consentimiento:agreed,supervision:agreed,
      }))
      if(source)choose(source.blob,'Video de la ficha')
    }catch(err){setError((err as Error).message)}
    finally{setBusy(false)}
  }
  function choose(blob:Blob,label:string){
    discard()
    const mime=blob.type.split(';')[0].toLowerCase()
    if(!['video/mp4','video/webm'].includes(mime))return setError('Selecciona un archivo MP4 o WebM.')
    if(!blob.size||blob.size>MAX_BYTES)return setError('El archivo está vacío o supera los 40 MiB.')
    objectUrl.current=URL.createObjectURL(blob)
    setClip({blob,label,url:objectUrl.current,mime})
  }
  async function enable(){
    discard()
    const id=generation.current
    setCamera('waiting')
    try{
      if(!navigator.mediaDevices?.getUserMedia||typeof MediaRecorder==='undefined')throw Error()
      const feed=await navigator.mediaDevices.getUserMedia({
        audio:false,video:{width:{ideal:1280,max:1920},height:{ideal:720,max:1080},frameRate:{ideal:30,max:60}},
      })
      if(id!==generation.current){feed.getTracks().forEach(t=>t.stop());return}
      stream.current=feed
      feed.getVideoTracks()[0].onended=()=>{
        if(id===generation.current){discard();setError('Se interrumpió la cámara. Vuelve a conectarla o importa un video.')}
      }
      setCamera('ready')
    }catch(err){
      if(id!==generation.current)return
      discard()
      setError(err instanceof DOMException&&err.name==='NotAllowedError'
        ?'Permiso de cámara denegado. Puedes importar un video o cambiar el permiso del navegador.'
        :'No se pudo abrir la cámara. Comprueba la conexión o importa un video.')
    }
  }
  function record(){
    if(!stream.current)return
    try{
      const mimeType=['video/webm;codecs=vp8','video/webm;codecs=vp9','video/mp4;codecs=avc1.42E01E'].find(t=>MediaRecorder.isTypeSupported(t))
      if(!mimeType)throw Error()
      const capture=new MediaRecorder(stream.current,{mimeType,videoBitsPerSecond:4000000})
      recorder.current=capture
      const parts:Blob[]=[]
      let size=0
      capture.ondataavailable=e=>{
        size+=e.data.size
        if(size>MAX_BYTES){discard();setError('Grabación demasiado grande. Repite con una toma más corta.');return}
        if(e.data.size)parts.push(e.data)
      }
      capture.onstop=()=>choose(new Blob(parts,{type:mimeType}),'Grabación de cámara')
      capture.onerror=()=>{discard();setError('No se pudo grabar. Repite la toma o importa un video.')}
      capture.start(500)
      setCamera('recording');setSeconds(0)
      const began=performance.now()
      timer.current=window.setInterval(()=>{
        const elapsed=performance.now()-began
        setSeconds(Math.floor(elapsed/1000))
        if(elapsed>=29000 && capture.state==='recording')capture.stop()
      },200)
    }catch{discard();setError('El navegador no permite esta grabación. Puedes importar un archivo.')}
  }
  async function analyze(){
    if(!clip||!auth||!ready||busy||(needsReason&&!reason)||(mode==='piloto'&&!manual))return
    preview.current?.pause()
    setBusy(true);setError('');setReport(undefined)
    const controller=new AbortController()
    abort.current=controller
    const timeout=window.setTimeout(()=>controller.abort(),150000)
    try{
      const res=await fetch('/api/capturas/'+auth.id+'/analizar?giro='+turn+'&espejo='+mirror+(source?'&video_id='+source.id:'')+(reason?'&motivo='+reason:''),{
        method:'POST',headers:{'X-Kiretra':'1','Content-Type':clip.mime,'X-Referencia-Anotada':manual?'1':'0'},body:clip.blob,signal:controller.signal,
      })
      if(abort.current===controller&&(res.ok||res.status===422||res.status===503)){setRetry(true);setReason('')}
      if(res.status===401){window.location.replace('/');return}
      const result=await res.json()
      if(res.status===409&&result.detail?.startsWith('Indica el motivo'))setRetry(true)
      if(!res.ok)throw Error(result.detail||'No se pudo analizar el video.')
      if(abort.current===controller){
        if(!result.cuadros?.length)throw Error('Actualiza la aplicación para ver el trazado.')
        const v=preview.current
        if(!v)return
        const aspect=turn%180?v.videoHeight/v.videoWidth:v.videoWidth/v.videoHeight
        if(Math.abs(aspect/(result.ancho/result.alto)-1)>0.01){
          throw Error('El formato de imagen no coincide con la vista previa. Usa un video con píxeles cuadrados.')
        }
        setReport(result)
        setManual(false)
        dialog.current?.scrollTo(0,0)
      }
    }catch(err){
      if(abort.current===controller)setError(controller.signal.aborted?'Procesamiento interrumpido. Prueba una toma más corta.':(err as Error).message)
    }finally{
      window.clearTimeout(timeout)
      if(abort.current===controller){abort.current=null;setBusy(false)}
    }
  }

  function playPause(){
    const v=preview.current
    if(v?.paused)void v.play().catch(()=>setError('No se pudo reproducir.'))
    else v?.pause()
  }
  return <dialog ref={dialog} className={report?"capture review":"capture"} aria-labelledby="capture-title" onCancel={e=>{e.preventDefault();leave()}}>
    <div className="care-flex"><h2 id="capture-title">Video de evaluación</h2>
      <button aria-label="Cerrar captura" onClick={leave}><X size={21}/></button></div>
    <p className="capture-name">{session.paciente} · {session.codigo}</p>
    <p className="capture-reason">{evaluation.motivo}</p>
    {!auth?<form onSubmit={authorize}>
      {expired&&<p role="alert">La autorización venció. Vuelve a confirmarla.</p>}
      <label>Movimiento<select aria-label="Movimiento" disabled={busy||!!source} value={movement} onChange={e=>{setMovement(e.target.value);setRepeat(undefined);setRetry(false)}}>
        <option value="flexion_codo">Flexión de codo</option><option value="abduccion_hombro">Abducción de hombro</option>
      </select></label>
      <div className="care-flex capture-hint"><span>{elbow?'De perfil · Plano sagital':'De frente · Plano frontal'}</span><GuideButton code={movement}/></div>
      <fieldset disabled={busy||!!source} className="side"><legend>Lado del paciente</legend>
        {['D','I'].map(s=><label key={s}><input type="radio" name="lado" value={s} checked={side===s} onChange={()=>{setSide(s);setRepeat(undefined);setRetry(false)}}/>{s==='D'?'Derecho':'Izquierdo'}</label>)}
      </fieldset>
      {side&&<label>Repetición
        <select aria-label="Repetición" disabled={busy} value={repetition} onChange={e=>{setRepeat(Number(e.target.value));setRetry(false);setReason('')}}>
          <option value={next}>Nueva repetición · {next}</option>
          {options.map(n=><option key={n} value={n}>Reintentar repetición {n}</option>)}
        </select>
      </label>}
      <label className="review-mode">Uso de la toma
        <select aria-label="Uso de la toma" required disabled={busy} value={mode} onChange={e=>setMode(e.target.value)}>
          <option value="">Selecciona una opción</option>
          <option value="habitual">Evaluación habitual</option>
          <option value="piloto">Piloto con goniómetro</option>
        </select>
      </label>
      <label>Referencia del consentimiento<input autoComplete="off" value={reference} maxLength={64} placeholder="Código del documento, sin nombres" required onChange={e=>setReference(e.target.value)}/></label>
      {reference&&!validRef&&<p role="alert">Usa de 3 a 64 caracteres. Empieza con una letra o número. Ejemplo: P-01.</p>}
      <label className="consent"><input type="checkbox" checked={agreed} onChange={e=>setAgreed(e.target.checked)}/>
        Confirmo que existe consentimiento documentado para esta toma y que se realiza bajo supervisión profesional.</label>
      <p className="privacy"><LockKeyhole size={16}/>Se registran la referencia, los intentos y sus incidencias. Solo se guarda el ángulo al confirmar. {source?'El video original permanece en la ficha.':'El video se analiza sin guardarlo en la ficha.'}</p>
      <button className="primary" disabled={busy||!agreed||!side||!mode||!validRef}>Confirmar y continuar</button>
    </form>:<>
      <div className="capture-hint"><strong>{elbow?'Flexión de codo':'Abducción de hombro'} · {side==='D'?'Derecho':'Izquierdo'} · Repetición {repetition}{report?.numero?' · Intento '+report.numero:''}</strong>
        <p>{elbow?'De perfil, con hombro, codo y muñeca visibles.':'De frente, con cadera, hombro y codo visibles.'} Una persona por toma.</p></div>
      {!clip&&source&&<button className="primary" onClick={close}>Volver a videos</button>}
      {!source&&!clip&&camera==='off'&&<>
        <div className="capture-options">
          <button onClick={enable}><Video/>Usar cámara</button>
          <button onClick={()=>input.current?.click()}><FileVideo/>Importar video</button>
        </div>
        <input ref={input} type="file" hidden accept="video/mp4,video/webm,.mp4,.webm" onChange={e=>{
          const file=e.target.files?.[0];e.target.value='';if(file)choose(file,file.name)
        }}/>
        <p>MP4 o WebM · Hasta 30 s, 40 MiB y 1080p. Cámara sin audio.</p>
        <p>Esta toma se utiliza solo para medir. Para conservar una copia, usa <a className="care-link" href={'#videos/'+session.paciente_id}>Videos del paciente</a>.</p>
        <button className="capture-back" onClick={()=>{if(retry)close();else{setAuth(undefined);setAgreed(false);setError('')}}}>{retry?'Volver a la evaluación':'Cambiar datos de la toma'}</button>
      </>}
      {camera!=='off'&&<>
        <video ref={live} className="live" autoPlay playsInline muted/>
        <div className="care-flex">
          <button onClick={discard}>Cancelar cámara</button>
          {camera==='waiting'?<p>Esperando permiso…</p>:camera==='ready'?
            <button className="primary" onClick={record}><Camera size={18}/>Grabar</button>:
            <button className="stop" onClick={()=>{if(recorder.current?.state==='recording')recorder.current.stop()}}><CircleStop/>Detener · {seconds} s</button>}
        </div>
      </>}
      {clip&&<div className={report?'review-layout':''}>
        <div>
        <div className="clip-frame">
          <video ref={preview} playsInline muted preload="auto" disablePictureInPicture src={clip.url}
            style={{transform:'scaleX('+(mirror?-1:1)+') rotate('+turn+'deg)',width:turn%180?'70%':'100%',height:turn%180?'142.857142857%':'100%'}}
            onLoadedData={e=>{
              const v=e.currentTarget
              if(Number.isFinite(v.duration)&&v.duration>30.05){setError('El video supera los 30 segundos.');return}
              setReady(true)
            }} onPlay={()=>setPlaying(true)} onPause={()=>setPlaying(false)}
            onError={()=>{setReady(false);setError('No se puede reproducir el archivo. Revisa el formato o selecciona otro video.')}}/>
          {report&&visible&&<Overlay report={report} index={index}/>}
        </div>
        {report&&<ReviewControls report={report} index={index} video={preview}
          visible={visible} toggle={()=>setVisible(v=>!v)} playing={playing} playPause={playPause}/>}
        <div className="care-flex clip-tools">
          {!report&&<button disabled={!ready||busy} onClick={playPause}>
            {playing?<Pause size={17}/>:<Play size={17}/>}{playing?'Pausar':'Reproducir'}</button>}
          <button disabled={busy||saving} onClick={()=>dropReview(()=>{setTurn((turn+90)%360);setReport(undefined);setVisible(true)})}><RotateCw size={17}/>Girar · {turn}°</button>
          <button aria-pressed={mirror} disabled={busy||saving} onClick={()=>dropReview(()=>{setMirror(!mirror);setReport(undefined);setVisible(true)})}><FlipHorizontal size={17}/>Espejo</button>
        </div>
        <p className="clip-description">{clip.label} · {clip.blob.size<1048576?Math.ceil(clip.blob.size/1024)+' KiB':(clip.blob.size/1048576).toFixed(2)+' MiB'}</p>
        </div>
        <div>
        {report&&<FrameSummary report={report} index={index}/>}
        {auth&&report&&report.validos>0&&<FrameSelection report={report} index={index}
          video={preview} playing={playing} authorization={auth.id} busy={saving} setBusy={setSaving} onSaved={()=>{release();close()}}/>}
        {!report&&needsReason&&<label>Motivo del reintento
          <select disabled={busy} value={reason} onChange={e=>setReason(e.target.value)}>
            <option value="">Selecciona el motivo</option>
            {Object.entries(retryReasons).map(([code,label])=><option key={code} value={code}>{label}</option>)}
          </select>
        </label>}
        {mode==='piloto'&&!report&&<label className="consent"><input type="checkbox" disabled={busy} checked={manual} onChange={e=>setManual(e.target.checked)}/>
          Ya anoté en la ficha externa la lectura del goniómetro de esta toma, en el mismo lado y posición.</label>}
        {busy&&<p role="status">Analizando la toma en este equipo…</p>}
        {report&&<div className={report.validos?"capture-report":"capture-report retry-take"} role="status">
          <strong>{report.validos?<CheckCircle2 size={18}/>:<TriangleAlert size={18}/>}{report.validos?'Toma procesada':'Sin lectura válida. Repite la toma.'}</strong>
          <p>{report.validos} de {report.fotogramas} fotogramas con lectura · {report.ancho} × {report.alto} · {(report.duracion_ms/1000).toFixed(1)} s</p>
          {Object.entries(report.incidencias).map(([key,n])=><p key={key}>{reasons[key]??key} · {n}</p>)}
          <small>Intento registrado. El ángulo requiere confirmación.</small>
        </div>}
        <div className="care-flex clip-footer"><button disabled={saving} onClick={()=>dropReview(source?close:discard)}>{busy?'Cancelar análisis':source?'Volver a videos':'Descartar y repetir'}</button>
          {!report&&<button className="primary" disabled={!ready||busy||(needsReason&&!reason)||(mode==='piloto'&&!manual)} onClick={analyze}><ScanLine size={18}/>Analizar toma</button>}</div>
        </div>
      </div>}
    </>}
    {error&&<p role="alert">{error}</p>}
  </dialog>
}
