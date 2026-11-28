const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs');
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.TACITUS_CHROMIUM || '/usr/bin/chromium',args:['--no-sandbox','--disable-dev-shm-usage']});
 try {
  const page=await browser.newPage({acceptDownloads:true,viewport:{width:390,height:844}});
  const errors=[], writes=[];
  page.on('pageerror',error=>errors.push(error.message));
  page.on('request',request=>{if(request.method()!=='GET')writes.push(request.url());});
  const response=await page.goto(process.argv[2],{waitUntil:'domcontentloaded',timeout:20000});
  assert.equal(response.status(),200);
  const expected={
   evidence:['The office approved 19 applications on Monday. It rejected 4 others.','The office approved 19 applications.'],
   actors:['🗳️ Angela Merkel spoke in Berlin. Reuters covered the meeting. <img src=x onerror=alert(1)>',''],
   events:['Residents protested in London. Police arrested a demonstrator and the mayor requested a review.','']
  };
  let last;
  const check=async(task,roles)=>{
   await page.locator('[data-task="'+task+'"]').click();
   const [text,claim]=expected[task];
   await page.locator('#passage').fill(text);
   if(task==='evidence')await page.locator('#claim').fill(claim);
   if(roles)await page.locator('#roles').check();
   await page.locator('#run').click();
   await page.locator('article#result').waitFor({state:'visible',timeout:15000});
   const payload=JSON.parse(await page.locator('#json').textContent());
   assert.equal(payload.task,task);
   if(process.argv[2].startsWith('https://'))assert.match(payload.model_revision,/^[0-9a-f]{40}$/);
   const spans=payload.mentions??payload.events?.flatMap(event=>[event.trigger,...event.participants])??[];
   if(task!=='evidence')assert.ok(spans.length>0,task+' should predict at least one demo span');
   for(const span of spans)assert.equal(Array.from(text).slice(span.start,span.end).join(''),span.text);
   if(task==='evidence')assert.ok(payload.verdict && typeof payload.review_required==='boolean');
   if(task==='actors')assert.equal(await page.locator('#source img').count(),0);
   if(task==='events') {
    assert.equal(Boolean(payload.roles_model_revision),roles);
    for(const event of payload.events) {
     assert.equal(event.assertion_status,'unknown');
     if(!roles)assert.deepEqual(event.participants,[]);
    }
   }
   assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth),true);
   last=payload;
   console.log(task,roles?'with experimental roles':'',await page.locator('#summary').textContent());
  };
  for(const task of Object.keys(expected))await check(task,false);
  await check('events',true);
  const [download]=await Promise.all([page.waitForEvent('download'),page.locator('#download').click()]);
  const file=await download.path();
  assert.deepEqual(JSON.parse(fs.readFileSync(file,'utf8')),last);
  assert.equal(download.suggestedFilename(),'tacitus-events.json');
  await page.locator('#passage').fill('X'.repeat(5001));
  await page.locator('#run').click();
  await page.locator('#status').getByText(/Use at most/).waitFor();
  assert.deepEqual(errors,[]);
  assert.deepEqual(writes,[]);
  console.log('JSON download, invalid input, responsive layout, and local-only processing verified.');
 } finally {await browser.close();}
})().catch(error=>{console.error(error);process.exitCode=1});
