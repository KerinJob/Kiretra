/** Ilustración de marca. No representa datos de una evaluación. */
export function Motion() {
  return <svg viewBox="0 0 540 520" className="motion" aria-hidden="true">
    <defs>
      <linearGradient id="silk" x1="0" y1="1" x2="1" y2="0">
        <stop stopColor="#20cc9d" stopOpacity=".08"/><stop offset=".56" stopColor="#7fecc0"/><stop offset="1" stopColor="#ddff99"/>
      </linearGradient>
      <pattern id="dots" width="18" height="18" patternUnits="userSpaceOnUse">
        <circle cx="2" cy="2" r=".85" fill="white" opacity=".25"/>
      </pattern>
    </defs>
    <circle cx="270" cy="260" r="236" fill="url(#dots)"/>
    {[160,210,236].map(r=><circle key={r} cx="270" cy="260" r={r} stroke="#adfdda" strokeOpacity=".18" fill="none"/>)}
    <g fill="none" stroke="url(#silk)">
      {Array.from({length:39},(_,i)=><path key={i} strokeWidth="1.1" opacity=".74"
        d={`M -120 ${395+i*6} C 100 ${480-i*6} 196 ${148+i*6} 310 ${242+i*3} S 505 ${420-i*9} 670 ${35+i*7}`}/>)}
    </g>
    <g fill="none" strokeLinecap="round" strokeLinejoin="round">
      <path d="M99 318 196 198 292 176 239 302 135 350 60 439 M239 302 373 278 459 404 M292 176 392 204 466 111" stroke="#124f44" strokeWidth="36"/>
      <path d="M99 318 196 198 292 176 239 302 135 350 60 439" stroke="#66c7a7" strokeWidth="19"/>
      <path d="M239 302 373 278 459 404 M239 302 292 176 392 204 466 111" stroke="#d6ff9d" strokeWidth="19"/>
      <path d="M274 185 237 283" stroke="#d6ff9d" strokeWidth="30"/>
      <circle cx="322" cy="108" r="34" fill="#d6ff9d"/>
      <path d="M231 302H466 M392 204V65 M392 204H520" stroke="#cbffe1" strokeDasharray="3 6" opacity=".6"/>
      <path d="M336 188A58 58 0 0 1 428 158" stroke="white" strokeWidth="1.5"/>
    </g>
    {[[196,198],[292,176],[392,204],[239,302],[373,278],[135,350]].map(([x,y])=>
      <g key={x}><circle cx={x} cy={y} r="14" stroke="#e1ffb3" strokeWidth="2" fill="#105647"/><circle cx={x} cy={y} r="6" fill="white"/></g>)}
  </svg>
}
