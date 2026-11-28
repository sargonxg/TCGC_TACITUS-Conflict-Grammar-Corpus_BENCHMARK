'use strict';

const fs = require('node:fs');
const path = require('node:path');
const { once } = require('node:events');
const { createHash } = require('node:crypto');
const { analyze, decode } = require('./space/inference.js');
const weights = require('./contracts/models.lock.json').models;

const maxRecordBytes = 64 * 1024;
const oversizedMessage = 'Input exceeds 64 KiB per request.';
const usage = 'Usage: node tacitus.cjs [--jsonl] [--input FILE] [--models DIR]\n' +
  'Reads UTF-8 JSON from stdin unless --input names a file. Models default to space/models/.';
const tasks = new Set(['evidence', 'actors', 'events']);
const fields = new Set(['task', 'text', 'claim', 'include_participants', 'trigger']);
const triggerFields = new Set(['start', 'end', 'event_type']);
const utf8 = new TextDecoder('utf-8', { fatal: true });

function readWeight(filename, expectedBytes) {
  if (!fs.statSync(filename).isFile()) return null;
  const handle = fs.openSync(filename, 'r');
  try {
    const stat = fs.fstatSync(handle);
    if (!stat.isFile() || stat.size !== expectedBytes) return null;
    const raw = Buffer.allocUnsafe(expectedBytes + 1);
    let offset = 0;
    while (offset < raw.length) {
      const bytes = fs.readSync(handle, raw, offset, raw.length - offset, offset);
      if (bytes === 0) break;
      offset += bytes;
    }
    return raw.subarray(0, offset);
  } finally {
    fs.closeSync(handle);
  }
}

function loader(directory) {
  const models = new Map();
  return task => {
    if (models.has(task)) return models.get(task);
    const pinned = weights[task];
    const filename = path.join(directory, pinned.file);
    let raw;
    try {
      raw = readWeight(filename, pinned.bytes);
    } catch (error) {
      if (error.code === 'ENOENT') {
        throw Error(`Model file is missing for ${task}. Run python -m research.fetch_models.`);
      }
      throw error;
    }
    if (!raw || raw.length !== pinned.bytes || createHash('sha256').update(raw).digest('hex') !== pinned.sha256) {
      throw Error(`Model integrity check failed for ${task}. Run python -m research.fetch_models.`);
    }
    const record = JSON.parse(raw);
    if (record.model_id !== pinned.model_id || record.model_revision !== pinned.model_revision) {
      throw Error(`Model identity does not match the lock for ${task}.`);
    }
    const model = decode(record);
    models.set(task, model);
    return model;
  };
}

function options(args) {
  let jsonl = false;
  let directory = path.join(__dirname, 'space/models');
  let input = '-';
  for (let i = 0; i < args.length; i++) {
    const flag = args[i];
    if (flag === '--jsonl') {
      jsonl = true;
    } else if ((flag === '--models' || flag === '--input') && args[i + 1] && !args[i + 1].startsWith('--')) {
      if (flag === '--models') directory = args[++i];
      else input = args[++i];
    } else {
      throw Error(usage);
    }
  }
  return { jsonl, directory, input };
}

function requestText(raw) {
  try {
    return utf8.decode(raw);
  } catch {
    throw Error('Input must be valid UTF-8.');
  }
}

function requestBody(line) {
  try {
    return JSON.parse(line);
  } catch {
    throw Error('Invalid JSON request.');
  }
}

async function processRequest(line, load) {
  const request = requestBody(line);
  if (!request || typeof request !== 'object' || Array.isArray(request) || !tasks.has(request.task)) {
    throw Error('Set task to evidence, actors, or events.');
  }
  if (Object.keys(request).some(key => !fields.has(key))) throw Error('Unexpected request field.');
  if (request.task !== 'evidence' && Object.hasOwn(request, 'claim')) {
    throw Error('The claim field applies to Evidence.');
  }
  if (request.task !== 'events' && (Object.hasOwn(request, 'trigger') || Object.hasOwn(request, 'include_participants'))) {
    throw Error('The trigger and include_participants fields apply to Events.');
  }
  if (Object.hasOwn(request, 'include_participants') && typeof request.include_participants !== 'boolean') {
    throw Error('include_participants must be true or false.');
  }
  if (Object.hasOwn(request, 'trigger') && (!request.trigger || Array.isArray(request.trigger) ||
      typeof request.trigger !== 'object' || Object.keys(request.trigger).some(key => !triggerFields.has(key)))) {
    throw Error('trigger must be an object with start, end, and event_type.');
  }
  return analyze(request.task, request.text, request.claim, request.include_participants ?? false,
    request.trigger ?? null, load);
}

async function singleRecord(input) {
  const chunks = [];
  let size = 0;
  for await (const chunk of input) {
    size += chunk.length;
    if (size > maxRecordBytes) throw Error(oversizedMessage);
    chunks.push(chunk);
  }
  return Buffer.concat(chunks, size);
}

async function* jsonlRecords(input) {
  const buffer = Buffer.allocUnsafe(maxRecordBytes);
  let length = 0;
  let oversized = false;
  let previousCR = false;

  function append(chunk, start, end) {
    if (oversized) return;
    if (end - start > buffer.length - length) {
      oversized = true;
      return;
    }
    length += chunk.copy(buffer, length, start, end);
  }

  for await (const chunk of input) {
    let start = 0;
    for (let i = 0; i < chunk.length; i++) {
      const byte = chunk[i];
      if (previousCR) {
        previousCR = false;
        if (byte === 10) {
          start = i + 1;
          continue;
        }
      }
      if (byte !== 10 && byte !== 13) continue;
      append(chunk, start, i);
      yield { raw: buffer.subarray(0, length), oversized };
      length = 0;
      oversized = false;
      previousCR = byte === 13;
      start = i + 1;
    }
    append(chunk, start, chunk.length);
  }
  if (length || oversized) yield { raw: buffer.subarray(0, length), oversized };
}

async function write(result, indentation) {
  if (!process.stdout.write(JSON.stringify(result, null, indentation) + '\n')) {
    await once(process.stdout, 'drain');
  }
}

async function main(args) {
  if (args.includes('--help')) {
    console.log(usage);
    return;
  }
  const config = options(args);
  const load = loader(config.directory);
  const input = config.input === '-' ? process.stdin : fs.createReadStream(config.input);
  if (!config.jsonl) {
    await write(await processRequest(requestText(await singleRecord(input)), load), 2);
    return;
  }
  let line = 0;
  for await (const record of jsonlRecords(input)) {
    line++;
    let result;
    try {
      if (record.oversized) throw Error(oversizedMessage);
      const text = requestText(record.raw);
      if (!text.trim()) continue;
      result = await processRequest(text, load);
    } catch (error) {
      process.exitCode = 2;
      result = { line, error: error.message };
    }
    await write(result);
  }
}

main(process.argv.slice(2)).catch(error => {
  process.exitCode = 1;
  console.error(error.code === 'ENOENT' ? 'Input file is missing.' : error.message);
});
