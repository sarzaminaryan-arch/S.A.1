const test = require('node:test');
const assert = require('node:assert/strict');
const {classifyEmail: classify, literal} = require('../apps-script/Code.js');
test('exact host only, source allowlist, property quarantine', () => {
  assert.equal(classify('sc-noreply@google.com', 'https://sarzaminaryan.ir/', '').source, 'GSC');
  for (const url of ['https://sarzaminaryan.ir.evil.test/', 'https://evil.test/?sarzaminaryan.ir']) {
    assert.match(classify('sc-noreply@google.com', url, '').status, /^quarantine/);
  }
  assert.equal(classify('sc-noreply@google.com.evil.test', '', '').source, 'unknown');
  assert.match(classify('analytics-noreply@google.com', '', 'همیار جراحی').status, /^quarantine/);
  assert.equal(classify('analytics-noreply@google.com', '', 'سرزمین آریان').status, 'brand_match_review_required');
});
test('issue and validation scope; line wrapped canonical', () => {
  const r = classify('Google <sc-noreply@google.com>', 'successfully fixed',
    'Duplicate,\r\n Google chose different canonical than user');
  assert.equal(r.issue, 'Duplicate, Google chose different canonical than user');
  assert.equal(r.validation, 'passed_limited_scope');
  assert.equal(classify('sc-noreply@google.com', 'Some fixes failed', 'Page with redirect').validation, 'failed');
});
test('spreadsheet formula injection neutralized', () => {
  for (const value of ['=IMPORTXML("x")', '+1', '-1', '@x', '\tx']) assert.equal(literal(value), "'" + value);
  assert.equal(literal('normal'), 'normal');
});

const vm = require('node:vm');
const fs = require('node:fs');
function sandbox(failOnSecond = false) {
  const rows = [], files = new Map(), properties = new Map();
  let reads = 0, locks = 0;
  const folder = {getFoldersByName: () => ({hasNext: () => true, next: () => folder}),
    getFilesByName: n => ({hasNext: () => files.has(n), next: () => files.get(n)}),
    createFile: (n, content) => {const f = {getUrl: () => 'private:' + n}; files.set(n, f); return f;}};
  const sheet = {getLastRow: () => rows.length, appendRow: row => rows.push(row),
    getRange: (r,c,n,w) => ({getValues: () => rows.slice(r-1,r-1+n).map(x=>x.slice(c-1,c-1+w)),
      getDisplayValues: () => rows.slice(r-1,r-1+n).map(x=>x.slice(c-1,c-1+w))})};
  properties.set('SPREADSHEET_ID','test-book'); properties.set('ARCHIVE_FOLDER_ID','test-folder');
  const context = {
    LockService: {getScriptLock: () => ({tryLock: () => {locks++; return true;}, releaseLock: () => locks--})},
    PropertiesService: {getScriptProperties: () => ({getProperty: k => properties.get(k),
      setProperty: (k,v) => properties.set(k,v), deleteProperty: k=>properties.delete(k)})},
    SpreadsheetApp: {openById: () => ({getSheetByName: () => sheet}), flush: () => {}},
    DriveApp: {getFolderById: () => folder},
    Utilities: {base64DecodeWebSafe: s => Buffer.from(s, 'base64url'), newBlob: b => ({getDataAsString: () => b.toString()})},
    Gmail: {Users: {Messages: {list: () => ({messages:[{id:'one'},{id:'two'}]}), get: (_,id) => {
      reads++; if(failOnSecond && id==='two') throw Error('quota');
      return {internalDate:'1797200000000', payload: {mimeType:'text/plain', headers:[
        {name:'From', value:'sc-noreply@google.com'}, {name:'Subject', value:'=unsafe'}],
        body:{data:Buffer.from('https://sarzaminaryan.ir/ Page with redirect').toString('base64url')}}};
    }}}}
  };
  vm.createContext(context);
  vm.runInContext(fs.readFileSync(require.resolve('../apps-script/Code.js'),'utf8'), context);
  return {context,rows,files,properties,get reads(){return reads;},get locks(){return locks;}};
}
test('collector rerun deduplicates messages, archives privately, escapes subject', () => {
  const s=sandbox(); s.context.syncAnalyticsInbox(); s.context.syncAnalyticsInbox();
  assert.equal(s.rows.length,3); assert.equal(s.files.size,2); assert.equal(s.reads,2);
  assert.equal(s.rows[1][5],"'=unsafe"); assert.equal(s.rows[1][9],'needs_analysis');
  assert.equal(s.locks,0); assert.ok(s.properties.has('LAST_SUCCESS_UTC'));
});
test('partial failure preserves evidence and releases lock without success marker', () => {
  const s=sandbox(true); assert.throws(()=>s.context.syncAnalyticsInbox(),/collection failed/);
  assert.equal(s.rows.length,2); assert.equal(s.locks,0);
  assert.ok(s.properties.has('LAST_ERROR_UTC')); assert.ok(!s.properties.has('LAST_SUCCESS_UTC'));
});

test('noindex issue is captured without treating it as permission to change robots', () => {
  const r = classify('sc-noreply@google.com', "We're validating", "checking for 'Excluded by 'noindex' tag', 30 pages");
  assert.equal(r.issue, "Excluded by 'noindex' tag"); assert.equal(r.validation,'started');
});

test('Bing scan and Clarity are collected but unrelated properties stay quarantined', () => {
  assert.equal(classify('Bing <bingwb@microsoft.com>', 'Scan', 'https://sarzaminaryan.ir/').source,'Bing');
  assert.match(classify('bingwb@microsoft.com','Scan','https://qpedia.ir/').status,/^quarantine/);
  assert.equal(classify('maccount@microsoft.com','Clarity Sarzaminaryan','Finish setup').status,'brand_match_review_required');
  assert.equal(classify('maccount@microsoft.com','Other Microsoft mail','').source,'unknown');
});
