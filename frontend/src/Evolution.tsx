import { useEffect, useState } from 'react'
import { ChartNoAxesCombined, RefreshCw } from 'lucide-react'
import { request } from './patientApi'
import { timestamp } from './sessionApi'
import { degrees } from './VideoOverlay'
import './evolution.css'

type Reading = {
  id:string; movimiento:string; nombre:string; lado:'D'|'I'; sesion_id:string; inicio:string
  evaluacion_id:string; motivo:string; repeticion:number; angulo:number; modalidad:string; intento:number
}
type Pair = {anterior:Reading; posterior:Reading; diferencia:number}
type Visit = {id:string; inicio:string; readings:Reading[]}
const groupKey=(r:Reading)=>r.movimiento+'-'+r.lado
const title=(r:Reading)=>r.nombre+' · '+(r.lado==='D'?'Derecho':'Izquierdo')

function visitsFor(rows:Reading[]){
  const visits=new Map<string,Visit>()
  for(const r of rows){
    if(!visits.has(r.sesion_id))visits.set(r.sesion_id,{id:r.sesion_id,inicio:r.inicio,readings:[]})
    visits.get(r.sesion_id)!.readings.push(r)
  }
  return [...visits.values()]
}

function measurementLabel(visit:Visit,r:Reading){
  const evaluations=[...new Set(visit.readings.map(x=>x.evaluacion_id))]
  return (evaluations.length>1?'Eval. '+(evaluations.indexOf(r.evaluacion_id)+1)+' · ':'')+
    'Rep. '+r.repeticion+' · '+degrees(r.angulo)+' · '+r.modalidad+' · '+r.motivo
}

function Results({data}:{data:Pair}){
  const delta=Math.round(Math.abs(data.diferencia)*10)/10
  const change=(delta===0?'':data.diferencia>0?'+':'−')+degrees(delta)
  const values=[data.anterior,data.posterior]
  return <div className="evo-result">
    <div className="evo-plot" role="img" aria-label={title(data.anterior)+'. Anterior '+degrees(values[0].angulo)+
      '. Posterior '+degrees(values[1].angulo)+'. Variación '+change}>
      {values.map((r,i)=><div className="evo-bar" key={r.id}>
        <span>{i?'Posterior':'Anterior'}</span>
        <div><div style={{width:(r.angulo/180*100)+'%'}}/></div>
        <b>{degrees(r.angulo)}</b>
      </div>)}
      <div className="evo-axis"><span>0°</span><span>90°</span><span>180°</span></div>
    </div>
    <div className="evo-delta" role="status"><span>Variación</span><strong>{change}</strong><small>Posterior − anterior</small></div>
    <table>
      <caption>{title(data.anterior)} · Valores confirmados</caption>
      <thead><tr><th scope="col">Sesión</th><th scope="col">Repetición</th><th scope="col">Ángulo</th></tr></thead>
      <tbody>{values.map((r,i)=><tr key={r.id}>
        <th scope="row"><a href={'#sesiones/'+r.sesion_id}>{i?'Posterior':'Anterior'} · {timestamp(r.inicio)}</a></th>
        <td>{r.repeticion}</td><td>{degrees(r.angulo)}</td>
      </tr>)}</tbody>
    </table>
    <small>La diferencia se calcula con los valores originales antes de redondear.</small>
  </div>
}

function Comparison({patient,visits}:{patient:string;visits:Visit[]}){
  const [positions,setPositions]=useState([0,visits.length-1])
  const [choices,setChoices]=useState(['',''])
  const [data,setData]=useState<Pair>()
  const [error,setError]=useState('')
  const [busy,setBusy]=useState(false)
  const selected=positions.map((pos,i)=>{
    const rows=visits[pos].readings
    return rows.length===1?rows[0].id:choices[i]
  })
  if(visits.length<2)return <p>Solo hay una sesión con este movimiento y lado. Necesitas otra sesión con una lectura confirmada para comparar.</p>

  async function compare(){
    setBusy(true);setError('');setData(undefined)
    try{
      setData(await request<Pair>('/'+patient+'/comparar',{primera:selected[0],segunda:selected[1]}))
    }catch(err){setError((err as Error).message)}
    finally{setBusy(false)}
  }
  return <>
    <div className="evo-pair">
      {positions.map((pos,i)=>{
        const visit=visits[pos]
        const label=i?'posterior':'anterior'
        return <div key={i}>
          <label>Sesión {label}
            <select disabled={busy} value={pos} onChange={e=>{
              setPositions(positions.map((n,k)=>i===k?Number(e.target.value):n))
              setChoices(choices.map((v,k)=>i===k?'':v))
              setData(undefined);setError('')
            }}>
              {visits.map((v,j)=><option key={v.id} value={j} disabled={i?j<=positions[0]:j>=positions[1]}>
                {timestamp(v.inicio)} · Sesión {j+1}
              </option>)}
            </select>
          </label>
          <label>Repetición {label}
            <select disabled={busy||visit.readings.length===1} value={selected[i]} onChange={e=>{
              setChoices(choices.map((v,k)=>i===k?e.target.value:v))
              setData(undefined);setError('')
            }}>
              {visit.readings.length>1&&<option value="">Elige una repetición</option>}
              {visit.readings.map(r=><option value={r.id} key={r.id}>{measurementLabel(visit,r)}</option>)}
            </select>
          </label>
        </div>
      })}
    </div>
    <div className="evo-actions">
      <button className="primary" disabled={busy||selected.includes('')} onClick={compare}>
        <ChartNoAxesCombined size={18}/>{busy?'Comparando…':'Comparar sesiones'}
      </button>
      {selected.includes('')&&<span>Elige una repetición por sesión.</span>}
    </div>
    {error&&<p role="alert">{error}</p>}
    {data&&<Results data={data}/>}
  </>
}

function Filters({patient,rows}:{patient:string;rows:Reading[]}){
  const groups=new Map<string,Reading[]>()
  for(const r of rows){
    const key=groupKey(r)
    if(!groups.has(key))groups.set(key,[])
    groups.get(key)!.push(r)
  }
  const options=[...groups].map(([key,list])=>({key,label:title(list[0]),visits:visitsFor(list)}))
  const [key,setKey]=useState(()=>options.find(o=>o.visits.length>1)?.key??options[0].key)
  const current=options.find(o=>o.key===key)!
  return <>
    <label>Movimiento y lado
      <select value={key} onChange={e=>setKey(e.target.value)}>
        {options.map(o=><option key={o.key} value={o.key}>{o.label} ({o.visits.length})</option>)}
      </select>
    </label>
    <Comparison key={key} visits={current.visits} patient={patient}/>
  </>
}

export function Evolution({patient}:{patient:string}){
  const [rows,setRows]=useState<Reading[]>()
  const [error,setError]=useState('')
  const [reload,setReload]=useState(0)
  useEffect(()=>{
    let active=true
    request<Reading[]>('/'+patient+'/evolucion').then(list=>{if(active)setRows(list)})
      .catch(err=>{if(active)setError(err.message)})
    return ()=>{active=false}
  },[patient,reload])
  return <section className="sheet evolution" aria-label="Evolución angular">
    <div className="line"><h2>Evolución angular</h2>
      <button className="secondary" aria-label="Actualizar evolución" onClick={()=>{
        setRows(undefined);setError('');setReload(reload+1)
      }}><RefreshCw size={16}/></button>
    </div>
    {error?<p role="alert">{error}</p>:!rows?<p role="status">Consultando mediciones…</p>:!rows.length?
      <p>Aún no hay mediciones confirmadas. Registra una lectura en la evaluación para iniciar el seguimiento.</p>:
      <Filters rows={rows} patient={patient}/>}
  </section>
}
