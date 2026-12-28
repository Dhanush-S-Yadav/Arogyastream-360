import {chromium} from 'playwright-core'
import assert from 'node:assert/strict'
const browser=await chromium.launch({channel:'chrome',headless:true})
try{
 const page=await browser.newPage({viewport:{width:1400,height:1000}})
 page.setDefaultTimeout(12000)
 await page.goto(process.env.TEST_URL||'http://127.0.0.1:18001')
 await page.waitForSelector('.eventRow')
 assert.equal(await page.locator('.liveSite').count(),20)
 const read=()=>page.getByTestId('event-count').innerText()
 const start=await read()
 await page.waitForFunction(v=>document.querySelector('[data-testid=event-count]').innerText!==v,start)
 console.log('Live network',start,'→',await read())
 await page.getByText('Pause feed').click()
 const held=await read()
 await page.waitForTimeout(1300)
 assert.equal(held,await read())
 await page.getByText('Resume feed').click()
 await page.waitForFunction(v=>document.querySelector('[data-testid=event-count]').innerText!==v,held)
 await page.waitForTimeout(4000)
 await page.screenshot({path:'../reports/live.png',fullPage:true})
 await page.getByLabel('Hospital',{exact:true}).selectOption('hospital-19')
 await page.waitForSelector('.eventRow')
 assert.equal(await page.locator('.liveSite').count(),1)
 const first=await read()
 await page.waitForFunction(v=>document.querySelector('[data-testid=event-count]').innerText!==v,first)
 assert.ok((await page.locator('.eventRow b').allInnerTexts()).every(n=>n==='Ravi Court Hospital'))
 console.log('Hospital 20',first,'→',await read())
 await page.setViewportSize({width:390,height:844})
 assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),390)
 await page.getByText('Show all hospitals').click()
 await page.waitForSelector('.eventRow')
 await page.screenshot({path:'../reports/live-mobile.png',fullPage:true})
 await page.setViewportSize({width:1400,height:980})
 for(const name of ['Operations','Bed occupancy','Admissions','Discharges','Laboratory','Pharmacy','Billing','ICU events','Data quality','Pipeline runs','Streaming','Benchmarks','Lineage']){
   await page.getByRole('button',{name,exact:true}).click()
   await page.waitForSelector('tbody tr')
   if(name==='Operations'){
      assert.equal(await page.locator('select[aria-label="Hospital"] option').count(),21)
      assert.equal(await page.locator('tbody').first().locator('tr').count(),20)
   }
   console.log('PASS',name)
 }
}finally{await browser.close()}
