import { type Attempt, timestamp } from './sessionApi'
import { degrees, reasons } from './VideoOverlay'

export const retryReasons:Record<string,string>={
  encuadre:'Corregir encuadre',orientacion:'Ajustar orientación',movimiento:'Repetir movimiento',
  seguimiento:'Pérdida de seguimiento',tecnico:'Problema técnico',revision:'Revisar la toma',
}
const labels={
  pendiente:'Análisis pendiente',revisable:'Sin confirmar',confirmado:'Confirmado',
  fallido:'Sin lectura',descartado:'Descartado',
}

export function Measurements({attempts}:{attempts:Attempt[]}){
  if(!attempts.length)return null
  const groups=new Map<string,Attempt[]>()
  for(const item of attempts){
    if(!groups.has(item.medicion_id))groups.set(item.medicion_id,[])
    groups.get(item.medicion_id)!.push(item)
  }
  return <section className="measurements" aria-label="Mediciones de la evaluación">
    <h3>Mediciones</h3>
    {Array.from(groups,([id,items])=>{
      const last=items[items.length-1]
      return <details key={id}>
        <summary>
          <span>{last.nombre} · {last.lado==='D'?'Derecho':'Izquierdo'}<small>Repetición {last.repeticion} · {items.length===1?'1 intento':items.length+' intentos'}</small></span>
          <strong className={last.angulo==null?'unconfirmed':''}>{last.angulo==null?labels[last.estado]:degrees(last.angulo)}</strong>
        </summary>
        {items.map(item=><div key={item.id} className="attempt">
          <b>Intento {item.numero} · {labels[item.estado]}{item.angulo!=null?' · '+degrees(item.angulo):''}</b>
          <span>{timestamp(item.creado_en)} · {item.analizado_por} · Uso {item.modalidad}</span>
          {item.motivo&&<span>Motivo del reintento · {retryReasons[item.motivo]}</span>}
          {item.cuadro!=null&&item.confirmado_en&&<span>Cuadro {item.cuadro+1} · {item.tiempo_ms} ms · Confirmó {item.confirmado_por} · {timestamp(item.confirmado_en)}</span>}
          {item.fotogramas!=null&&<span>{item.validos} de {item.fotogramas} cuadros válidos · {item.algoritmo} · Protocolo {item.protocolo}</span>}
          {Object.entries(item.incidencias).map(([cause,count])=><span key={cause}>{reasons[cause]??cause} · {count}</span>)}
        </div>)}
      </details>
    })}
  </section>
}
