import { useState, type FormEvent } from 'react'
import { ArrowLeft, Check, TriangleAlert } from 'lucide-react'
import { request, SameName, type Patient, type Staff } from './patientApi'

type Props = { patient?: Patient; staff: Staff[]; user: string; onSave: (patient:Patient)=>void }

export function PatientForm({patient, staff, user, onSave}:Props) {
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [match, setMatch] = useState('')
  const back = patient ? '#pacientes/'+patient.id : '#pacientes'
  const today = new Intl.DateTimeFormat('sv-SE',{timeZone:'America/La_Paz'}).format(new Date())
  const owner = patient?.responsable_id ?? staff.find(s=>s.usuario===user)?.id
  async function save(event:FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const fields = Object.fromEntries(new FormData(event.currentTarget))
    setBusy(true)
    setError('')
    try {
      const payload = {...fields, confirmar_homonimo: !!match, version: patient?.version}
      const saved = await request<Patient>(patient?'/'+patient.id:'', payload, patient?'PUT':'POST')
      onSave(saved)
    } catch (err) {
      if (err instanceof SameName) setMatch(err.message)
      else setError((err as Error).message)
    } finally { setBusy(false) }
  }
  return <>
    <a className="back" href={back}><ArrowLeft size={17}/>{patient?'Volver a la ficha':'Volver a pacientes'}</a>
    <h1>{patient?'Editar paciente':'Nuevo paciente'}</h1>
    <form className="sheet" onSubmit={save} onChange={()=>{setMatch('');setError('')}} autoComplete="off">
      <h2>Datos personales</h2>
      <p>Los campos con * son obligatorios.</p>
      <fieldset disabled={busy}>
        <div className="pair">
          <label>Nombres *<input name="nombres" defaultValue={patient?.nombres} required maxLength={90} pattern=".*\S.*" /></label>
          <label>Apellidos *<input name="apellidos" defaultValue={patient?.apellidos} required maxLength={90} pattern=".*\S.*" /></label>
          <label>Documento de identidad<input name="documento" defaultValue={patient?.documento??''} maxLength={32}/></label>
          <label>Fecha de nacimiento<input name="nacimiento" type="date" max={today} defaultValue={patient?.nacimiento??''}/></label>
          <label>Teléfono<input name="telefono" type="tel" defaultValue={patient?.telefono??''} maxLength={30}/></label>
          <label>Fisioterapeuta responsable *
            <select name="responsable_id" defaultValue={patient?.responsable_activo===false?'':owner} required>
              <option value="">Selecciona un profesional</option>
              {staff.map(s=><option key={s.id} value={s.id}>{s.nombre} (@{s.usuario})</option>)}
            </select>
          </label>
        </div>
        <label>Antecedentes relevantes
          <textarea name="antecedentes" rows={3} maxLength={2000} defaultValue={patient?.antecedentes??''}
            placeholder="Información general para el equipo de fisioterapia"/>
        </label>
        {match && <div className="warning" role="alert"><TriangleAlert size={18}/>Ya existe la ficha {match} con este nombre. Confirma solo si corresponde a otra persona.</div>}
        {error && <p role="alert">{error}</p>}
        <div className="buttons">
          <a href={back}>Cancelar</a>
          <button className="primary"><Check size={18}/>{busy?'Guardando…':match?'Confirmar homónimo':patient?'Guardar cambios':'Registrar paciente'}</button>
        </div>
      </fieldset>
    </form>
  </>
}
