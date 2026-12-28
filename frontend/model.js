import directory from './sites.json'
export const num=n=>n==null?'—':n.toLocaleString('en-IN',{maximumFractionDigits:2})
export const money=n=>n==null?'—':'₹'+num(n)
export const mean=(total,count)=>count?total/count:null
export const sum=(rows,key)=>rows.reduce((n,r)=>n+(r[key]??0),0)
export const dayLabel=d=>new Date(d+'T00:00:00Z').toLocaleDateString('en-GB',{day:'numeric',month:'short',year:'numeric',timeZone:'UTC'})
export const stamp=d=>new Date(d).toLocaleString('en-GB',{day:'numeric',month:'short',hour:'2-digit',minute:'2-digit',timeZone:'Asia/Kolkata'})
export const time=t=>new Date(t).toLocaleTimeString('en-GB',{hour:'2-digit',minute:'2-digit',timeZone:'Asia/Kolkata'})
export async function read(route,all=true){
  const rows=[]
  do{
    const res=await fetch('/api/v1/'+route+'?limit=500&offset='+rows.length)
    if(!res.ok)throw Error('No report available for '+route+'. Check the pipeline status.')
    const batch=await res.json()
    rows.push(...batch)
    if(!all||batch.length<500)return rows
  }while(true)
}
export function group(rows,key){
  const map=new Map()
  for(const row of rows){
    const id=row[key]
    if(!map.has(id))map.set(id,[])
    map.get(id).push(row)
  }
  return [...map].sort(([a],[b])=>String(a).localeCompare(String(b),'en',{numeric:true}))
}
export function site(id){return directory.find(s=>s.id===id)??{name:id,city:'Unmapped site'}}
export function unit(id,count){
  const n=Number(id.split('-')[1])
  return 'Unit '+String.fromCharCode(65+Math.floor(n/count))
}
// Combine simultaneous movements before finding the network peak.
export function timeline(rows){
  const events=new Map(),beds=new Map(),current=new Map()
  for(const r of rows){
    const t=Date.parse(r.ts)
    if(!events.has(t))events.set(t,[])
    events.get(t).push(r)
    beds.set(r.hospital,r.capacity)
  }
  const capacity=[...beds.values()].reduce((a,b)=>a+b,0)
  const points=[...events.keys()].sort((a,b)=>a-b).map(t=>{
    for(const r of events.get(t))current.set(r.hospital,r.occupied)
    return {t,occupied:[...current.values()].reduce((a,b)=>a+b,0),sites:new Map(current)}
  })
  const peak=points.reduce((best,p)=>p.occupied>best.occupied?p:best,points[0])
  return {beds,points,peak,capacity}
}
