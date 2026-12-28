// Requires Playwright in the review environment. Uses only the loopback UI.
const { chromium } = require('playwright')
const assert = require('node:assert/strict')

async function review(page) {
  const errors = []
  page.setDefaultTimeout(15000)
  page.on('pageerror', e => errors.push(e.message))
  const role = (kind, name) => page.getByRole(kind, {name, exact:true})
  const click = name => role('button', name).click()
  const select = (name,label) => role('combobox',name).selectOption({label})
  const see = (s, text) => page.locator(s).filter({hasText:text}).first().waitFor()
  const text = s => page.locator(s).first().innerText()
  const exact = (s, value) => page.locator(s).getByText(value, {exact:true}).first().waitFor()
  const fits = async () => assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
  const ask = async q => {
    const entry = role('textbox','Ask CricketIQ')
    await entry.fill(q)
    await entry.press('Enter')
  }
  await page.goto('http://127.0.0.1:5173/')
  await see('.cards','47,997')
  await select('Score list','Highest totals')
  await select('Batting team','Multan Sultans')
  await select('Venue','Rawalpindi')
  const cases = [[2023,'12.02',711,355],[2024,'10.70',428,240],[2018,null]]
  for (const [year,rate,runs,balls] of cases) {
    await select('Calendar year', String(year))
    if (rate) {
      await exact('.cards',rate)
      await exact('.cards',String(runs))
      await see('.cards',balls+' legal balls')
      await see('footer','v1')
    } else {
      await role('heading','No listed innings').waitFor()
      assert.equal(await page.locator('.cards').count(),0)
    }
  }
  console.log('PASS Overview T01 v1, 2023, 2024 and empty 2018')
  await click('Teams')
  await select('Team','Multan Sultans')
  await select('Opponent','Quetta Gladiators')
  await select('Calendar year','2023')
  await select('Venue','Rawalpindi')
  await see('.matchup','262')
  await see('.matchup','253')
  await click('Swap teams')
  await see('.side','Quetta')
  assert.match(await text('.side'), /Quetta/)
  await click('View matches')
  await see('.fixture','262')
  assert.equal(await page.locator('.fixture').count(),1)
  await click('Reset')
  await see('.band','219 provisional')
  await page.getByRole('searchbox').fill('2023-03-11')
  await see('.fixture','262')
  await page.getByRole('searchbox').fill('zzz')
  await see('.notice','No matching')
  await click('Rankings')
  await see('.rankline','3,504')
  await page.locator('button.rankline').filter({hasText:'Babar Azam'}).first().click()
  await see('.player','3,504')
  await click('Compare players')
  assert(await page.locator('.entry').first().isDisabled())
  await page.getByRole('searchbox').fill('Fakhar')
  await page.locator('.entry').filter({hasText:'Fakhar Zaman'}).first().click()
  await see('.player','2,525')
  console.log('PASS Teams, swap, match search, rankings and player comparison')
  await click('Assistant')
  for (const [year,rate,runs,balls] of cases) {
    await ask('Multan Sultans run rate in Rawalpindi '+year+' T01')
    await exact('.answerStat',rate || 'No listed records')
    const card = await text('.answerStat')
    for (const part of ['T01','v1','Multan Sultans','Rawalpindi',String(year)]) assert(card.includes(part),card)
    if (rate) assert(card.includes(runs+' runs from '+balls+' legal balls'))
    await click('Clear')
  }
  await click('Explain bowling economy and show Rashid Khan’s economy')
  await exact('.answerStat','6.14')
  await page.locator('.response>details summary').click()
  await see('.response>details small','docs/METRICS.md · Definitions')
  await fits()
  await page.setViewportSize({width:390,height:844})
  await fits()
  await click('Clear')
  await click('Mohammad Irfan wickets')
  await see('.pick','row 48')
  assert.equal(await page.locator('button.pick').count(),2)
  await page.locator('button.pick').filter({hasText:'row 48'}).click()
  await exact('.answerStat','22')
  await click('PSL 8 standings on equal points')
  await see('.response','no verified PSL editions')
  await fits()
  assert.deepEqual(errors,[])
  console.log('PASS Assistant rates, null record, citation, identity, edition limit and narrow layout')
}

async function main() {
  const browser = await chromium.launch({executablePath:process.env.CHROMIUM_PATH || undefined})
  try {
    const page = await browser.newPage({viewport:{width:1360,height:940}})
    await review(page)
  } finally {
    await browser.close()
  }
}
main().catch(e => { console.error(e); process.exitCode=1 })
