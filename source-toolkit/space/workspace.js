'use strict';
const examples={
  evidence:['Northbridge City Council scheduled its budget vote for next Tuesday. The motion has not yet been voted on.','The council has already voted on the budget.'],
  actors:['The United Nations issued a statement in Geneva. Angela Merkel spoke to reporters, and Reuters covered the announcement.',''],
  events:['The town council requested a review. Residents protested on Monday. Residents protested again on Wednesday after talks broke down.','']
};
const el=id=>document.getElementById(id);
const buttons=Array.from(document.querySelectorAll('[data-task]'));
let task='evidence',current=null,generation=0,knownTrigger=null;

function invalidate() {
  generation++;
  current=null;
  el('result').hidden=true;
  el('status').textContent='';
  el('run').disabled=false;
}

function loadExample() {
  clearTrigger();
  invalidate();
  [el('passage').value,el('claim').value]=examples[task];
}

function clearTrigger() {
  knownTrigger=null;
  el('known-trigger').textContent='';
  el('clear-trigger').hidden=true;
}

el('save-trigger').addEventListener('click',()=>{
  const source=el('passage');
  if(source.selectionEnd===source.selectionStart) {
    el('known-trigger').textContent='Select the trigger words in the source passage first.';
    return;
  }
  knownTrigger={
    start:Array.from(source.value.slice(0,source.selectionStart)).length,
    end:Array.from(source.value.slice(0,source.selectionEnd)).length,
    event_type:el('trigger-type').value
  };
  el('known-trigger').textContent='Selected trigger — '+source.value.slice(source.selectionStart,source.selectionEnd);
  el('clear-trigger').hidden=false;
  el('roles').checked=true;
  invalidate();
});
el('clear-trigger').addEventListener('click',()=>{clearTrigger();invalidate();});
el('trigger-type').addEventListener('change',()=>{
  if(knownTrigger) {
    knownTrigger.event_type=el('trigger-type').value;
    invalidate();
  }
});

function highlight(text,spans) {
  const source=el('source');
  const characters=Array.from(text);
  const edges=Array.from(new Set([0,characters.length,...spans.flatMap(item=>[item.start,item.end])])).sort((a,b)=>a-b);
  source.replaceChildren();
  for(let i=1;i<edges.length;i++) {
    const [left,right]=[edges[i-1],edges[i]];
    const segment=characters.slice(left,right).join('');
    const matching=spans.filter(item=>item.start<=left&&item.end>=right);
    if(matching.length) {
      const mark=document.createElement('mark');
      mark.textContent=segment;
      mark.title=matching.map(item=>item.role??item.type).join(', ');
      source.append(mark);
    } else source.append(segment);
  }
}

const label=value=>value.replaceAll('_',' ');
function display(payload,text) {
  current=payload;
  const version=payload.model_revision?.slice(0,12);
  el('version').textContent=`${payload.model_id} · ${version} · Schema ${payload.schema_version}`;
  el('warning').textContent=payload.warnings.join(' ');
  const labels=[];
  let spans=[];
  if (payload.task==='evidence') {
    el('summary').textContent=label(payload.verdict)+(payload.review_required?' · Review required':'');
    for (const [name,score] of Object.entries(payload.scores)) labels.push(`${label(name)} · ${(score*100).toFixed(1)}%`);
  } else if(payload.task==='actors') {
    const {mentions}=payload;
    el('summary').textContent=`${mentions.length} actor mention${mentions.length===1?'':'s'}`;
    spans=mentions;
    for(const mention of mentions) labels.push(`${mention.text} · ${label(mention.type)}`);
  } else {
    const {events}=payload;
    el('summary').textContent=`${events.length} proposed event mention${events.length===1?'':'s'}`;
    spans=events.flatMap(event=>[event.trigger,...event.participants]);
    for(const event of events) {
      const parts=event.participants.map(item=>`${label(item.role)} = ${item.text}`).join(', ');
      const status=event.participant_status==='limit_reached'?'Participant scan limit reached':
        event.participant_status==='disabled'?'Participant scan off':parts||'No participant candidate scored high enough';
      labels.push(`${event.trigger.text} · ${label(event.event_type)} · ${status}`);
    }
  }
  highlight(text,spans);
  const list=document.createElement('ul');
  for(const item of labels) {
    const li=document.createElement('li');
    li.textContent=item;
    list.append(li);
  }
  el('details').replaceChildren(list);
  el('json').textContent=JSON.stringify(payload,null,2);
  el('result').hidden=false;
}

for(const button of buttons) button.addEventListener('click',()=>{
  const next=button.dataset.task;
  if(next===task) return;
  task=next;
  invalidate();
  for(const item of buttons) item.setAttribute('aria-pressed',String(item===button));
  el('claim-field').hidden=task!=='evidence';
  el('claim').required=task==='evidence';
  el('role-field').hidden=task!=='events';
  el('run').textContent=task==='evidence'?'Check claim':'Extract mentions';
});

el('example').addEventListener('click',loadExample);
el('analysis').addEventListener('submit',async event=>{
  event.preventDefault();
  const turn=++generation;
  const text=el('passage').value,claim=el('claim').value;
  el('result').hidden=true;
  el('run').disabled=true;
  el('status').textContent='Analyzing passage…';
  try{
    const result=await tacitus.analyze(task,text,claim,el('roles').checked,knownTrigger);
    if(turn===generation){display(result,text);el('status').textContent='';}
  }catch(error){
    if(turn===generation)el('status').textContent=error.message;
  }finally{
    if(turn===generation)el('run').disabled=false;
  }
});
el('passage').addEventListener('input',()=>{clearTrigger();invalidate();});
el('claim').addEventListener('input',invalidate);
el('roles').addEventListener('change',invalidate);
el('download').addEventListener('click',()=>{
  if(!current) return;
  const url=URL.createObjectURL(new Blob([JSON.stringify(current,null,2)],{type:'application/json'}));
  const link=document.createElement('a');
  link.href=url;
  link.download=`tacitus-${current.task}.json`;
  link.click();
  setTimeout(()=>URL.revokeObjectURL(url),1000);
});
loadExample();
