import { useEffect, useState } from 'react'
import { ArrowLeft, ArrowRight, CalendarDays, ChevronRight, ClipboardList, FilePlus2, Pencil, RefreshCw, Search } from 'lucide-react'
import { apiRequest } from './patientApi'
import { timestamp, type History, type Session, type Evaluation } from './sessionApi'
import { Video } from 'lucide-react'
import { Measurements } from './Measurements'
import { Capture } from './Capture'
import { GuideButton } from './MovementGuide'
import { ClinicalForm } from './ClinicalForm'
import './sessions.css'

function SessionStatus({closed}:{closed:boolean}){
  return <span className={'tag '+(closed?'completada':'en_atencion')}>{closed?'Completada':'En atención'}</span>
}

export function SessionHistory({patientId}:{patientId?:string}){
  const [history,setHistory]=useState<History>()
  const [query,setQuery]=useState('')
  const [status,setStatus]=useState('all')
  const [page,setPage]=useState(1)
  const [retry,setRetry]=useState(0)
  const [error,setError]=useState('')
  useEffect(()=>{
    let active=true
    setError('');setHistory(undefined)
    const timer=setTimeout(()=>{
      apiRequest<History>('/sesiones/buscar',{
        paciente_id:patientId,texto:query,pagina:page,abierta:status==='all'?null:status==='open',
      }).then(data=>{if(active)setHistory(data)}).catch(e=>{if(active)setError(e.message)})
    },query?220:0)
    return ()=>{active=false;clearTimeout(timer)}
  },[query,status,page,retry,patientId])
  return <section className="care history-section">
    {patientId?<h2>Historial de sesiones</h2>:<div className="care-flex">
      <h1>Sesiones</h1><a className="primary" href="#agenda"><CalendarDays size={18}/>Ir a la agenda</a>
    </div>}
    <div className="care-card list">
      <div className="care-flex list-tools">
        {!patientId&&<div className="field"><Search/><input type="search" value={query} aria-label="Buscar por paciente" placeholder="Nombre o código del paciente" maxLength={180} onChange={e=>{setQuery(e.target.value);setPage(1)}}/></div>}
        <select value={status} aria-label="Estado de sesión" onChange={e=>{setStatus(e.target.value);setPage(1)}}>
          <option value="all">Todas las sesiones</option><option value="open">En atención</option><option value="closed">Completadas</option>
        </select>
        <button aria-label="Actualizar sesiones" onClick={()=>setRetry(retry+1)}><RefreshCw size={18}/></button>
      </div>
      {error?<p role="alert">{error}</p>:!history?<p className="care-empty">Consultando sesiones…</p>:
        !history.total?<div className="care-empty"><ClipboardList size={30}/><strong>{query||status!=='all'?'Sin coincidencias':'Aún no hay sesiones'}</strong>
          {!patientId&&!query&&status==='all'&&<p>Inicia una atención desde la agenda, con o sin cita.</p>}</div>:
        <>
          {history.items.map(row=><a className="care-row" key={row.id} href={'#sesiones/'+row.id}>
            <span><strong>{patientId?timestamp(row.inicio):row.paciente}</strong>
              <small>{patientId?(row.cita_id?'Con cita':'Sin cita'):row.codigo+' · '+timestamp(row.inicio)}</small></span>
            <span>{row.atendio}<small>{row.cantidad===1?'1 evaluación':row.cantidad+' evaluaciones'}</small></span>
            <SessionStatus closed={!!row.fin}/><ChevronRight size={18}/>
          </a>)}
          <div className="pager"><span>{history.total===1?'1 sesión':history.total+' sesiones'}</span>
            <button aria-label="Página anterior" disabled={page===1} onClick={()=>setPage(page-1)}><ArrowLeft size={16}/></button>
            {page} de {Math.ceil(history.total/10)}
            <button aria-label="Página siguiente" disabled={page*10>=history.total} onClick={()=>setPage(page+1)}><ArrowRight size={16}/></button>
          </div>
        </>}
    </div>
  </section>
}

function SessionDetail({id}:{id:string}){
  const [session,setSession]=useState<Session>()
  const [capture,setCapture]=useState<Evaluation>()
  const [form,setForm]=useState<{mode:'note'|'evaluation';evaluation?:Evaluation}>()
  const [busy,setBusy]=useState(false)
  const [error,setError]=useState('')
  const [message,setMessage]=useState('')
  const [retry,setRetry]=useState(0)
  useEffect(()=>{
    let active=true
    window.scrollTo(0,0)
    setError('');setSession(undefined);setMessage('')
    apiRequest<Session>('/sesiones/'+encodeURIComponent(id)).then(s=>{if(active)setSession(s)})
      .catch(e=>{if(active)setError(e.message)})
    return ()=>{active=false}
  },[id,retry])
  async function finish(){
    if(!confirm('¿Finalizar la atención? La ficha quedará disponible solo para consulta.'))return
    setBusy(true);setError('');setMessage('')
    try{
      await apiRequest('/agenda/sesiones/'+id+'/cerrar',{version:session?.version})
      setRetry(v=>v+1)
    }catch(e){setError((e as Error).message)}
    finally{setBusy(false)}
  }
  function saved(value:Session){
    setSession(value);setForm(undefined);setMessage('Cambios guardados.');setError('')
  }
  return <div className="care">
    <div className="care-flex"><a className="care-link" href="#sesiones"><ArrowLeft size={17}/>Todas las sesiones</a>
      <button disabled={busy} aria-label="Actualizar ficha de atención" onClick={()=>setRetry(v=>v+1)}><RefreshCw size={17}/></button></div>
    {error&&<p role="alert">{error}</p>}
    {!session?!error&&<p className="care-empty">Cargando ficha…</p>:<>
      <div className="care-flex care-heading"><h1>Ficha de atención</h1>
        {!session.fin&&<button className="outline" disabled={busy} onClick={finish}>Finalizar atención</button>}</div>
      <section className="care-card">
        <div className="care-flex"><div><a className="care-name" href={'#pacientes/'+session.paciente_id}>{session.paciente}</a>
          <small>{session.codigo} · {session.cita_id?'Con cita':'Sin cita'}</small></div>
          <div className="care-flex"><a className="care-link" href={'#videos/'+session.paciente_id}><Video size={17}/>Videos del paciente</a>
            <SessionStatus closed={!!session.fin}/></div></div>
        <dl className="care-grid">
          <div><dt>Inicio</dt><dd>{timestamp(session.inicio)}</dd></div>
          <div><dt>Fin</dt><dd>{session.fin?timestamp(session.fin):'En curso'}</dd></div>
          <div><dt>Responsable habitual</dt><dd>{session.responsable}</dd></div>
          <div><dt>Profesional programado</dt><dd>{session.programado??'Sin cita'}</dd></div>
          <div><dt>Atendido por</dt><dd>{session.atendio}</dd></div>
          {session.motivo_sustitucion&&<div><dt>Motivo de sustitución</dt><dd>{session.motivo_sustitucion}</dd></div>}
          {session.motivo_cita&&<div><dt>Motivo de cita</dt><dd>{session.motivo_cita}</dd></div>}
        </dl>
        {session.antecedentes_generales&&<details><summary>Antecedentes actuales del paciente</summary><p>{session.antecedentes_generales}</p></details>}
      </section>
      {message&&<p role="status" className="ag-notice">{message}</p>}
      <section className="care-card">
        <div className="care-flex"><h2>Observaciones de la sesión</h2>
          {!session.fin&&<button disabled={busy} className="care-link" onClick={()=>setForm({mode:'note'})}><Pencil size={16}/>{session.observaciones?'Editar observaciones':'Anotar'}</button>}</div>
        <p>{session.observaciones||'Sin observaciones generales.'}</p>
        {session.anotado_en&&<small>{session.anotado_por} · {timestamp(session.anotado_en)}</small>}
      </section>
      <div className="care-flex evaluations-heading"><h2>Evaluaciones ({session.cantidad})</h2>
        {!session.fin&&<button disabled={busy} className="primary" onClick={()=>setForm({mode:'evaluation'})}><FilePlus2 size={18}/>Nueva evaluación</button>}</div>
      {!session.cantidad&&<div className="care-card care-empty"><ClipboardList size={30}/>Sin evaluaciones registradas.</div>}
      {session.evaluaciones.map(e=><section className="care-card" key={e.id}>
        <div className="care-flex"><strong>Evaluación · {timestamp(e.fecha)}</strong>
          {!session.fin&&<button disabled={busy} className="care-link" onClick={()=>setForm({mode:'evaluation',evaluation:e})}><Pencil size={16}/>Editar evaluación</button>}</div>
        <small>Registró {e.autor}{e.actualizado_en!==e.fecha?' · Editó '+e.editor+' · '+timestamp(e.actualizado_en):''}</small>
        <dl className="care-grid findings">
          <div><dt>Motivo de consulta</dt><dd>{e.motivo}</dd></div>
          {e.antecedentes&&<div><dt>Antecedentes</dt><dd>{e.antecedentes}</dd></div>}
          {e.diagnostico_profesional&&<div><dt>Diagnóstico del fisioterapeuta</dt><dd>{e.diagnostico_profesional}</dd></div>}
          {e.observaciones&&<div><dt>Observaciones de la evaluación</dt><dd>{e.observaciones}</dd></div>}
        </dl>
        <Measurements attempts={e.intentos}/>
        <div className="evaluation-tools">
          {!session.fin&&<button disabled={busy} className="take-video" onClick={()=>setCapture(e)}><Video size={17}/>Capturar video</button>}
          <GuideButton/>
        </div>
      </section>)}
      {capture&&!session.fin&&<Capture session={session} evaluation={capture} close={()=>{setCapture(undefined);setRetry(v=>v+1)}}/>}
      {form&&<ClinicalForm {...form} session={session} onSaved={saved} onCancel={()=>setForm(undefined)}/>}
    </>}
  </div>
}

export function Sessions(){
  const read=()=>location.hash.split('/')[1]??''
  const [id,setId]=useState(read)
  useEffect(()=>{
    function change(){setId(read());window.scrollTo(0,0)}
    window.addEventListener('hashchange',change)
    return ()=>window.removeEventListener('hashchange',change)
  },[])
  return id?<SessionDetail key={id} id={id}/>:<SessionHistory/>
}
