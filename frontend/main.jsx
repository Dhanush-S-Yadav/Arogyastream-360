import Live from './Live'
import React,{useState,useEffect} from 'react'
import {createRoot} from 'react-dom/client'
import {Hospitals,Engineering} from './Reports'
import {read,site,group,dayLabel,unit} from './model'
import './style.css'

const pages=['Operations','Bed occupancy','Admissions','Discharges','Laboratory','Pharmacy','Billing','ICU events']
const reports={'Data quality':'data-quality','Pipeline runs':'pipelines/status','Streaming':'streaming/metrics','Benchmarks':'benchmarks','Lineage':''}
const kinds=['admission','discharge','lab','pharmacy','billing','icu']
function App(){
 const [tab,go]=useState(new URLSearchParams(location.search).get('view')==='operations'?'Operations':'Live events'),[siteId,choose]=useState(''),[dept,filter]=useState(''),[date,setDate]=useState(new URLSearchParams(location.search).get('day')||'')
 const [calendar,calendarSet]=useState([])
 const [result,set]=useState({}),[error,fail]=useState('')
 const live=tab==='Live events',clinical=pages.includes(tab),key=clinical?'daily-'+date:tab
 const beds=pages.indexOf(tab)<2
 function select(id){choose(id);filter('')}
 useEffect(()=>{
   if(live)return; let active=true
   async function fetchReport(){
     try{
       let payload
       if(clinical){
         const response=await fetch('/api/v1/operations/daily'+(date?'?day='+encodeURIComponent(date):''))
         if(!response.ok)throw Error('This daily report is unavailable. Reset filters to see the latest report.')
         payload=await response.json()
       }else payload={rows:reports[tab]?await read(reports[tab]):[],events:[]}
       if(active){if(clinical)calendarSet(payload.dates);set({key,...payload});fail('')}
     }catch(e){if(active)fail(e.message)}
   }
   fail('')
   fetchReport()
   const timer=setInterval(fetchReport,30000)
   return ()=>{active=false;clearInterval(timer)}
 },[key])
 const ready=result.key===key
 const data=ready||(clinical&&result.dates)?result.rows:[]
 const facts=clinical?data.filter(r=>kinds.includes(r.kind)):[]
 const sites=group(facts,'hospital').map(([id])=>id)
 const dates=calendar
 const day=date||dates.at(-1)
 const matches=r=>!siteId||r.hospital===siteId
 const units=group(facts.filter(matches),'department')
 const rows=facts.filter(r=>matches(r)&&r.day===day&&(beds||!dept||r.department===dept))
 const events=ready&&clinical?result.events.filter(r=>matches(r)&&r.ts.slice(0,10)===day):[]
 const links=names=>names.map(t=><button key={t} aria-current={t===tab?'page':undefined} onClick={()=>{go(t);if(pages.indexOf(t)<2)filter('');window.scrollTo(0,0)}}>{t}</button>)
 return <><nav><div className="logo"><b>✚</b> ArogyaStream <em>360</em></div>{links(['Live events'])}<div className="caption">Historical reports</div>{links(pages)}<div className="caption">Data reliability</div>{links(Object.keys(reports))}</nav>
 {live?<Live/>:<main><header><span>Krishna Hospital / {clinical?'Daily report':'Engineering'}</span><strong>Sample data · Historical</strong></header>
 <h1>{tab}</h1>
 {clinical&&<div className="filters">
 <label>Branch<select aria-label="Branch" value={siteId} onChange={e=>select(e.target.value)}><option value="">All branches ({sites.length})</option>{sites.map(id=><option key={id} value={id}>{site(id).city} branch</option>)}</select></label>
 {!beds&&<label>Care unit<select value={dept} onChange={e=>filter(e.target.value)}><option value="">All units</option>{units.map(([id,rs])=><option key={id} value={id}>{site(rs[0].hospital).city} · {unit(id,sites.length)}</option>)}</select></label>}
 <label>Reporting date<select aria-label="Reporting date" value={day||''} onChange={e=>setDate(e.target.value)}>{dates.map(d=><option key={d} value={d}>{dayLabel(d)}</option>)}</select></label>
 <button className="link" onClick={()=>{select('');setDate('')}}>Reset filters</button></div>}
 {error?<article role="alert">{error}</article>:!ready?<article>Loading report…</article>:clinical?<><p className="explain" data-testid="report-date">{dayLabel(result.day)} · {siteId?site(siteId).city+' branch':'All Krishna Hospital branches'}</p><Hospitals key={siteId+day+tab} {...{tab,rows,events,select,count:sites.length}}/></>:<Engineering tab={tab} rows={data}/>}
 <footer>{clinical?'Krishna Hospital is a fictional network. Clock times are shown in Indian Standard Time.':'Recorded local tests. Streaming and benchmarks use the original small test run.'}</footer></main>}</>
}
createRoot(document.getElementById('root')).render(<App/>)

import './live.css'
