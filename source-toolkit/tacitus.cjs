'use strict';
const fs = require('node:fs');
const path = require('node:path');
const readline = require('node:readline');
const { createHash } = require('node:crypto');
const { analyze, decode } = require('./space/inference.js');
const weights = require('./contracts/models.lock.json').models;

const maxRecordBytes = 64 * 1024;
const usage = 'Usage: node tacitus.cjs [--jsonl] [--models DIR]\nReads JSON from stdin. Models default to space/models/.';
const tasks = new Set(['evidence', 'actors', 'events']);
const fields = new Set(['task', 'text', 'claim', 'include_participants', 'trigger']);

function loader(directory) {
  const models = new Map();
  return task => {
    if (models.has(task)) return models.get(task);
    const pinned = weights[task];
    const filename = path.join(directory, pinned.file);
    const raw = fs.readFileSync(filename);
    if (raw.length !== pinned.bytes || createHash('sha256').update(raw).digest('hex') !== pinned.sha256)
      throw Error(`Model integrity check failed for ${task}. Run python -m research.fetch_models.`);
    const model = decode(JSON.parse(raw));
    models.set(task, model);
    return model;
  };
}

function options(args) {
  let jsonl = false, directory = path.join(__dirname, 'space/models');
  for (let i = 0; i < args.length; i++) {
    const item = args[i];
    if (item === '--jsonl') jsonl = true;
    else if (item === '--models' && args[i + 1] && !args[i + 1].startsWith('--')) directory = args[++i];
    else throw Error(usage);
  }
  return { jsonl, directory };
}

async function processRequest(line, load) {
  if (Buffer.byteLength(line) > maxRecordBytes) throw Error('Input exceeds 64 KiB per request.');
  const request = JSON.parse(line);
  if (!request || typeof request !== 'object' || Array.isArray(request) || !tasks.has(request.task))
    throw Error('Set task to evidence, actors, or events.');
  if (Object.keys(request).some(key => !fields.has(key))) throw Error('Unexpected request field.');
  if (request.task !== 'evidence' && Object.hasOwn(request,'claim'))
    throw Error('The claim field applies to Evidence.');
  if (request.task !== 'events' && (Object.hasOwn(request,'trigger') || Object.hasOwn(request,'include_participants')))
    throw Error('The trigger and include_participants fields apply to Events.');
  if (Object.hasOwn(request, 'include_participants') && typeof request.include_participants !== 'boolean')
    throw Error('include_participants must be true or false.');
  if (Object.hasOwn(request,'trigger') && (!request.trigger || Array.isArray(request.trigger) ||
      typeof request.trigger !== 'object' || Object.keys(request.trigger).some(key => !['start','end','event_type'].includes(key))))
    throw Error('trigger must be an object with start, end, and event_type.');
  return analyze(request.task,request.text,request.claim,request.include_participants ?? false,request.trigger ?? null,load);
}

async function main() {
  if (process.argv.includes('--help')) { console.log(usage); return; }
  const config = options(process.argv.slice(2));
  const load = loader(config.directory);
  if (!config.jsonl) {
    const chunks = [];
    let size = 0;
    for await (const chunk of process.stdin) {
      size += chunk.length;
      if (size > maxRecordBytes) throw Error('Input exceeds 64 KiB per request.');
      chunks.push(chunk);
    }
    console.log(JSON.stringify(await processRequest(Buffer.concat(chunks).toString('utf8'),load),null,2));
    return;
  }
  let index = 0;
  for await (const line of readline.createInterface({input:process.stdin,crlfDelay:Infinity})) {
    index++;
    if (!line.trim()) continue;
    try { console.log(JSON.stringify(await processRequest(line,load))); }
    catch (error) {
      process.exitCode = 2;
      const message = error instanceof SyntaxError ? 'Invalid JSON request.' :
        error.code === 'ENOENT' ? 'Model file is missing. Run python -m research.fetch_models.' : error.message;
      console.log(JSON.stringify({line:index,error:message}));
    }
  }
}

main().catch(error => {
  process.exitCode = 1;
  console.error(error instanceof SyntaxError ? 'Invalid JSON request.' :
    error.code === 'ENOENT' ? 'Model file is missing. Run python -m research.fetch_models.' : error.message);
});
