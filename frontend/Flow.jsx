import React,{useState} from 'react'
import {num,site,time,timeline} from './model'

export default function Flow({events,select}){
 const {beds,points,peak,capacity}=timeline(events)
 const [cursor,move]=useState(null)
 if(!points.length)return <article>No bed movements recorded for this selection.</article>
 const first=points[0],last=points.at(-1)
 const start=first.t-600000,end=last.t+600000
 const now=cursor??peak.t
 const active=points.findLast(p=>p.t<=now)??{occupied:0,sites:new Map()}
 const x=t=>1000*(t-start)/(end-start)
 const y=n=>180*(1-n/capacity)
 const path='M0 180 '+points.map(p=>'H'+x(p.t)+' V'+y(p.occupied)).join(' ')+' H1000'
 const pct=n=>num(100*n/capacity)+'%'
 return <>
 <article className="summary">
  <div className="caption">Peak demand · {time(peak.t)} IST</div>
  <h2>{peak.occupied} of {capacity} beds were occupied at the busiest point.</h2>
  <p>{capacity-peak.occupied} beds remained free at peak demand. By the last update at {time(last.t)} IST, {last.occupied} beds were occupied.</p>
 </article>
 <div className="grid">
 <article>
  <div className="between"><h3>Bed use through the day</h3><button className="link" onClick={()=>move(null)}>Show peak</button></div>
  <div className="reading">{time(now)} IST <strong>{active.occupied} occupied · {pct(active.occupied)}</strong></div>
  <div className="plot">
   <div className="levels"><span>{capacity}</span><span>{capacity/2}</span><span>0</span></div>
   <svg viewBox="0 0 1000 180" preserveAspectRatio="none" aria-label="Occupied beds over time">
   <defs><linearGradient id="shade" x1="0" x2="0" y1="0" y2="1"><stop stopColor="#0c998e" stopOpacity=".32"/><stop offset="1" stopColor="#0c998e" stopOpacity=".04"/></linearGradient></defs>
   <path d="M0 90H1000" stroke="#d6e3ea" strokeDasharray="6 5"/>
   <path d={path+' V180 Z'} fill="url(#shade)"/>
   <path d={path} stroke="#06796f" strokeWidth="3" vectorEffect="non-scaling-stroke" fill="none"/>
   <path d={'M'+x(now)+' 0 V180'} stroke="#133e60" strokeDasharray="5 4" strokeWidth="2"/>
   </svg>
   <input type="range" aria-label="Explore bed use by time" min={start} max={end} step={60000} value={now} onChange={e=>move(+e.target.value)}/>
   <div className="between ticks">{[0,.25,.5,.75,1].map(r=><span key={r}>{time(start+r*(end-start))}</span>)}</div>
  </div>
  <p>Drag the time slider to see how many beds each branch had free. Each admission adds one occupied bed and each discharge releases one.</p>
 </article>
 <article className="capacityPanel">
 <h3>Capacity at {time(now)} IST</h3>
 <p>Teal shows occupied beds. The rest were free.</p>
 {[...beds].sort().map(([id,n])=>{
   const count=active.sites.get(id)??0
   return <div className="site" key={id}><button className="link" onClick={()=>select(id)}>{site(id).city} branch ↗</button><small>{site(id).name}</small>
   <div className="bar"><i style={{width:100*count/n+'%'}}/></div>
   <div className="between"><span>{count} of {n} occupied</span><strong>{n-count} free</strong></div></div>
 })}
 </article>
 </div>
 </>
}
