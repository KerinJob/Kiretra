import { useEffect, useRef, useState, type FormEvent } from 'react'
import { Check, X } from 'lucide-react'
import { apiRequest } from './patientApi'
import type { Evaluation, Session } from './sessionApi'

type Props = {
  session:Session
  mode:'note'|'evaluation'
  evaluation?:Evaluation
  onCancel:()=>void
  onSaved:(value:Session)=>void
}

export function ClinicalForm({session, mode, evaluation, onCancel, onSaved}:Props){
  const dialog=useRef<HTMLDialogElement>(null)
  const [busy,setBusy]=useState(false)
  const [error,setError]=useState('')
  const changed=useRef(false)
  const note=mode==='note'
  const title=note?'Observaciones de la sesión':evaluation?'Editar evaluación':'Nueva evaluación'
  useEffect(()=>{
    const node=dialog.current!
    node.showModal()
    function warn(event:BeforeUnloadEvent){
      if(changed.current){event.preventDefault();event.returnValue=true}
    }
    window.addEventListener('beforeunload',warn)
    return ()=>{window.removeEventListener('beforeunload',warn);node.close()}
  },[])
  function cancel(){
    if(!busy&&(!changed.current||confirm('¿Descartar los cambios sin guardar?')))onCancel()
  }
  async function save(event:FormEvent<HTMLFormElement>){
    event.preventDefault()
    const body={...Object.fromEntries(new FormData(event.currentTarget)),version:session.version}
    const route='/sesiones/'+session.id+(note?'':'/evaluaciones'+(evaluation?'/'+evaluation.id:''))
    setBusy(true);setError('')
    try{
      const data=await apiRequest<Session>(route,body,note?'PATCH':evaluation?'PUT':'POST')
      changed.current=false
      onSaved(data)
    }catch(e){setError((e as Error).message);setBusy(false)}
  }
  return <dialog ref={dialog} className="clinical-form" aria-labelledby="clinical-title" onCancel={e=>{e.preventDefault();cancel()}}>
    <div className="care-flex"><h2 id="clinical-title">{title}</h2>
      <button disabled={busy} type="button" aria-label="Cerrar formulario" onClick={cancel}><X size={20}/></button>
    </div>
    <p>{session.paciente} · {session.codigo}</p>
    <form onSubmit={save} onChange={()=>{changed.current=true}} autoComplete="off">
      <fieldset disabled={busy}>
        {!note&&<>
          <label>Motivo de consulta *
            <input name="motivo" required maxLength={500} pattern=".*\S.*" defaultValue={evaluation?.motivo}/>
          </label>
          <label>Antecedentes de esta evaluación
            <textarea name="antecedentes" rows={2} maxLength={2000} defaultValue={evaluation?.antecedentes??''}/>
          </label>
          <label>Diagnóstico del fisioterapeuta
            <textarea name="diagnostico_profesional" rows={2} maxLength={2000} defaultValue={evaluation?.diagnostico_profesional??''}/>
          </label>
        </>}
        <label>{note?'Observaciones generales':'Observaciones de la evaluación'}
          <textarea name="observaciones" rows={note?6:3} maxLength={4000} defaultValue={(note?session.observaciones:evaluation?.observaciones)??''}/>
        </label>
        {error&&<p role="alert">{error}</p>}
        <div className="care-actions"><button type="button" onClick={cancel}>Cancelar</button>
          <button className="primary"><Check size={17}/>{busy?'Guardando…':note?'Guardar observaciones':evaluation?'Guardar cambios':'Guardar evaluación'}</button>
        </div>
      </fieldset>
    </form>
  </dialog>
}
