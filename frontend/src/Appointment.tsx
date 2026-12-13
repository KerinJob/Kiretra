import { useEffect, useRef, useState, type FormEvent } from 'react'
import { CalendarClock, Check, X } from 'lucide-react'
import { apiRequest, request, type Directory, type Staff, type Patient } from './patientApi'
import { clock, heading, load, statuses, today, type Entry, type Panel } from './schedule'

type Props = {
  panel:Panel; staff:Staff[]; day:string; user:string; close:()=>void
  done:(day:string,message:string,sessionId?:string)=>void
}
export function Appointment({panel,staff,day,user,close,done}:Props) {
  const dialog=useRef<HTMLDialogElement>(null)
  const {item}=panel
  const [mode,setMode]=useState(panel.mode)
  const [patient,setPatient]=useState<Patient>()
  const [query,setQuery]=useState('')
  const [results,setResults]=useState<Directory>()
  const [date,setDate]=useState(item?.inicio.slice(0,10)??day)
  const [from,setFrom]=useState(item?clock(item.inicio):'09:00')
  const [to,setTo]=useState(item?.fin?clock(item.fin):'10:00')
  const current=staff.find(s=>s.usuario===user)?.id??''
  const [professional,setProfessional]=useState(item?.programado_id??current)
  const [slots,setSlots]=useState<Entry[]>()
  const [busy,setBusy]=useState(false)
  const [error,setError]=useState('')
  const patientId=item?.paciente_id??patient?.id
  const expected=item?.programado_id??patient?.responsable_id
  const start=mode==='start'
  const booking=mode==='create'||mode==='edit'
  const title=mode==='create'?'Nueva cita':mode==='edit'?'Reprogramar cita':start?
    item?'Iniciar atención':'Atender sin cita':item?.cita_id?'Detalle de cita':'Atención sin cita'
  useEffect(()=>{
    const node=dialog.current!
    node.showModal()
    if(panel.patientId) void select(panel.patientId)
    return ()=>node.close()
  },[])
  useEffect(()=>{
    if(item||patient||panel.patientId)return
    let valid=true
    setResults(undefined)
    const timer=setTimeout(()=>request<Directory>('/buscar',{texto:query}).then(r=>{
      if(valid)setResults(r)
    }).catch(e=>{if(valid)setError(e.message)}),200)
    return ()=>{valid=false;clearTimeout(timer)}
  },[query,patient])
  useEffect(()=>{
    if(!booking||!date)return
    let valid=true
    setSlots(undefined)
    load(date).then(r=>{if(valid)setSlots(r)}).catch(e=>{if(valid)setError(e.message)})
    return ()=>{valid=false}
  },[date,mode])
  const conflict=slots?.find(e=>e.cita_id && e.cita_id!==item?.cita_id &&
    ['programada','en_atencion'].includes(e.estado) && (professional===e.programado_id||patientId===e.paciente_id)
    && e.fin && from<clock(e.fin) && to>clock(e.inicio))
  async function select(id:string) {
    try {
      const value=await request<Patient>('/'+id)
      setPatient(value)
      if(booking)setProfessional(value.responsable_activo ? value.responsable_id : current)
      setError('')
    }catch(e){setError((e as Error).message)}
  }
  async function run(path:string,body:object,method:string,message:string,target:string){
    setBusy(true);setError('')
    try{
      const result=await apiRequest<{id:string}>('/agenda/'+path,body,method)
      done(target,message,path==='sesiones'?result.id:undefined)
    } catch(e){setError((e as Error).message);setBusy(false)}
  }
  function save(event:FormEvent<HTMLFormElement>){
    event.preventDefault()
    const form=new FormData(event.currentTarget)
    if(start){
      void run('sesiones',{paciente_id:patientId, atendio_id:professional,cita_id:item?.cita_id,
        version:item?.version,motivo_sustitucion:form.get('motivo')},'POST','Atención iniciada.',today())
    }else{
      void run(item?'citas/'+item.cita_id:'citas',{paciente_id:item?undefined:patientId,programado_id:professional,
        fecha:date,inicio:from,fin:to,motivo:form.get('motivo'),version:item?.version},item?'PUT':'POST',
        item?'Cita reprogramada.':'Cita programada.',date)
    }
  }
  function outcome(state:'cancelada'|'inasistencia'){
    if(!item||!confirm(state==='cancelada'?'¿Cancelar esta cita y liberar el horario?':'¿Registrar que el paciente no asistió?'))return
    void run('citas/'+item.cita_id,{estado:state,version:item.version},'PATCH',
      state==='cancelada'?'Cita cancelada.':'Inasistencia registrada.',date)
  }
  return <dialog className="appt" ref={dialog} aria-labelledby="appointment-title" onCancel={event=>{event.preventDefault();if(!busy)close()}}>
    <div className="ag-line"><h2 id="appointment-title">{title}</h2><button disabled={busy} aria-label="Cerrar ventana" onClick={close}><X size={21}/></button></div>
    {item && mode==='detail'?<>
      <div className="visit-title"><span className={'tag '+item.estado}>{statuses[item.estado]}</span>
        <a href={'#pacientes/'+item.paciente_id}>{item.paciente}</a><p>{item.codigo}</p></div>
      <dl>
        <dt>{item.cita_id?'Horario reservado':'Inicio'}</dt><dd>{heading(date)} · {clock(item.inicio)}{item.fin?' – '+clock(item.fin):''}</dd>
        <dt>Responsable habitual</dt><dd>{item.responsable}</dd>
        {item.programado&&<><dt>Profesional programado</dt><dd>{item.programado}</dd></>}
        {item.motivo&&<><dt>Motivo de cita</dt><dd>{item.motivo}</dd></>}
        {item.apertura&&<><dt>Atención · {item.atendio}</dt><dd>{clock(item.apertura)} – {item.cierre?clock(item.cierre):'En curso'}</dd></>}
        {item.motivo_sustitucion&&<><dt>Motivo de sustitución</dt><dd>{item.motivo_sustitucion}</dd></>}
      </dl>
      {item.estado==='programada'&&<div className="ag-actions">
        {date===today()&&<button disabled={busy} className="primary" onClick={()=>{setMode('start');setProfessional(staff.some(s=>s.id===item.programado_id)?item.programado_id!:current)}}>Iniciar atención</button>}
        <button disabled={busy} className="outline" onClick={()=>setMode('edit')}>Reprogramar</button>
        {Date.parse(item.inicio)<=Date.now()&&<button disabled={busy} className="outline" onClick={()=>outcome('inasistencia')}>Marcar inasistencia</button>}
        <button className="cancel" disabled={busy} onClick={()=>outcome('cancelada')}>Cancelar cita</button>
      </div>}
      {item.sesion_id&&<a className="outline" href={'#sesiones/'+item.sesion_id}>Abrir ficha de atención</a>}
      {item.estado==='en_atencion'&&<button className="primary" disabled={busy} onClick={()=>{
        if(confirm('¿Finalizar esta atención?')) void run('sesiones/'+item.sesion_id+'/cerrar',{version:item.version_sesion},'POST','Atención finalizada.',date)
      }}>Finalizar atención</button>}
    </>:<form onSubmit={save} autoComplete="off">
      <fieldset disabled={busy}>
        {item||patient?<div className="picked"><strong>{item?.paciente??patient?.nombres+' '+patient?.apellidos} · {item?.codigo??patient?.codigo}</strong>
          {!item&&!panel.patientId&&<button type="button" onClick={()=>setPatient(undefined)}>Cambiar</button>}</div>:
          !panel.patientId?<><label>Buscar paciente<input type="search" maxLength={180} placeholder="Nombre, código o documento" value={query} onChange={e=>setQuery(e.target.value)}/></label>
          <div className="suggestions">{results?.items.map(p=><button type="button" key={p.id} onClick={()=>void select(p.id)}>{p.nombres} {p.apellidos} · {p.codigo}</button>)}
          {results?.total===0&&<p>Sin pacientes activos. <a href="#pacientes/nuevo">Registrar paciente</a></p>}</div></>:<p>Cargando ficha…</p>}
        <label>{start?'Profesional que atiende':'Fisioterapeuta'}
          <select required value={professional} onChange={e=>setProfessional(e.target.value)}>
            <option value="">Selecciona profesional</option>
            {staff.map(s=><option key={s.id} value={s.id}>{s.nombre} (@{s.usuario})</option>)}
          </select></label>
        {booking?<><label>Fecha<input type="date" required value={date} onChange={e=>setDate(e.target.value)}/></label>
          <div className="times"><label>Inicio<input type="time" required value={from} onChange={e=>setFrom(e.target.value)}/></label>
            <label>Fin<input type="time" required value={to} onChange={e=>setTo(e.target.value)}/></label></div>
          {from&&to&&date&&professional&&<p className="availability" role="status"><CalendarClock size={17}/>
            {to<=from?'Elige una hora final posterior.':!slots?'Consultando agenda…':conflict?
              (conflict.programado_id===professional?'Profesional':'Paciente')+' con cita de '+clock(conflict.inicio)+' a '+clock(conflict.fin!):'Sin cruces de citas en ese horario.'}</p>}
          <label>Motivo de cita (opcional)<input name="motivo" maxLength={250} defaultValue={item?.motivo??''}/></label>
        </>:patientId&&professional!==expected&&<label>Motivo de sustitución<input required name="motivo" maxLength={250}/></label>}
        <button className="primary" disabled={!patientId||(booking&&to<=from)}><Check size={18}/>{start?'Confirmar inicio':item?'Guardar cambios':'Programar cita'}</button>
      </fieldset>
    </form>}
    {error&&<p role="alert">{error}</p>}
  </dialog>
}
