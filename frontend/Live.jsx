import React,{useEffect,useState} from 'react'
import directory from './sites.json'
import {num,sum} from './model'

const clock=t=>new Date(t).toLocaleTimeString('en-GB',{timeZone:'Asia/Kolkata'})
const byId=Object.fromEntries(directory.map(s=>[s.id,s]))
export default function Live(){
 const [id,choose]=useState(''),[frame,set]=useState(null),[status,mark]=useState('Connecting'),[paused,pause]=useState(false)
 useEffect(()=>{
   if(paused)return
   mark('Connecting')
   const channel=new EventSource('/api/v1/live/events'+(id?'?hospital='+encodeURIComponent(id):''))
   let timeout
   function watch(){
     clearTimeout(timeout)
     timeout=setTimeout(()=>mark('Waiting for updates'),5000)
   }
   channel.onmessage=e=>{set(JSON.parse(e.data));mark('Live');watch()}
   channel.onerror=()=>{clearTimeout(timeout);mark('Reconnecting')}
   watch()
   return ()=>{clearTimeout(timeout);channel.close()}
 },[id,paused])
 const rows=frame?.sites.filter(s=>!id||s.id===id)||[]
 const events=frame?.events.filter(e=>!id||e.hospital===id)||[]
 const cap=sum(rows,'capacity'),busy=sum(rows,'occupied')
 const latest=events[0]
 function select(value){choose(value);pause(false);set(null);window.scrollTo(0,0)}
 return <main className="live">
 <header><span>Krishna Hospital / Branch network</span><strong className={status==='Live'&&!paused?'connected':''} role="status">● {paused?'Paused':status} · Simulation</strong></header>
 <div className="between liveTitle"><h1>Live events</h1><button className="link" onClick={()=>pause(!paused)} disabled={!frame}>{paused?'Resume feed':'Pause feed'}</button></div>
 <div className="filters">
 <label>Branch<select aria-label="Branch" value={id} onChange={e=>select(e.target.value)}><option value="">All branches ({directory.length})</option>{directory.map(s=><option key={s.id} value={s.id}>{s.city} branch</option>)}</select></label>
 {id&&<button className="link" onClick={()=>select('')}>Show all branches</button>}
 <p>Latest event <strong>{latest?clock(latest.at)+' IST':'—'}</strong></p></div>
 {!frame?<article>{status} to the local event simulator…</article>:<>
 <section className="liveCards">
 <article><small>Events received</small><h2 data-testid="event-count">{num(sum(rows,'events'))}</h2><small>Since {clock(frame.started)} IST</small></article>
 <article><small>Beds available</small><h2>{num(cap-busy)} <span>/ {num(cap)}</span></h2><small>{num(busy)} beds occupied</small></article>
 <article><small>Admissions</small><h2>{num(sum(rows,'admissions'))}</h2><small>{num(sum(rows,'discharges'))} discharges</small></article>
 <article><small>Lab results</small><h2>{num(sum(rows,'labs'))}</h2><small>{num(sum(rows,'readings'))} ICU readings</small></article>
 </section>
 <div className="liveGrid">
 <article>
 <h3>Latest branch activity</h3><p>Newest first · {id?'One event every five seconds on average':'Four simulated events per second'}</p>
 <div className="streamList">
 {events.map(e=><div key={frame.session+e.seq} className="eventRow" data-seq={e.seq}>
 <div><time>{clock(e.at)}</time><small>#{e.seq}</small></div>
 <div><b>{byId[e.hospital].city} branch</b><small>Krishna Hospital</small></div>
 <div><strong className={'pill '+e.kind.split(' ')[0]}>{e.kind}</strong><small>{e.detail}</small></div>
 </div>)}
 </div>
 </article>
 <article><h3>Free beds by branch</h3><p>Select a branch to follow its activity.</p>
 <div className="siteList">
 {rows.map(s=><button className="liveSite" key={s.id} onClick={()=>select(id?'':s.id)}>
 <div className="between"><b>{s.city} branch</b><strong>{s.capacity-s.occupied} free</strong></div>
 <div className="between"><small>{s.name}</small><small>{s.occupied} / {s.capacity} occupied</small></div>
 <div className="bar"><i style={{width:100*s.occupied/s.capacity+'%'}}/></div>
 </button>)}
 </div>
 {id&&<p>Opening occupancy of {rows[0].opening} beds + {rows[0].admissions} admissions − {rows[0].discharges} discharges = {busy} occupied now.</p>}
 </article></div>
 <footer>Fictional Krishna Hospital branches · Local FastAPI simulation · Counts reset on server restart. The simulation begins with occupied beds. Historical reports and Kafka tests are separate.</footer>
 </>}
 </main>
}
