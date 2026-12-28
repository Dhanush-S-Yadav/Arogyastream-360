import {chromium} from 'playwright-core'
const browser=await chromium.launch({channel:'chrome',headless:true})
try{
 const page=await browser.newPage({viewport:{width:1360,height:900}})
 await page.goto('http://127.0.0.1:18001')
 await page.waitForSelector('tbody tr')
 if(!(await page.locator('main').isInViewport?.()) && (await page.locator('main').boundingBox()).y>200)throw Error('Layout'); await page.screenshot({path:'../reports/dashboard.png'})
 for(const button of await page.locator('nav button').all()){
   const name=await button.innerText()
   await button.click()
   await page.getByRole('heading',{level:1,name,exact:true}).waitFor()
   if(name!=='Lineage')await page.waitForSelector('tbody tr',{timeout:5000})
   console.log('PASS',name)
 }
 await page.getByText('Admissions',{exact:true}).first().click()
 await page.getByLabel('hospital').fill('hospital-0')
 await page.waitForFunction(()=>document.querySelector('tbody')?.innerText.includes('hospital-0')&&!document.querySelector('tbody').innerText.includes('hospital-1'))
 await page.setViewportSize({width:390,height:844})
 await page.screenshot({path:'../reports/mobile.png',fullPage:true})
}finally{await browser.close()}
