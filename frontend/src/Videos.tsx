import './videos.css'
import { useEffect, useRef, useState, type FormEvent } from 'react'
import { ArrowLeft, ArrowRight, ChevronRight, CloudUpload, Film, Play, ScanLine, Search, Trash2, UserPlus, X } from 'lucide-react'
import { request, apiRequest, type Directory, type Patient, type Staff } from './patientApi'
import { timestamp, type Session, type History, type Evaluation } from './sessionApi'
import { Capture, type StoredClip } from './Capture'
import { degrees } from './VideoOverlay'
import { load, today, clock, type Entry } from './schedule'
import './videos.css'

type Item=Omit<StoredClip,'blob'>&{
  nombre:string; creado_en:string; duracion_ms:number; autor:string
  angulo:number|null; sesion_id:string|null
}
const route=()=>location.hash.split('/')[1]??''
const library=(id:string)=>'/'+id+'/videos'
const url=(patient:string,id:string)=>'/api/pacientes'+library(patient)+'/'+id
const title=(v:Item)=>v.nombre+' · '+(v.lado==='I'?'Izquierdo':'Derecho')

function PatientPicker(){
  const [query,setQuery]=useState('')
  const [page,setPage]=useState(1)
  const [data,setData]=useState<Directory>()
  const [error,setError]=useState('')
  useEffect(()=>{
    let current=true
    setData(undefined);setError('')
    const timer=setTimeout(()=>request<Directory>('/buscar',{texto:query,pagina:page}).then(value=>{
      if(current)setData(value)
    }).catch(e=>{if(current)setError(e.message)}),180)
    return ()=>{current=false;clearTimeout(timer)}
  },[query,page])
  return <>
    <div className="line"><h1>Videos de pacientes</h1>
      <a className="secondary" href="#pacientes/nuevo"><UserPlus size={18}/>Nuevo paciente</a>
    </div>
    <p>Elige a quién pertenece el video para subirlo o revisar sus tomas.</p>
    <div className="sheet video-picker">
      <div className="field"><Search/><input type="search" autoFocus aria-label="Buscar paciente" placeholder="Buscar por nombre, código o documento" value={query} onChange={e=>{setPage(1);setQuery(e.target.value)}}/></div>
      {error?<p role="alert">{error}</p>:!data?<p>Buscando pacientes…</p>:!data.total?<p>No hay pacientes activos con estos datos.</p>:
        data.items.map(p=><a key={p.id} href={'#videos/'+p.id} className="video-patient">
          <b className="avatar">{p.nombres[0]}{p.apellidos[0]}</b>
          <span>{p.nombres} {p.apellidos}<small>{p.codigo} · {p.responsable}</small></span>
          <ChevronRight size={19}/>
        </a>)}
      {data&&data.total>10&&<div className="pager">
        <button disabled={page===1} onClick={()=>setPage(page-1)} aria-label="Anterior"><ArrowLeft/></button>
        {page} de {Math.ceil(data.total/10)}
        <button disabled={page*10>=data.total} onClick={()=>setPage(page+1)} aria-label="Siguiente"><ArrowRight/></button>
      </div>}
    </div>
  </>
}

function Upload({patient,done}:{patient:Patient;done:()=>void}){
  const [file,setFile]=useState<File>()
  const [preview,setPreview]=useState('')
  const [busy,setBusy]=useState(false)
  const [error,setError]=useState('')
  const [ready,setReady]=useState(false)
  const input=useRef<HTMLInputElement>(null)
  useEffect(()=>{
    if(!file){setPreview('');return}
    const src=URL.createObjectURL(file)
    setPreview(src)
    return ()=>URL.revokeObjectURL(src)
  },[file])
  function choose(value?:File){
    if(!value||busy)return
    setError('');setReady(false);setFile(undefined)
    if(!['video/mp4','video/webm'].includes(value.type)||!value.size||value.size>40*1024*1024){
      setError('Selecciona un video MP4 o WebM de hasta 40 MiB.');return
    }
    setFile(value)
  }
  async function save(event:FormEvent<HTMLFormElement>){
    event.preventDefault()
    if(!file||busy||!ready)return
    const form=new FormData(event.currentTarget)
    const ref=String(form.get('ref')).trim()
    if(!/^[A-Za-z0-9][A-Za-z0-9._/-]{2,63}$/.test(ref))return setError('Usa un código de consentimiento de 3 a 64 caracteres sin espacios.')
    setBusy(true);setError('')
    try{
      const query=new URLSearchParams({movimiento:String(form.get('movement')),lado:String(form.get('side'))})
      const res=await fetch('/api/pacientes'+library(patient.id)+'?'+query,{
        method:'POST',headers:{'X-Kiretra':'1','Content-Type':file.type,'X-Referencia':ref,'X-Conservar':'1'},
        body:file,signal:AbortSignal.timeout(150000),
      })
      if(res.status===401){location.replace('/');return}
      if(!res.ok){setError((await res.json()).detail||'No se pudo guardar el video.');return}
      setFile(undefined);setReady(false);done()
    }catch{setError('No se pudo verificar la carga. Revisa los videos del paciente antes de repetirla.')}
    finally{setBusy(false)}
  }
  return <form className="sheet video-upload" onSubmit={save}>
    <h2>Subir video</h2>
    <input disabled={busy} ref={input} hidden type="file" aria-label="Archivo de video" accept="video/mp4,video/webm,.mp4,.webm"
      onChange={e=>{choose(e.target.files?.[0]);e.target.value=''}}/>
    {!file?<button className="video-zone" type="button" onClick={()=>input.current?.click()}
      onDragOver={e=>e.preventDefault()} onDrop={e=>{e.preventDefault();choose(e.dataTransfer.files[0])}}>
      <CloudUpload size={34}/><strong>Seleccionar video</strong>
      <span>o arrástralo aquí</span><small>MP4 o WebM · 30 s · 40 MiB · 1080p</small>
    </button>:<>
      {preview&&<video key={preview} controls muted playsInline src={preview} onLoadedMetadata={e=>{
        if(Number.isFinite(e.currentTarget.duration)&&e.currentTarget.duration>30.05)setError('El video supera los 30 segundos.')
        else setReady(true)
      }} onError={()=>{setReady(false);setError('El navegador no puede reproducir este video.')}}/>}
      <div className="line"><small>{file.name}</small><button type="button" className="care-link" disabled={busy} onClick={()=>{setFile(undefined);setError('')}}>Cambiar</button></div>
      <fieldset disabled={busy}>
        <label>Movimiento<select aria-label="Movimiento" name="movement" required defaultValue="">
          <option value="" disabled>Seleccionar movimiento</option>
          <option value="flexion_codo">Flexión de codo</option><option value="abduccion_hombro">Abducción de hombro</option>
        </select></label>
        <label>Lado del paciente<select aria-label="Lado del paciente" name="side" required defaultValue="">
          <option value="" disabled>Seleccionar lado</option><option value="D">Derecho</option><option value="I">Izquierdo</option>
        </select></label>
        <label>Referencia del consentimiento<input name="ref" required maxLength={64} placeholder="Código del documento"/></label>
        <label className="video-permission"><input required type="checkbox"/>Confirmo que tengo consentimiento documentado para conservar este video en la ficha de {patient.nombres} {patient.apellidos}.</label>
        <button disabled={!ready||busy} className="primary">{busy?'Guardando…':'Guardar video en la ficha'}</button>
      </fieldset>
    </>}
    {error&&<p role="alert">{error}</p>}
    <p>La copia se guarda sin audio en este equipo. Los fisioterapeutas con acceso a la ficha podrán consultarla.</p>
  </form>
}

function Analyze({patient,item,user,close}:{patient:Patient;item:Item;user:string;close:()=>void}){
  const [session,setSession]=useState<Session>()
  const [appointments,setAppointments]=useState<Entry[]>([])
  const [staff,setStaff]=useState('')
  const [selection,setSelection]=useState('')
  const [booking,setBooking]=useState('')
  const [error,setError]=useState('')
  const [busy,setBusy]=useState(false)
  const [capture,setCapture]=useState<{session:Session;evaluation:Evaluation;source:StoredClip}>()
  const dialog=useRef<HTMLDialogElement>(null)
  useEffect(()=>{
    let active=true
    dialog.current?.showModal()
    async function loadSession(){
      const history=await apiRequest<History>('/sesiones/buscar',{paciente_id:patient.id,abierta:true})
      if(history.total){
        const s=await apiRequest<Session>('/sesiones/'+history.items[0].id)
        if(!active)return
        setSession(s);setSelection(s.evaluaciones.length===1?s.evaluaciones[0].id:s.cantidad?'':'new')
      }else{
        const bookings=(await load(today())).filter(v=>v.paciente_id===patient.id&&v.estado==='programada')
        if(!active)return
        setAppointments(bookings);setBooking(bookings[0]?.cita_id??'');setSelection('new')
      }
      const team=await request<Staff[]>('/responsables')
      if(active)setStaff(team.find(p=>p.usuario===user)!.id)
    }
    loadSession().catch(e=>{if(active)setError(e.message)})
    return ()=>{active=false}
  },[patient.id,user])
  const appointment=appointments.find(a=>a.cita_id===booking)
  async function start(e:FormEvent<HTMLFormElement>){
    e.preventDefault()
    if(busy||!staff||!selection)return
    const form=new FormData(e.currentTarget)
    setBusy(true);setError('')
    try{
      const res=await fetch(url(patient.id,item.id),{cache:'no-store'})
      if(!res.ok)throw Error('No se pudo abrir el video. Actualiza la ficha.')
      const blob=await res.blob()
      let current=session
      if(!current){
        const opened=await apiRequest<{id:string}>('/agenda/sesiones',{paciente_id:patient.id,atendio_id:staff,
          cita_id:appointment?.cita_id,version:appointment?.version,motivo_sustitucion:form.get('reason')})
        current=await apiRequest<Session>('/sesiones/'+opened.id)
        setSession(current)
      }
      let evaluation=current.evaluaciones.find(v=>v.id===selection)
      if(selection==='new'){
        const prior=current.evaluaciones
        current=await apiRequest<Session>('/sesiones/'+current.id+'/evaluaciones',{motivo:form.get('purpose'),version:current.version})
        evaluation=current.evaluaciones.find(v=>!prior.some(old=>old.id===v.id))
      }
      if(!evaluation)throw Error('Selecciona una evaluación disponible.')
      setCapture({session:current,evaluation,source:{...item,blob}})
    }catch(err){setError((err as Error).message)}
    finally{setBusy(false)}
  }
  if(capture)return <Capture {...capture} close={close}/>
  return <dialog className="capture video-start" ref={dialog} onCancel={e=>{e.preventDefault();if(!busy)close()}}>
    <div className="line"><h2>Analizar video</h2><button aria-label="Cerrar" disabled={busy} onClick={close}><X/></button></div>
    <p>{patient.nombres} {patient.apellidos} · {title(item)}</p>
    {staff?<form onSubmit={start}>
      {!session?<><p>Para registrar la medición se iniciará una atención a tu nombre.</p>
        <label>Atención<select value={booking} onChange={e=>setBooking(e.target.value)}>
          {appointments.map(a=><option key={a.cita_id} value={a.cita_id!}>Cita de hoy · {clock(a.inicio)} · {a.programado}</option>)}
          <option value="">Sin cita</option>
        </select></label>
        {staff!==(appointment?.programado_id??patient.responsable_id)&&<label>Motivo de sustitución<input name="reason" required maxLength={250}/></label>}
      </>:<label>Evaluación de la atención abierta<select value={selection} required onChange={e=>setSelection(e.target.value)}>
        <option value="" disabled>Seleccionar evaluación</option>
        {session.evaluaciones.map(v=><option key={v.id} value={v.id}>{timestamp(v.fecha)} · {v.motivo}</option>)}
        <option value="new">Crear evaluación</option>
      </select></label>}
      {selection==='new'&&<label>Motivo de la evaluación<input name="purpose" required pattern=".*\S.*" maxLength={500} defaultValue={title(item)}/></label>}
      <button className="primary" disabled={busy||!selection}>{session?'Continuar con el video':'Iniciar atención y crear evaluación'}</button>
    </form>:!error&&<p>Buscando atenciones…</p>}
    {error&&<p role="alert">{error}</p>}
  </dialog>
}

function Library({patient,user}:{patient:Patient;user:string}){
  const [list,setList]=useState<Item[]>()
  const [playing,setPlaying]=useState('')
  const [item,setItem]=useState<Item>()
  const [error,setError]=useState('')
  const [message,setMessage]=useState('')
  const [reload,setReload]=useState(0)
  useEffect(()=>{
    let active=true
    request<Item[]>(library(patient.id)).then(items=>{if(active)setList(items)}).catch(e=>{if(active)setError(e.message)})
    return ()=>{active=false}
  },[patient.id,reload])
  function refresh(note=''){
    setMessage(note);setError('');setPlaying('');setReload(n=>n+1)
  }
  async function remove(v:Item){
    if(!confirm('¿Eliminar el video de '+patient.nombres+' '+patient.apellidos+'? Se conservarán sus mediciones. Esta acción no se puede deshacer.'))return
    try{
      await request(library(patient.id)+'/'+v.id,{},'DELETE')
      refresh('Video eliminado de la ficha.')
    }catch(e){setError((e as Error).message)}
  }
  return <>
    <a className="back" href="#videos"><ArrowLeft size={17}/>Cambiar paciente</a>
    <div className="line"><h1>Videos de {patient.nombres} {patient.apellidos}</h1>
      <a className="secondary" href={'#pacientes/'+patient.id}>Ver ficha<ChevronRight size={16}/></a>
    </div>
    <p>{patient.codigo} · Responsable habitual · {patient.responsable}</p>
    <div className={patient.activo?'video-layout':''}>
      {patient.activo&&<Upload patient={patient} done={()=>refresh('Video guardado en la ficha.')}/>}
      <section className="sheet video-list">
        <h2>Videos guardados {list&&'('+list.length+')'}</h2>
        {message&&<p role="status">{message}</p>}
        {error&&<p role="alert">{error}</p>}
        {!list&&!error?<p>Cargando videos…</p>:list?.length===0?<div className="video-blank"><Film size={32}/><strong>Aún no hay videos</strong>
          <p>Las tomas guardadas aparecerán aquí para revisarlas y medir el movimiento.</p></div>:
          list?.map(v=><div className="saved-video" key={v.id}>
            <strong>{title(v)}</strong>
            <small>{timestamp(v.creado_en)} · {(v.duracion_ms/1000).toFixed(1)} s · {v.autor}</small>
            {v.angulo!=null&&<a className="care-link" href={'#sesiones/'+v.sesion_id}>Medición · {degrees(v.angulo)} <ChevronRight size={16}/></a>}
            {playing===v.id&&<video controls playsInline autoPlay muted src={url(patient.id,v.id)} onError={()=>setError('El video no está disponible. Actualiza la ficha.')}/>}
            <div className="video-buttons">
              <button onClick={()=>setPlaying(playing===v.id?'':v.id)}><Play size={16}/>{playing===v.id?'Ocultar':'Reproducir'}</button>
              {patient.activo&&<button onClick={()=>{setPlaying('');setItem(v)}}><ScanLine size={16}/>Analizar</button>}
              <button aria-label={'Eliminar video de '+title(v)} onClick={()=>remove(v)}><Trash2 size={17}/></button>
            </div>
          </div>)}
      </section>
    </div>
    {item&&<Analyze item={item} patient={patient} user={user} close={()=>{setItem(undefined);refresh()}}/>}
  </>
}

function PatientLibrary({id,user}:{id:string;user:string}){
  const [patient,setPatient]=useState<Patient>()
  const [error,setError]=useState('')
  useEffect(()=>{
    let active=true
    request<Patient>('/'+encodeURIComponent(id)).then(p=>{if(active)setPatient(p)}).catch(e=>{if(active)setError(e.message)})
    return ()=>{active=false}
  },[id])
  return patient?<Library patient={patient} user={user}/>:error?<p role="alert">{error}</p>:<p>Cargando ficha…</p>
}

export function Videos({user}:{user:string}){
  const [id,setId]=useState(route)
  useEffect(()=>{
    const change=()=>{setId(route());window.scrollTo(0,0)}
    window.addEventListener('hashchange',change)
    return ()=>window.removeEventListener('hashchange',change)
  },[])
  return <div className="patients video-page">{id?<PatientLibrary key={id} id={id} user={user}/>:<PatientPicker/>}</div>
}
