// Test our local application. Install Playwright under .tools/browser first.
const {chromium} = require('../.tools/browser/node_modules/playwright');
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const root = path.resolve(__dirname, '..');
(async()=>{
  const browser=await chromium.launch({headless:true});
  try {
    const page=await browser.newPage({viewport:{width:1440,height:1000}});
    const errors=[];
    page.on('pageerror',e=>errors.push(e.message));
    page.on('console',m=>{if(m.type()==='error'&&!m.text().includes('favicon'))errors.push(m.text());});
    await page.goto('http://127.0.0.1:8000/');
    await page.locator('#token').fill(fs.readFileSync(path.join(root,'data/admin-token.txt'),'utf8').trim());
    await page.locator('#login-form button').click();
    await page.locator('#workspace').waitFor({state:'visible'});
    await page.locator('.card').first().waitFor();
    assert.equal(await page.locator('.card').count(),4);
    assert.equal(await page.locator('#token').inputValue(),'');
    await page.screenshot({path:path.join(root,'docs/dashboard-desktop.png'),fullPage:true});
    await page.locator('.card button').first().click();
    await page.locator('#detail-dialog').waitFor({state:'visible'});
    await page.waitForFunction(()=>document.querySelector('#history-caption').textContent.length>0);
    assert.ok(await page.locator('#history-caption').textContent());
    await page.locator('#detail-dialog .close').click();
    const camera=page.locator('.card').filter({hasText:'Trampa · huerto'});
    await camera.locator('button').click();
    await page.waitForFunction(()=>document.querySelector('#trap-canvas').width===420);
    assert.ok((await page.locator('#trap-result').textContent()).includes('10'));
    await page.screenshot({path:path.join(root,'docs/trap-demo.png'),fullPage:true});
    await page.locator('#detail-dialog .close').click();
    await page.setViewportSize({width:390,height:844});
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth),false);
    await page.screenshot({path:path.join(root,'docs/dashboard-mobile.png'),fullPage:true});
    assert.deepEqual(errors,[]);
    console.log('Browser OK: login, 4 simulated nodes, history, trap image, mobile layout, no JS errors.');
  } finally {await browser.close();}
})().catch(e=>{console.error(e.message);process.exit(1);});
