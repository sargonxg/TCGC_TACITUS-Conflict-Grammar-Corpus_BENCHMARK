const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs');

(async()=>{
  const url=process.argv[2];
  const browser=await chromium.launch({headless:true,
    executablePath:process.env.TACITUS_CHROMIUM || '/usr/bin/chromium',
    args:['--no-sandbox','--disable-dev-shm-usage']});
  try{
    const page=await browser.newPage({acceptDownloads:true,viewport:{width:390,height:844}});
    const errors=[], requests=[];
    page.on('pageerror',error=>errors.push(error.message));
    page.on('request',request=>requests.push([request.method(),request.url()]));
    const response=await page.goto(url,{waitUntil:'domcontentloaded'});
    assert.equal(response.status(),200);
    assert.match(await page.locator('#passage-count').textContent(),/\/ 12,000 characters/);

    // Counts use Unicode code points and reject oversized input before analysis.
    await page.locator('[data-task=events]').click();
    const passage=page.locator('#passage');
    await passage.fill('🗳'.repeat(5001));
    assert.equal(await page.locator('#passage-count').textContent(),'5,001 / 5,000 characters');
    assert.equal(await passage.getAttribute('aria-invalid'),'true');
    const beforeSubmit=requests.length;
    await page.locator('#run').click();
    assert.match(await page.locator('#status').textContent(),/at most 5,000/);
    assert.equal(requests.length,beforeSubmit);
    assert.equal(await passage.evaluate(node=>node===document.activeElement),true);

    // A benchmark case presents a separate provisional reference and clears it on editing.
    await page.locator('#example-case').selectOption({label:'GOV.UK · Call for evidence'});
    await page.locator('#example').click();
    assert.match(await passage.inputValue(),/Committee on Standards in Public Life/);
    const reference=page.locator('#case-reference');
    assert.equal(await reference.evaluate(node=>node.open),false);
    await reference.locator('summary').click();
    assert.match(await reference.locator('#case-annotation').textContent(),/called for/);
    assert.match(await reference.locator('#case-source a').first().getAttribute('href'),/^https:\/\/www.gov.uk\//);
    assert.match(await reference.locator('#case-source').textContent(),/Open Government Licence v3\.0/);

    // Known trigger helps test two matching words with different offsets.
    const source='🗳 Residents protested on Monday. Residents protested on Tuesday.';
    await passage.fill(source);
    assert.equal(await reference.isVisible(),false);
    await page.locator('#role-field summary').click();
    const at=source.lastIndexOf('protested');
    await passage.evaluate((node,start)=>node.setSelectionRange(start,start+'protested'.length),at);
    await page.locator('#trigger-type').selectOption('Protest');
    await page.locator('#save-trigger').click();
    await page.locator('#run').click();
    await page.locator('#result').waitFor({state:'visible'});
    const result=JSON.parse(await page.locator('#json').textContent());
    assert.equal(result.trigger_source,'provided');
    const event=result.events[0];
    assert.equal(event.trigger.text,'protested');
    assert.equal(event.trigger.start,Array.from(source.slice(0,at)).length);
    const link=page.getByRole('button',{name:'protested · Protest'});
    await link.focus();
    await page.keyboard.press('Enter');
    assert.equal(await link.getAttribute('aria-pressed'),'true');
    assert.equal(await page.locator('mark.selected-span').textContent(),'protested');
    assert.equal(await page.locator('mark.selected-span').evaluate(node=>node===document.activeElement),true);
    assert.match(await page.locator('#span-status').textContent(),new RegExp(`at characters ${event.trigger.start}`));

    // CSV uses column headings, code point offsets, a common event ID, and spreadsheet-safe quoting.
    const downloadPromise=page.waitForEvent('download');
    await page.locator('#download-csv').click();
    const download=await downloadPromise;
    assert.equal(download.suggestedFilename(),'tacitus-events.csv');
    const csv=fs.readFileSync(await download.path(),'utf8');
    assert.ok(csv.includes('"event_mention_id"'));
    assert.ok(csv.includes('"trigger","","protested","'+event.trigger.start+'","'+event.trigger.end+'"'));
    assert.deepEqual(await page.evaluate(()=>[
      csvCell('=1+1'),csvCell('  -1+1'),csvCell('\t@SUM(A1)'),csvCell('X,"Y"')
    ]),["\"'=1+1\"","\"'  -1+1\"","\"'\t@SUM(A1)\"","\"X,\"\"Y\"\"\""]);
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth),true);
    assert.deepEqual(errors,[]);
    const origin=new URL(url).origin;
    assert.ok(requests.every(([method,request])=>method==='GET'&&request.startsWith(origin)));
    console.log('Verified Unicode limits, GOV.UK attribution and reference isolation, keyboard span navigation, exact offsets, and safe CSV on the mobile workbench.');
  }finally{
    await browser.close();
  }
})().catch(error=>{console.error(error);process.exitCode=1});
