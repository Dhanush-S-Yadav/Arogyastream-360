import React from 'react'
import {site,unit,group,mean,sum,money,num,stamp,time} from './model'
import Flow from './Flow'

function Table({title,headers,rows}){
 return <article><h3>{title}</h3><div className="scroll"><table><thead><tr>{headers.map(h=><th key={h}>{h}</th>)}</tr></thead>
 <tbody>{rows.map((r,i)=><tr key={i}>{r.map((v,j)=><td key={j}>{v??'—'}</td>)}</tr>)}</tbody></table></div></article>
}
function Cards({items}){
 return <section>{items.map(([label,value,note])=><article key={label}><small>{label}</small><h2>{value}</h2><small>{note}</small></article>)}</section>
}
const measures={
 'Admissions':['admission','How many stays began?','Admissions','An admission counts a stay. One patient may have several stays.'],
 'Discharges':['discharge','How many stays ended?','Discharges','A discharge releases a bed in this simulation. Transfers within a branch do not change its total.'],
 'ICU events':['icu','How much monitoring data arrived?','Device readings','Each reading is a device message. These counts measure monitoring workload and cannot tell you how many patients were in intensive care.'],
 'Laboratory':['lab','How long did results take?','Lab results','Time runs from admission to the simulated result. This dataset has no specimen collection times or overdue threshold.'],
 'Pharmacy':['pharmacy','How many units were dispensed?','Transactions','A transaction can include several units. Quantities count medication units across transactions.'],
 'Billing':['billing','How much did branches bill?','Bills','These amounts are charges in Indian rupees. Payment and collection status are unavailable.']
}
export function Hospitals({tab,rows,events,select,count}){
 const bySite=group(rows,'hospital')
 const name=id=><><button className="link" onClick={()=>select(id)}>{site(id).city} branch</button><small>{site(id).name}</small></>
 const total=(rs,k)=>sum(rs.filter(r=>r.kind===k),'records')
 const metric=(rs,k)=>sum(rs.filter(r=>r.kind===k),'total')
 const costs=bySite.map(([id,rs])=>({name:site(id).city,bills:total(rs,'billing'),amount:metric(rs,'billing')})).filter(x=>x.bills).sort((a,b)=>b.amount-a.amount)
 const high=costs[0],low=costs.at(-1)
 const comparison=costs.length===2&&high.amount>low.amount&&high.bills===low.bills?
   <article className="summary"><h3>Why are total charges different?</h3>
   <p>Each branch issued {num(high.bills)} bills. {high.name} billed {money(high.amount-low.amount)} more than {low.name}. Its average bill was {money(high.amount/high.bills)} versus {money(low.amount/low.bills)}. The data does not break down individual charges or payments.</p></article>:null
 if(tab==='Operations'||tab==='Bed occupancy'){
   const a=total(rows,'admission'),d=total(rows,'discharge')
   return <>
    {tab==='Operations'&&<Cards items={[["Admissions",num(a)],["Discharges",num(d)],["Total billed",money(metric(rows,'billing'))]]}/>}<Flow events={events} select={select}/>
    <Table title="Patient flow by branch" headers={['Branch','Admissions','Discharges','Net change','Beds at peak use','Last update (IST)']} rows={bySite.map(([id,rs])=>{
      const moves=events.filter(r=>r.hospital===id).sort((a,b)=>Date.parse(a.ts)-Date.parse(b.ts))
      const admitted=total(rs,'admission'),out=total(rs,'discharge')
      return [name(id),num(admitted),num(out),num(admitted-out),moves.length?Math.max(...moves.map(r=>r.occupied))+' / '+moves[0].capacity:'—',moves.length?time(moves.at(-1).ts):'—']
    })}/>
    <p className="explain">The selected branches recorded {num(a)} admissions and {num(d)} discharges. {a===d?'The totals balance, but beds were still needed between arrival and discharge.':'The difference shows the change in occupied beds.'} Counts refer to stays, so a returning patient may be counted more than once.</p>
    {tab==='Bed occupancy'&&<Table title="When was each branch busiest?" headers={['Branch','Peak began (IST)','Peak ended (IST)','Time at peak','Beds still free']} rows={bySite.map(([id])=>{
      const moves=events.filter(r=>r.hospital===id).sort((a,b)=>Date.parse(a.ts)-Date.parse(b.ts))
      if(!moves.length)return [name(id),null,null,null,null]
      const peak=moves.reduce((a,b)=>a.occupied>=b.occupied?a:b)
      const end=moves.find(r=>r.ts>peak.ts&&r.occupied<peak.occupied)
      return [name(id),time(peak.ts),end?time(end.ts):null,end?num((Date.parse(end.ts)-Date.parse(peak.ts))/60000)+' min':null,peak.capacity-peak.occupied]
    })}/>}
    {tab==='Operations'&&<Table title="Workload and charges" headers={['Branch','Lab results','Avg. time to result','Medication units','Total billed']} rows={bySite.map(([id,rs])=>[name(id),num(total(rs,'lab')),num(mean(metric(rs,'lab'),total(rs,'lab')))+' min',num(metric(rs,'pharmacy')),money(metric(rs,'billing'))])}/>}
    {tab==='Operations'&&comparison}
   </>
 }
 const [kind,question,label,note]=measures[tab]
 const selected=rows.filter(r=>r.kind===kind)
 if(!selected.length)return <article>No {label.toLowerCase()} recorded for this selection.</article>
 const records=sum(selected,'records'),amount=sum(selected,'total'),avg=mean(amount,records)
 const amountLabel={lab:'Average time',billing:'Total billed',pharmacy:'Units dispensed'}[kind]
 const detail=rs=>kind==='lab'?num(mean(sum(rs,'total'),sum(rs,'records')))+' min':kind==='billing'?money(sum(rs,'total')):num(sum(rs,'total'))
 const extra=kind==='billing'?['Average bill',money(avg)]:kind==='pharmacy'?['Units per transaction',num(avg)]:['Branches reporting',group(selected,'hospital').length]
 const cards=[[label,num(records)],amountLabel?[amountLabel,detail(selected)]:['Care units reporting',group(selected,'department').length],extra]
 return <><article className="summary"><h2>{question}</h2><p>{note}</p></article><Cards items={cards}/>
 <Table title="Branch comparison" headers={['Branch',label,...(amountLabel?[amountLabel]:[]),'Share of '+label.toLowerCase()]} rows={group(selected,'hospital').map(([id,rs])=>[name(id),num(sum(rs,'records')),...(amountLabel?[detail(rs)]:[]),num(100*sum(rs,'records')/records)+'%'])}/>
 <Table title="Activity by care unit" headers={['Branch','Care unit',label,...(amountLabel?[amountLabel]:[]),'Last event (IST)']} rows={group(selected,'department').map(([id,rs])=>[name(rs[0].hospital),unit(id,count),num(sum(rs,'records')),...(amountLabel?[detail(rs)]:[]),time(rs[0].latest)])}/>
 {tab==='Billing'&&comparison}
 <p className="explain">Units A and B are local department labels. Specialty names were not provided.</p></>
}
const rules={malformed:'Unreadable JSON',bad_device:'Missing or unknown device',value:'Invalid measurement',bad_hospital:'Unknown hospital',sequence:'Event outside admission sequence',bad_patient:'Missing or unknown patient',timestamp:'Unusable date or time',schema:'Unsupported record version',drift:'Unexpected field',duplicate:'Repeated record'}
const stages={all:'Full batch',bronze:'Source import',silver:'Validation and cleaning',gold:'Report publication',maintenance:'Maintenance'}
const modes={clean:'Validate and deduplicate',curated:'Publish accepted events',tumbling:'Five-minute totals',sliding:'Rolling five-minute totals',deadletter:'Route invalid events'}
export function Engineering({tab,rows}){
 if(tab==='Lineage')return <Table title="How a record becomes a report" headers={['Step','What happens','Why it matters']} rows={[
 ['1 · Import','Save the original record and file fingerprint.','A repeated file can be skipped.'],
 ['2 · Validate','Check dates, references and duplicates.','Invalid records go to quarantine for review.'],
 ['3 · Prepare','Mask patient names and keep revisions.','Corrections preserve earlier versions.'],
 ['4 · Summarise','Count arrivals and departures by branch.','Their running difference gives occupied beds.'],
 ['5 · Publish','Read the summary through the API.','The report exposes totals without patient identities.'],
 ['Separate device stream','Kafka sends readings to Spark.','Checkpoints let the stream resume after a restart.']
 ]}/>
 const r=rows[0]
 if(!r)return <article>No recorded runs yet.</article>
 if(tab==='Data quality')return <><article className="summary"><h2>{num(r.rejected)} of {num(r.records)} rows were excluded.</h2><p>The latest check accepted {num(r.rules.valid)} rows before selecting the latest revisions. Rejections are counted once under their first failure reason. The demo includes deliberately injected errors.</p></article>
 <Cards items={[['Accepted',num(100*r.score)+'%'],['Duplicates',r.rules.duplicate??0],['Other rejected rows',r.rejected-(r.rules.duplicate??0)]]}/>
 <Table title={'Latest check · '+stamp(r.at)+' IST'} headers={['Reason for exclusion','Rows']} rows={Object.entries(r.rules).filter(([k])=>k!=='valid').sort((a,b)=>b[1]-a[1]).map(([k,v])=>[rules[k]||k.replaceAll('_',' '),v])}/></>
 if(tab==='Pipeline runs')return <><article className="summary"><h2>Latest run · {stages[r.stage]} · {r.status}</h2><p>The recovery test deliberately set the acceptance threshold to 100%. A failed quality check stops that run before publication. A dash means the stage did not report that measure.</p></article>
 <Table title="Recent processing history" headers={['Started (IST)','Stage','Result','Rows checked','Rejected','Published','Duration']} rows={rows.map(x=>[stamp(x.at),stages[x.stage],x.status,num(x.records),num(x.rejected),num(x.published),x.seconds+' s'])}/></>
 if(tab==='Streaming')return <><article className="summary"><h2>How quickly were device messages processed?</h2><p>This is a recorded streaming test. A message can pass through multiple stages, so adding every row would double-count work. Empty batches can close time windows.</p></article>
 <Table title="Recorded batches" headers={['Time (IST)','Processing step','Input messages','Messages / sec','Duration']} rows={rows.map(x=>[stamp(x.at),modes[x.mode]||x.mode,num(x.records),num(x.rate),num(x.ms)+' ms'])}/></>
 return <><article className="summary"><h2>Which query finished sooner?</h2><p>Compare runs with the same workload and row count. Times are medians of three measured runs after warm-up. These small local tests do not predict production performance.</p></article>
 <Table title="Spark query measurements" headers={['Test','Rows','Median time','Rows / sec','File size']} rows={rows.map(x=>[x.name,num(x.records),num(x.seconds*1000)+' ms',num(Math.round(x.rows_per_second)),x.bytes?num(x.bytes/1024)+' KiB':'—'])}/></>
}
