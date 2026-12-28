import {chromium} from 'playwright-core'
import assert from 'node:assert/strict'
const browser=await chromium.launch({channel:'chrome',headless:true})
try{
 const page=await browser.newPage({viewport:{width:1400,height:980}})
 page.setDefaultTimeout(8000)
 await page.goto(process.env.TEST_URL||'http://127.0.0.1:18001')
 await page.getByRole('button',{name:'Operations',exact:true}).click()
 await page.waitForSelector('tbody tr')
 const main=page.locator('main')
 assert.match(await main.innerText(),/80 of 100 beds/)
 await page.screenshot({path:'../reports/dashboard.png',fullPage:true})
 const slider=page.getByRole('slider')
 await slider.press('End')
 assert.match(await main.innerText(),/0 occupied · 0%/)
 await page.getByText('Show peak').click()
 await page.getByLabel('Hospital',{exact:true}).selectOption('hospital-0')
 assert.match(await main.innerText(),/40 of 50 beds/)
 assert.doesNotMatch(await page.locator('tbody').first().innerText(),/Hyderabad/)
 await page.getByText('Reset filters').click()
 for(const button of await page.locator('nav button').all()){
   const name=await button.innerText()
   if(name==='Live events')continue
   await button.click()
   await page.getByRole('heading',{level:1,name,exact:true}).waitFor()
   await page.waitForSelector('tbody tr')
   assert.doesNotMatch(await page.locator('tbody').first().innerText(),/hospital-\d|department-\d|undefined|NaN/)
   if(name==='Billing')assert.match(await main.innerText(),/₹17,44,090/)
   if(name==='Laboratory')assert.match(await main.innerText(),/84 min/)
   console.log('PASS',name)
 }
 await page.getByRole('button',{name:'Operations',exact:true}).click()
 await page.waitForSelector('input[type=range]')
 await page.setViewportSize({width:390,height:844})
 await page.screenshot({path:'../reports/mobile.png',fullPage:true})
 assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth),390)
}finally{await browser.close()}
