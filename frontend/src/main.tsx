import { useEffect, useState, type FormEvent } from 'react'
import { createRoot } from 'react-dom/client'
import { Activity, ArrowRight, CircleUserRound, Eye, EyeOff, House, KeyRound, LockKeyhole, LogOut, PanelLeft, RefreshCw, Server, UserRound, X } from 'lucide-react'
import { VisionCheck } from './VisionCheck'
import { GuideButton } from './MovementGuide'
import { Sessions } from './Sessions'
import { ClipboardList } from 'lucide-react'
import { Agenda, Today } from './Agenda'
import { CalendarDays } from 'lucide-react'
import { Patients } from './Patients'
import { UsersRound } from 'lucide-react'
import { Motion } from './Motion'
import './style.css'

type Profile = { usuario: string; nombre: string }
type Movement = { codigo: string; nombre: string; plano: string }
type Page = 'inicio' | 'sesiones' | 'agenda' | 'pacientes' | 'perfil' | 'estado'
const pages = { inicio: 'Inicio', agenda:'Agenda', pacientes: 'Pacientes', sesiones:'Sesiones', perfil: 'Mi perfil', estado: 'Estado del sistema' }
const icons = { inicio: House, agenda: CalendarDays, pacientes: UsersRound, sesiones:ClipboardList, perfil: CircleUserRound, estado: Server }

function Brand() {
  return <div className="brand"><svg width="38" height="38" viewBox="0 0 36 36" aria-hidden="true">
    <rect width="36" height="36" rx="11" fill="#106448"/>
    <path d="M9 8h6v20H9zM16 18 23 8h7L19 22z" fill="white"/>
    <path d="m16 19 6-1 8 10h-8z" fill="#adf2ac"/>
  </svg>Kiretra</div>
}

async function api(path: string, body?: object) {
  return fetch('/api/' + path, {
    method: body ? 'POST' : 'GET',
    headers: body ? {'Content-Type':'application/json','X-Kiretra':'1'} : {},
    body: body ? JSON.stringify(body) : undefined,
    cache:'no-store', signal: AbortSignal.timeout(10000),
  })
}

function Login({onSuccess, notice}: {onSuccess: (user: Profile)=>void; notice: string}) {
  const [visible, show] = useState(false)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const data = new FormData(event.currentTarget)
    setBusy(true)
    setError('')
    try {
      const response = await api('login', Object.fromEntries(data))
      if (response.ok) onSuccess(await response.json())
      else setError(response.status === 401 ? 'Usuario o contraseña incorrectos.' :
        response.status === 429 ? 'Espera unos segundos y vuelve a intentarlo.' : 'No se pudo iniciar sesión. Revisa la conexión.')
    } catch { setError('No se pudo contactar con el servidor local.') }
    finally { setBusy(false) }
  }
  return <main className="login">
    <section className="entry">
      <Brand/>
      <form onSubmit={submit}>
        <p className="eyebrow">Kinesport Tarija</p>
        <h1>Iniciar sesión</h1>
        <p>Ingresa con tu cuenta de fisioterapeuta.</p>
        <label htmlFor="user">Usuario</label>
        <div className="field"><UserRound/><input id="user" name="usuario" autoComplete="username" placeholder="Tu usuario" required maxLength={48} autoCapitalize="none"/></div>
        <label htmlFor="pass">Contraseña</label>
        <div className="field"><KeyRound/><input id="pass" name="clave" autoComplete="current-password" type={visible?'text':'password'} placeholder="Tu contraseña" required maxLength={128}/>
          <button type="button" aria-label={visible?'Ocultar contraseña':'Mostrar contraseña'} onClick={()=>show(!visible)}>{visible?<EyeOff/>:<Eye/>}</button>
        </div>
        {(error || notice) && <p role="alert">{error || notice}</p>}
        <button className="primary" disabled={busy}>{busy?'Ingresando…':'Ingresar'}<ArrowRight size={19}/></button>
      </form>
      <p className="foot"><LockKeyhole size={15}/> Acceso exclusivo del personal de fisioterapia</p>
    </section>
    <div className="art"><Motion/></div>
  </main>
}

function Workspace({user, exit}: {user: Profile; exit: (message: string)=>void}) {
  const readPage = (): Page => {
    const key = location.hash.slice(1).split('/')[0]
    if (key === 'pacientes' || key === 'agenda' || key === 'sesiones') return key
    return key === 'perfil' || key === 'estado' ? key : 'inicio'
  }
  const [page, setPage] = useState<Page>(readPage)
  const [open, setOpen] = useState(false)
  const [items, setItems] = useState<Movement[]>([])
  const [status, setStatus] = useState('Comprobando…')
  const [error, setError] = useState('')
  const initials = user.nombre.split(/\s+/).slice(0,2).map(n=>n[0]).join('').toUpperCase()
  async function refresh() {
    setStatus('Comprobando…')
    try {
      const res = await api('movimientos')
      if (res.status === 401) return exit('La sesión terminó. Vuelve a ingresar.')
      if (!res.ok) throw Error()
      setItems(await res.json())
      setStatus('Sistema conectado')
    } catch { setItems([]); setStatus('Sin conexión') }
  }
  async function logout() {
    try {
      const res = await api('logout', {})
      if (!res.ok) throw Error()
      exit('')
    } catch { setError('No se pudo cerrar la sesión. Comprueba la conexión y vuelve a intentarlo.') }
  }
  useEffect(()=>{
    const change = () => {setPage(readPage()); setOpen(false)}
    const check = () => { void api('me').then(async r=>{
      if (r.status===401 || (r.ok && (await r.json()).usuario!==user.usuario)) exit('La sesión cambió. Vuelve a ingresar.')
    }).catch(()=>setStatus('Sin conexión')) }
    void refresh()
    const timer = window.setInterval(check,60000)
    window.addEventListener('hashchange',change)
    window.addEventListener('focus',check)
    return ()=>{clearInterval(timer);window.removeEventListener('hashchange',change);window.removeEventListener('focus',check)}
  },[])
  return <div className="workspace">
    {open && <button className="scrim" aria-label="Ocultar menú" onClick={()=>setOpen(false)}/>}
    <aside className={open?'open':''}>
      <div className="flex items-center justify-between"><Brand/><button className="mobile" aria-label="Cerrar menú" onClick={()=>setOpen(false)}><X/></button></div>
      <nav>{(Object.keys(pages) as Page[]).map(key=>{
        const Icon=icons[key]
        return <a key={key} href={'#'+key} aria-current={page===key?'page':undefined} onClick={()=>{setOpen(false); if(key==='estado') void refresh()}}><Icon size={19}/>{pages[key]}</a>
      })}</nav>
      <button className="logout" onClick={logout}><LogOut size={19}/>Cerrar sesión</button>
    </aside>
    <main>
      <header><button className="mobile" aria-label="Abrir menú" onClick={()=>setOpen(true)}><PanelLeft/></button>
        <span>Kinesport Tarija</span><a className="profile" href="#perfil"><b>{initials}</b><span>{user.nombre}<small>Fisioterapeuta</small></span></a>
      </header>
      <div className="content">
        {error && <p role="alert">{error}</p>}
        {page==='inicio' && <>
          <section className="welcome"><div><p className="eyebrow">Panel principal</p><h1>Hola, {user.nombre.split(' ')[0]}</h1>
            <p>{new Intl.DateTimeFormat('es-BO',{dateStyle:'full',timeZone:'America/La_Paz'}).format(new Date())}</p></div><Motion/></section>
          <a className="patient-shortcut" href="#pacientes"><UsersRound/>Buscar o registrar pacientes<ArrowRight size={19}/></a>
          <Today/>
          <h2>Movimientos registrados</h2>
          {status!=='Sistema conectado' && <p role="status">{status}</p>}
          <div className="cards">{items.map(m=><div className="movement-card" key={m.codigo}><div><strong>{m.nombre}</strong><p>Plano {m.plano.toLowerCase()}</p></div><GuideButton code={m.codigo}/></div>)}</div>
        </>}
        {page==='sesiones' && <Sessions/>}
        {page==='agenda' && <Agenda user={user.usuario}/>}
        {page==='pacientes' && <Patients user={user.usuario}/>}
        {page==='perfil' && <><h1>Mi perfil</h1><section className="box"><b className="avatar">{initials}</b><h2>{user.nombre}</h2><p>Fisioterapeuta · Kinesport Tarija</p><hr/><p>Usuario</p><strong>{user.usuario}</strong></section></>}
        {page==='estado' && <><h1>Estado del sistema</h1><section className="box"><Server/><h2 role="status">{status}</h2><p>Servidor local y base de datos de Kiretra</p>
          <button className="primary" onClick={refresh} disabled={status==='Comprobando…'}><RefreshCw size={17}/>Volver a comprobar</button></section><VisionCheck expired={exit}/></>}
      </div>
    </main>
  </div>
}

function App(){
  const [user,setUser]=useState<Profile|null>()
  const [notice,setNotice]=useState('')
  function exit(message:string){
    history.replaceState(null,'','/')
    setNotice(message)
    setUser(null)
  }
  useEffect(()=>{void api('me').then(async res=>{
    if(res.ok) setUser(await res.json())
    else exit(res.status===401?'':'Servidor no disponible.')
  }).catch(()=>exit('No se pudo conectar al servidor.'))},[])
  if(user===undefined) return <p className="loading">Conectando con Kiretra…</p>
  return user ? <Workspace user={user} exit={exit}/> : <Login onSuccess={setUser} notice={notice}/>
}
createRoot(document.getElementById('root')!).render(<App/>)
