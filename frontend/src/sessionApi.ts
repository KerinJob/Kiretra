export type SessionRow = {
  id:string; paciente_id:string; cita_id:string|null; paciente:string; codigo:string
  inicio:string; fin:string|null; atendio:string; cantidad:number
}
export type Attempt = {
  id:string; medicion_id:string; movimiento:string; nombre:string; lado:'I'|'D'; repeticion:number
  numero:number; creado_en:string; estado:'pendiente'|'revisable'|'confirmado'|'fallido'|'descartado'
  incidencias:Record<string,number>; motivo:string|null; angulo:number|null; cuadro:number|null
  tiempo_ms:number|null; confirmado_por:string|null; confirmado_en:string|null; modalidad:string
  analizado_por:string; fotogramas:number|null; validos:number|null; algoritmo:string; protocolo:string
}
export type Evaluation = {
  intentos:Attempt[]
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
