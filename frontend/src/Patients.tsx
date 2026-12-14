import { useEffect, useState } from 'react'
import { ArrowLeft, ArrowRight, ChevronRight, Pencil, Search, UserPlus, UsersRound } from 'lucide-react'
import { Video } from 'lucide-react'
import { Evolution } from './Evolution'
import { SessionHistory } from './Sessions'
import { PatientForm } from './PatientForm'
import { dateLabel, request, type Summary, type Directory, type Patient, type Staff } from './patientApi'
import './patients.css'

function Identity({p}:{p:Summary}) {
  return <span className="identity"><b className="avatar">{p.nombres[0]}{p.apellidos[0]}</b>
    <span><strong>{p.nombres} {p.apellidos}</strong><small>{p.codigo}</small></span></span>
}

function Status({active}:{active:boolean}) {
  return <span className={'patient-status '+(active?'active':'')}>{active?'Activo':'Inactivo'}</span>
}

function Detail({p, onSave}:{p:Patient; onSave:(value:Patient)=>void}) {
  const [error,setError]=useState('')
  const [busy,setBusy]=useState(false)
  async function toggle() {
    const message = p.activo?'¿Inactivar esta ficha? Se conservarán sus datos.':'¿Reactivar esta ficha?'
    if (!window.confirm(message)) return
    setBusy(true)
    try {
      onSave(await request<Patient>('/'+p.id+'/estado',{activo:!p.activo,version:p.version},'PATCH'))
      setError('')
    } catch(err) { setError((err as Error).message) }
    finally { setBusy(false) }
  }
  const fields = [
    ['Documento de identidad',p.documento], ['Fecha de nacimiento',dateLabel(p.nacimiento)],
    ['Teléfono',p.telefono], ['Fisioterapeuta responsable',p.responsable+(p.responsable_activo?'':' (inactivo)')],
    ['Fecha de registro',dateLabel(p.creado_en)], ['Última actualización',dateLabel(p.actualizado_en)],
  ]
  return <>
    <a className="back" href="#pacientes"><ArrowLeft size={17}/>Volver a pacientes</a>
    <div className="line"><h1>Ficha del paciente</h1>
      <div className="line">
        <a className="secondary" href={'#pacientes/'+p.id+'/editar'}><Pencil size={17}/>Editar ficha</a>
        <a className="primary" href={'#videos/'+p.id}><Video size={18}/>{p.activo?'Subir y ver videos':'Ver videos'}</a>
      </div>
    </div>
    <section className="sheet">
      <div className="line"><Identity p={p}/><Status active={p.activo}/></div>
      <dl className="pair">{fields.map(([name,value])=><div key={name}><dt>{name}</dt><dd>{value||'Sin registrar'}</dd></div>)}</dl>
      <div className="history"><h2>Antecedentes relevantes</h2><p>{p.antecedentes||'Sin registrar'}</p></div>
      {error && <p role="alert">{error}</p>}
      <div className="buttons">{p.activo && <a href={'#agenda/nueva/'+p.id}>Programar cita</a>}<button disabled={busy} className={p.activo?'danger':'secondary'} onClick={toggle}>{p.activo?'Inactivar paciente':'Reactivar paciente'}</button></div>
    </section>
    <Evolution key={p.id} patient={p.id}/>
    <SessionHistory patientId={p.id}/>
  </>
}

const path = () => location.hash.split('/').slice(1).join('/')
export function Patients({user}:{user:string}) {
  const [route,setRoute]=useState(path)
  const [staff,setStaff]=useState<Staff[]>([])
  const [query,setQuery]=useState('')
  const [state,setState]=useState('active')
  const [owner,setOwner]=useState('')
  const [page,setPage]=useState(1)
  const [directory,setDirectory]=useState<Directory>()
  const [patient,setPatient]=useState<Patient>()
  const [error,setError]=useState('')
  const [retry,setRetry]=useState(0)
  const [id,action]=route.split('/')
  const creating=id==='nuevo'
  useEffect(()=>{
    const change=()=>{setRoute(path());window.scrollTo(0,0)}
    window.addEventListener('hashchange',change)
    return ()=>window.removeEventListener('hashchange',change)
  },[])
  useEffect(()=>{
    let current=true
    setError('')
    setDirectory(undefined)
    if(id) setPatient(undefined)
    const fail=(e:Error)=>{if(current)setError(e.message)}
    if (!staff.length || creating || action==='editar') {
      request<Staff[]>('/responsables').then(rows=>{if(current)setStaff(rows)}).catch(fail)
    }
    if (id && !creating && !/^[0-9a-f-]{36}$/i.test(id)) {
      setError('La dirección de la ficha no es válida.')
      return ()=>{current=false}
    }
    if (id && !creating) {
      request<Patient>('/'+encodeURIComponent(id)).then(p=>{if(current)setPatient(p)}).catch(fail)
    }
    const timer=window.setTimeout(()=>{
      if (id) return
      request<Directory>('/buscar',{texto:query,activo:state==='all'?null:state==='active',
        responsable_id:owner||null,pagina:page}).then(data=>{
          if(!current)return
          if(!data.items.length && page>1) setPage(1)
          else setDirectory(data)
        }).catch(fail)
    },query?240:0)
    return ()=>{current=false;clearTimeout(timer)}
  },[route,query,state,owner,page,retry])

  function saved(p:Patient) {
    setPatient(p)
    setPage(1)
    setQuery('')
    setState(p.activo?'active':'inactive')
    setOwner('')
    location.hash='pacientes/'+p.id
  }

  const loading=<p role="status">Cargando…</p>
  if(error)return <div className="patients"><a className="back" href="#pacientes">Pacientes</a><p role="alert">{error}</p><button className="secondary" onClick={()=>setRetry(retry+1)}>Reintentar</button></div>
  if(id){
    if(!creating && patient?.id!==id)return loading
    return <div className="patients">{creating || action==='editar'
      ? staff.length ? <PatientForm key={route} patient={creating?undefined:patient} staff={staff} user={user} onSave={saved}/> : loading
      : patient && <Detail key={id} p={patient} onSave={saved}/>}</div>
  }
  const filtered=!!(query||owner||state!=='active')
  return <div className="patients">
    <div className="line"><h1>Pacientes</h1><a className="primary" href="#pacientes/nuevo"><UserPlus size={19}/>Nuevo paciente</a></div>
    <div className="directory">
      <div className="filters">
        <div className="field"><Search/><input type="search" aria-label="Buscar paciente" placeholder="Nombre, código o documento" maxLength={180} value={query} onChange={e=>{setQuery(e.target.value);setPage(1)}}/></div>
        <select aria-label="Estado" value={state} onChange={e=>{setState(e.target.value);setPage(1)}}>
          <option value="active">Activos</option><option value="inactive">Inactivos</option><option value="all">Todos</option>
        </select>
        <select aria-label="Responsable" value={owner} onChange={e=>{setOwner(e.target.value);setPage(1)}}>
          <option value="">Todo el equipo</option>{staff.map(s=><option value={s.id} key={s.id}>{s.nombre} (@{s.usuario})</option>)}
        </select>
      </div>
      {!directory ? <div className="empty">{loading}</div> : directory.total===0 ?
        <div className="empty"><UsersRound size={36}/><h2>{filtered?'Sin coincidencias':'Aún no hay pacientes activos'}</h2>
          {filtered?<button className="secondary" onClick={()=>{setQuery('');setState('active');setOwner('');setPage(1)}}>Limpiar filtros</button>:
          <p>Usa «Nuevo paciente» para registrar una ficha compartida con el equipo.</p>}</div> :
        <>
          <div className="row head"><span>Paciente</span><span>Documento</span><span>Responsable</span><span>Estado</span></div>
          {directory.items.map(p=><a className="row" href={'#pacientes/'+p.id} key={p.id}>
            <Identity p={p}/><span className="doc">{p.documento||'—'}</span><span className="owner">{p.responsable}</span>
            <Status active={p.activo}/><ChevronRight size={18}/>
          </a>)}
          <div className="pager"><span>{directory.total} {directory.total===1?'paciente':'pacientes'}</span>
            <button aria-label="Anterior" disabled={page===1} onClick={()=>setPage(page-1)}><ArrowLeft size={17}/></button>
            {page} de {Math.ceil(directory.total/10)}
            <button aria-label="Siguiente" disabled={page*10>=directory.total} onClick={()=>setPage(page+1)}><ArrowRight size={17}/></button>
          </div>
        </>}
    </div>
  </div>
}
