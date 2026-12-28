import React,{useEffect,useState} from 'react'
import {createRoot} from 'react-dom/client'
import './style.css'
const tabs={'Operations':'operations/overview','Admissions':'admissions','Discharges':'discharges','Bed occupancy':'beds/occupancy','ICU events':'icu/events','Laboratory':'labs/turnaround','Pharmacy':'pharmacy/summary','Billing':'billing/summary','Pipeline runs':'pipelines/status','Data quality':'data-quality','Streaming':'streaming/metrics','Benchmarks':'benchmarks','Lineage':''}
function App(){
 const [tab,set]=useState('Operations'),[data,show]=useState(null),[q,filter]=useState({}),[last,refresh]=useState('')
 const clinical=Object.keys(tabs).indexOf(tab)<8
 useEffect(()=>{
 let active=true
 async function load(){
 try{
 const params=new URLSearchParams({limit:500,...(clinical?q:{})})
 const res=await fetch('/api/v1/'+tabs[tab]+'?'+params)
 if(!res.ok)throw Error('Run the corresponding pipeline to populate this view.')
 const d=await res.json()
 if(active){show(d);refresh(new Date().toLocaleTimeString())}
 }catch(e){if(active)show(e.message)}
 }
 show(null)
 if(tabs[tab])load()
 const timer=setInterval(()=>tabs[tab]&&load(),15000)
 return ()=>{active=false;clearInterval(timer)}
 },[tab,q])
 const rows=Array.isArray(data)?data:[], keys=Object.keys(rows[0]||{})
 const metric=['occupied','score','seconds','ms','records'].find(k=>keys.includes(k))
 const ops=tab==='Operations',sum=k=>rows.filter(r=>r.kind===k).reduce((a,r)=>a+r.records,0); const chart=ops?['icu','lab','ehr','appointment','pharmacy','admission','discharge','billing'].map(kind=>({kind,records:sum(kind)})):rows.slice(0,12); const max=Math.max(...chart.map(r=>r[metric]||0),1)
 return <><nav><b>✚ ArogyaStream <small>360</small></b>{Object.keys(tabs).map(t=><button key={t} aria-current={t===tab} onClick={()=>{set(t);filter({})}}>{t}</button>)}</nav>
 <main><header>NETWORK INTELLIGENCE · SYNTHETIC DATA <span>Fetched {last}</span></header><h1>{tab}</h1>
 {!tabs[tab]?<article>Generator → Landing files → Bronze Delta → Quality gate → Silver Delta → Gold → PostgreSQL / JSON → API<hr/>ICU producer → Kafka → Spark → Delta → Curated Kafka → Druid<hr/>Rejected batch rows → Quarantine · Invalid events → Dead letter</article>:<>
 {clinical&&['hospital','department','day'].map(k=><input key={k} aria-label={k} type={k==='day'?'date':'text'} placeholder={k+'-0'} value={q[k]||''} onChange={e=>filter({...q,[k]:e.target.value})}/>)}
 {!rows.length?<article>{data===null?'Loading…':typeof data==='string'?data:'No matching rows'}</article>:<>
 <section><article>{ops?'Admissions':'Rows displayed'}<h2>{ops?sum('admission'):rows.length}</h2></article><article>{ops?'ICU readings':'Peak '+metric}<h2>{(ops?sum('icu'):Math.max(...rows.map(r=>r[metric]||0))).toLocaleString()}</h2></article><article>Hospitals in view<h2>{new Set(rows.map(r=>r.hospital).filter(Boolean)).size||'—'}</h2></article></section>
 <article>{ops?'Activity by source':'First 12 rows · '+metric}{chart.map((r,i)=><div key={i}><label>{r.name||r.kind||r.hospital||r.stage||r.mode}</label><i style={{width:55*r[metric]/max+'%'}}/> {r[metric]?.toLocaleString()}</div>)}</article>
 <article><table><thead><tr>{keys.map(k=><th key={k}>{k}</th>)}</tr></thead><tbody>{rows.map((r,i)=><tr key={i}>{keys.map(k=><td key={k}>{typeof r[k]==='object'?JSON.stringify(r[k]):r[k]}</td>)}</tr>)}</tbody></table></article></>}
 </>}</main></>
}
createRoot(document.getElementById('root')).render(<App/>)
