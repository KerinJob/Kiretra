import { useEffect, useState } from 'react'
import { createRoot } from 'react-dom/client'
import { Activity, Check, Database, Laptop, RefreshCw, Server, TriangleAlert } from 'lucide-react'
import './style.css'

type Movement = { codigo: string; nombre: string; plano: string }
type Status = 'checking' | 'online' | 'database' | 'offline'
const labels = {
  checking: 'Comprobando conexión…',
  online: 'Sistema conectado',
  database: 'Base de datos sin conexión',
  offline: 'Servidor sin conexión',
}

function Brand() {
  return <div className="brand"><svg width="36" height="36" viewBox="0 0 36 36" aria-hidden="true">
    <rect width="36" height="36" rx="11" fill="#106448"/>
    <path d="M9 8h6v20H9zM16 18 23 8h7L19 22z" fill="white"/>
    <path d="m16 19 6-1 8 10h-8z" fill="#adf2ac"/>
  </svg>Kiretra</div>
}

function App() {
  const [status, setStatus] = useState<Status>('checking')
  const [items, setItems] = useState<Movement[]>([])
  const [time, setTime] = useState('')
  const busy = status === 'checking'
  const ok = status === 'online'

  async function check() {
    setStatus('checking')
    setItems([])
    try {
      const res = await fetch('/api/health', { cache: 'no-store', signal: AbortSignal.timeout(7000) })
      if (res.status === 503) return setStatus('database')
      if (!res.ok) throw Error()
      const data = await res.json()
      if (data.status !== 'ok' || !Array.isArray(data.movimientos)) throw Error()
      setItems(data.movimientos)
      setStatus('online')
    } catch {
      setStatus('offline')
    } finally {
      setTime(new Date().toLocaleTimeString('es-BO', { hour12: false }))
    }
  }
  useEffect(() => { void check() }, [])

  return <>
    <header><div className="wrap flex items-center justify-between"><Brand/>
      <span className="flex items-center gap-2"><Laptop size={17}/> Equipo local</span>
    </div></header>
    <main className="wrap">
      <p className="eyebrow">KINESPORT TARIJA</p>
      <h1>Estado del sistema</h1>
      <section className="panel" aria-live="polite">
        <div className="summary">
          <div className="flex items-center gap-4">
            <span className={'badge ' + status}>{ok ? <Check/> : busy ? <Activity/> : <TriangleAlert/>}</span>
            <div><h2>{labels[status]}</h2>
              <p>{busy ? 'Consultando los servicios locales…' : ok ? 'Última comprobación · ' + time :
                status === 'database' ? 'Verifica PostgreSQL y la migración inicial.' : 'Verifica que FastAPI esté en ejecución.'}</p>
            </div>
          </div>
          <button onClick={check} disabled={busy}><RefreshCw size={16} className={busy ? 'animate-spin' : ''}/>Volver a comprobar</button>
        </div>
        {[[Server, 'Servidor local', 'FastAPI', ok || status === 'database'],
          [Database, 'Base de datos', 'PostgreSQL', ok]
        ].map(row => {
          const [Icon, title, tech, active] = row as [typeof Server, string, string, boolean]
          return <div className="service" key={title}>
            <Icon size={21}/><div><strong>{title}</strong><p>{tech}</p></div>
            <span className={active ? 'good' : ''}>{busy ? 'Consultando' : active ? 'Disponible' :
              status === 'offline' && tech === 'PostgreSQL' ? 'Sin verificar' : 'Sin conexión'}</span>
          </div>
        })}
      </section>
      {ok && <section><h2 className="catalog">Movimientos registrados</h2>
        <div className="grid gap-4 sm:grid-cols-2">{items.map(m =>
          <article key={m.codigo}><Activity size={22}/><div><strong>{m.nombre}</strong><p>Plano {m.plano.toLowerCase()}</p></div></article>
        )}</div>
      </section>}
    </main>
  </>
}
createRoot(document.getElementById('root')!).render(<App/>)
