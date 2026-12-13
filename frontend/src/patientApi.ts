export type Staff = { id: string; nombre: string; usuario: string }
export type Patient = {
  id: string
  codigo: string
  nombres: string
  apellidos: string
  nacimiento: string | null
  antecedentes: string | null
  documento: string | null
  telefono: string | null
  responsable_id: string
  responsable: string
  responsable_activo: boolean
  activo: boolean
  version: number
  creado_en: string
  actualizado_en: string
}
export type Summary = Pick<Patient, 'id'|'codigo'|'nombres'|'apellidos'|'documento'|'responsable'|'activo'>
export type Directory = { total: number; items: Summary[] }

export class SameName extends Error {}

export function request<T>(path: string, body?: object, method = body ? 'POST' : 'GET'): Promise<T> {
  return apiRequest<T>('/pacientes'+path, body, method)
}

export async function apiRequest<T>(path: string, body?: object, method = body ? 'POST' : 'GET'): Promise<T> {
  let result: Response
  try {
    result = await fetch('/api' + path, {
      method, body: body ? JSON.stringify(body) : undefined,
      headers: body ? {'Content-Type':'application/json','X-Kiretra':'1'} : {},
      cache:'no-store', signal: AbortSignal.timeout(10000),
    })
  } catch {
    throw new Error('Sin respuesta del servidor. Comprueba la conexión y actualiza la vista antes de reintentar.')
  }
  if (result.status === 401) {
    window.location.replace('/')
    throw new Error('Sesión vencida.')
  }
  const data = await result.json()
  if (!result.ok) {
    if (data.detail?.tipo === 'homonimo') throw new SameName(data.detail.codigo)
    throw new Error(data.detail || 'No se pudo completar la solicitud.')
  }
  return data as T
}

export const dateLabel = (value: string | null) => value
  ? new Date(value).toLocaleDateString('es-BO', {dateStyle:'medium',timeZone:value.length===10?'UTC':'America/La_Paz'})
  : 'Sin registrar'
