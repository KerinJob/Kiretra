export type SessionRow = {
  id:string; paciente_id:string; cita_id:string|null; paciente:string; codigo:string
  inicio:string; fin:string|null; atendio:string; cantidad:number
}
export type Evaluation = {
  id:string; motivo:string; fecha:string; antecedentes:string|null
  diagnostico_profesional:string|null; observaciones:string|null
  autor:string; editor:string; actualizado_en:string
}
export type Session = SessionRow & {
  version:number; observaciones:string|null; anotado_en:string|null; anotado_por:string|null
  programado:string|null; motivo_cita:string|null; responsable:string
  antecedentes_generales:string|null; motivo_sustitucion:string|null; evaluaciones:Evaluation[]
}
export type History = {total:number; items:SessionRow[]}
export const timestamp=(iso:string)=>new Date(iso).toLocaleString('es-BO',{
  dateStyle:'medium',timeStyle:'short',timeZone:'America/La_Paz',hour12:false,
})
