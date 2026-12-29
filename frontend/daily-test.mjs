import {chromium} from 'playwright-core'
import assert from 'node:assert/strict'
const url=process.env.TEST_URL||'http://127.0.0.1:8000'
const browser=await chromium.launch({channel:'chrome',headless:true})
try{
  const page=await browser.newPage({viewport:{width:1400,height:1000}})
  page.setDefaultTimeout(8000)
  await page.goto(url+'/?view=operations')
  const date=page.getByLabel('Reporting date',{exact:true})
  const branch=page.getByLabel('Branch',{exact:true})
  await page.waitForSelector('tbody tr')
  assert.equal(await date.locator('option').count(),31)
  assert.equal(await branch.locator('option').count(),21)
  const totals=[]
  for(const day of ['01','02','15','31']){
    await date.selectOption('2025-01-'+day)
    await page.getByTestId('report-date').filter({hasText:new RegExp('^'+Number(day)+' Jan 2025')}).waitFor()
    const total=await page.locator('section h2').first().innerText()
    totals.push(total)
    const values=await page.locator('tbody').first().locator('tr td:nth-child(2)').allInnerTexts()
    assert.equal(values.length,20)
    assert.equal(values.reduce((a,n)=>a+Number(n),0),Number(total))
    console.log(day,total)
  }
  assert.ok(new Set(totals).size>1)
  await page.screenshot({path:'../reports/krishna-operations.png'})
  await branch.selectOption('hospital-0')
  for(const [day,n] of [['01','15'],['02','22']]){
    await date.selectOption('2025-01-'+day)
    await page.getByTestId('report-date').filter({hasText:Number(day)+' Jan 2025 · Bengaluru branch'}).waitFor()
    assert.equal(await page.locator('section h2').first().innerText(),n)
    assert.equal(await page.locator('tbody').first().locator('tr').count(),1)
    await page.getByRole('button',{name:'Billing',exact:true}).click()
    assert.equal(await page.locator('section h2').first().innerText(),n)
    await page.getByRole('button',{name:'Operations',exact:true}).click()
  }
  await page.getByText('Reset filters').click()
  await page.waitForSelector('tbody tr')
  assert.equal(await date.inputValue(),'2025-01-31')
  assert.equal(await branch.inputValue(),'')
  console.log('PASS branch, daily totals, billing, reset')
}finally{await browser.close()}
