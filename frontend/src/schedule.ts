import { apiRequest } from './patientApi'

export type Entry = {
  cita_id:string|null; sesion_id:string|null; version_sesion:number|null; version:number|null
  paciente_id:string; paciente:string; codigo:string
  programado_id:string|null; programado:string|null; responsable_id:string; responsable:string
  atendio_id:string|null; atendio:string|null; apertura:string|null; cierre:string|null
  inicio:string; fin:string|null; motivo:string|null; motivo_sustitucion:string|null
  estado:'programada'|'en_atencion'|'cancelada'|'inasistencia'|'completada'
}
export const statuses = {programada:'Programada',en_atencion:'En atención',cancelada:'Cancelada',inasistencia:'Inasistencia',completada:'Completada'}
export type Panel = {mode:'create'|'edit'|'start'|'detail'; item?:Entry; patientId?:string}
export const today = ()=>new Intl.DateTimeFormat('sv-SE',{timeZone:'America/La_Paz'}).format(new Date())
export const clock = (iso:string)=>iso.slice(11,16)
export const dateOf = (day:string)=>new Date(day+'T12:00:00Z')
export const offset = (day:string,n:number)=>new Date(+dateOf(day)+86400000*n).toISOString().slice(0,10)
export const heading = (day:string)=>dateOf(day).toLocaleDateString('es-BO',{weekday:'long',day:'numeric',month:'long',timeZone:'UTC'})
export const load = (date:string,days=1,staff='')=>apiRequest<Entry[]>(
  '/agenda?desde='+date+'&dias='+days+(staff?'&profesional='+staff:''))
