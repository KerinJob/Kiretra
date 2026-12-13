import { useEffect, useState } from 'react'
import { CalendarDays, CalendarPlus, ChevronLeft, ChevronRight, RefreshCw, UserRoundPlus } from 'lucide-react'
import { request, type Staff } from './patientApi'
import { Appointment } from './Appointment'
import { clock, dateOf, heading, load, offset, statuses, today, type Entry, type Panel } from './schedule'
import './agenda.css'

export function Today(){
  const [rows,setRows]=useState<Entry[]>()
  const [failed,setFailed]=useState(false)
  useEffect(()=>{load(today()).then(setRows).catch(()=>setFailed(true))},[])
  const pending=rows?.filter(row=>row.estado==='programada')
  const active=rows?.filter(row=>row.estado==='en_atencion')
  const next=pending?.find(row=>Date.parse(row.inicio)>=Date.now())
  return <a className="patient-shortcut" href="#agenda"><CalendarDays/><span>Agenda de hoy
    <small>{failed?'Consultar agenda':!pending?'Consultando…':pending.length+' programadas · '+active?.length+' en atención'+
      (next?' · Próxima a las '+clock(next.inicio):'')}</small></span><ChevronRight/></a>
}

export function Agenda({user}:{user:string}){
  const [day,setDay]=useState(today)
  const [week,setWeek]=useState(false)
  const [filter,setFilter]=useState('')
  const [panel,setPanel]=useState<Panel>()
  const [rows,setRows]=useState<Entry[]>()
  const [staff,setStaff]=useState<Staff[]>([])
  const [reload,setReload]=useState(0)
  const [error,setError]=useState('')
  const [notice,setNotice]=useState('')
  const [started,setStarted]=useState<string>()
  const monday=offset(day,-((dateOf(day).getUTCDay()+6)%7))
  const days=Array.from({length:7},(_,i)=>offset(monday,i))
  const start=week?monday:day
  const visible=week?days:[day]
  useEffect(()=>{
    const link=()=>{
      const parts=location.hash.split('/')
      if(parts[1]==='nueva' && parts[2] && /^[a-f0-9-]{36}$/i.test(parts[2])){
        setPanel({mode:'create',patientId:parts[2]})
        history.replaceState(null,'','#agenda')
      }
    }
    link()
    window.addEventListener('hashchange',link)
    return ()=>window.removeEventListener('hashchange',link)
  },[])
  useEffect(()=>{
    let valid=true
    setError('');setRows(undefined)
    Promise.all([load(start,week?7:1,filter),request<Staff[]>('/responsables')])
      .then(([entries,team])=>{if(valid){setRows(entries);setStaff(team)}})
      .catch(err=>{if(valid)setError(err.message)})
    return ()=>{valid=false}
  },[start,week,filter,reload])
  function done(date:string,message:string,sessionId?:string){
    setStarted(sessionId)
    setDay(date);setPanel(undefined);setNotice(message);setFilter('');setReload(r=>r+1)
  }
  function open(next:Panel){
    setNotice('');setPanel(next)
  }
  function go(date:string){
    if(date){setDay(date);setNotice('')}
  }
  function entries(date:string){
    return rows?.filter(e=>e.inicio.slice(0,10)===date ||
      (date===today()&&e.inicio.slice(0,10)<start&&e.estado==='en_atencion'))??[]
  }
  const step=week?7:1
  return <div className="agenda">
    <div className="ag-line">
      <h1>Agenda</h1>
      <div className="ag-actions">
        <button className="outline" disabled={!staff.length} onClick={()=>open({mode:'start'})}><UserRoundPlus size={18}/>Atender sin cita</button>
        <button className="primary" disabled={!staff.length} onClick={()=>open({mode:'create'})}><CalendarPlus size={18}/>Nueva cita</button>
      </div>
    </div>
    {notice&&<p role="status" className="ag-notice">{notice} {started&&<a className="underline font-semibold" href={'#sesiones/'+started}>Abrir ficha de atención</a>}</p>}
    <section className="planner">
      <div className="ag-line controls">
        <div className="ag-actions">
          <button className="outline" onClick={()=>go(today())}>Hoy</button>
          <button aria-label="Anterior" onClick={()=>go(offset(day,-step))}><ChevronLeft size={19}/></button>
          <input type="date" aria-label="Fecha de agenda" value={day} onChange={e=>go(e.target.value)}/>
          <button aria-label="Siguiente" onClick={()=>go(offset(day,step))}><ChevronRight size={19}/></button>
        </div>
        <div className="ag-actions">
          <select aria-label="Filtrar por profesional" value={filter} onChange={e=>setFilter(e.target.value)}>
            <option value="">Todo el equipo</option>{staff.map(s=><option key={s.id} value={s.id}>{s.nombre} (@{s.usuario})</option>)}
          </select>
          <div className="view-switch">{['Día','Semana'].map((label,i)=><button key={label} aria-pressed={week===!!i} onClick={()=>setWeek(!!i)}>{label}</button>)}</div>
          <button aria-label="Actualizar agenda" onClick={()=>setReload(r=>r+1)}><RefreshCw size={17}/></button>
        </div>
      </div>
      <div className="week-strip">{days.map(d=><button key={d} className={d===today()?'current':''} aria-pressed={d===day} aria-label={heading(d)}
        onClick={()=>{go(d);setWeek(false)}}><span>{dateOf(d).toLocaleDateString('es-BO',{weekday:'short',timeZone:'UTC'})}</span>
        <b>{Number(d.slice(-2))}</b></button>)}</div>
      {error?<p role="alert">{error}</p>:!rows?<p role="status">Cargando agenda…</p>:visible.map(date=>{
        const list=entries(date)
        return <section className="day" key={date}>
          <div className="ag-line"><h2>{heading(date)}</h2><button aria-label={'Programar el '+heading(date)}
            onClick={()=>{go(date);open({mode:'create'})}}><CalendarPlus size={18}/></button></div>
          {!list.length?<div className={'ag-empty '+(week?'compact':'')}><CalendarDays size={30}/>
            <p>Sin registros para este día</p>{!week&&<button onClick={()=>open({mode:'create'})}>Programar una cita</button>}</div>:
            list.map(e=><button key={e.cita_id??e.sesion_id} className="visit" onClick={()=>open({mode:'detail',item:e})}>
              <span><strong>{clock(e.inicio)}</strong><small>{e.fin?clock(e.fin):'En curso'}</small></span>
              <span><strong>{e.paciente}</strong><small>{e.cita_id?e.codigo:'Sin cita · '+e.codigo}{e.inicio.slice(0,10)<start?' · '+e.inicio.slice(0,10):''}</small></span>
              <span className="assigned">{e.atendio??e.programado}</span>
              <span className={'tag '+e.estado}>{statuses[e.estado]}</span><ChevronRight size={17}/>
            </button>)}
        </section>
      })}
    </section>
    {panel&&staff.length>0&&<Appointment panel={panel} user={panel.mode==='create' ? staff.find(s=>s.id===filter)?.usuario??user : user} staff={staff} day={day} close={()=>setPanel(undefined)} done={done}/>}
  </div>
}
