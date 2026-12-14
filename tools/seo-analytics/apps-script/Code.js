/* Analysis inbox only. No WordPress, GitHub token, publication or deployment code. */
const HEADERS = ['message_id', 'received_utc', 'collected_utc', 'source', 'property_status',
  'subject', 'archive_url', 'issue', 'validation', 'review_status'];

function classifyEmail(sender, subject, body) {
  const address = (sender.match(/<([^>]+)>/) || [null, sender])[1].trim().toLowerCase();
  const source = address === 'sc-noreply@google.com' ? 'GSC' :
    address === 'analytics-noreply@google.com' ? 'GA4' :
    address === 'bingwb@microsoft.com' ? 'Bing' :
    address === 'maccount@microsoft.com' && /Clarity/i.test(subject) ? 'Clarity' : 'unknown';
  // Domain must be an exact URL host, not a tracking parameter or lookalike.
  const target = /https?:\/\/(?:www\.)?sarzaminaryan\.ir(?=[/\s<>"']|$)/i.test(subject + '\n' + body);
  // A brand title is evidence for manual review, NOT verified GA property identity.
  const status = target ? 'domain_present_review_required' :
    /سرزمین\s*آریان|(?:^|\s)Sarzaminaryan(?=\s|$|[!:،])/i.test(subject + '\n' + body) ? 'brand_match_review_required' : 'quarantine_property_unknown';
  const issues = ['Crawled - currently not indexed', 'Page with redirect',
    'Duplicate, Google chose different canonical than user', 'Duplicate without user-selected canonical',
    "Excluded by 'noindex' tag", 'Not found (404)', 'Discovered - currently not indexed'];
  const clean = body.replace(/\s+/g, ' ');
  return {source, status, issue: issues.find(x => clean.includes(x)) || '',
    validation: /Some fixes failed/i.test(subject) ? 'failed' :
      /successfully fixed/i.test(subject) ? 'passed_limited_scope' :
      /validating/i.test(subject) ? 'started' : 'notice'};
}

function textParts(part) {
  let out = [];
  if (part.body && part.body.data && ['text/plain', 'text/html'].includes(part.mimeType)) {
    const text = Utilities.newBlob(Utilities.base64DecodeWebSafe(part.body.data)).getDataAsString();
    out.push({type: part.mimeType, text});
  }
  (part.parts || []).forEach(p => { out = out.concat(textParts(p)); });
  return out;
}

function childFolder(parent, name) {
  const found = parent.getFoldersByName(name);
  return found.hasNext() ? found.next() : parent.createFolder(name);
}

function putFile(folder, name, content, mime) {
  const found = folder.getFilesByName(name);
  // Stable message-id names make retries safe; never overwrite original evidence.
  return found.hasNext() ? found.next() : folder.createFile(name, content, mime);
}

function literal(value) {
  const text = String(value == null ? '' : value);
  return /^[=+\-@\t\r]/.test(text) ? "'" + text : text;
}

function archiveAttachments(part, messageId, folder) {
  if (part.filename && part.body) {
    const name = messageId + '-' + (part.partId || '0').replace(/[^\w.-]/g, '_') + '-' +
      part.filename.replace(/[^\w.\u0600-\u06ff-]/g, '_');
    if (!folder.getFilesByName(name).hasNext()) {
      const data = part.body.attachmentId ?
        Gmail.Users.Messages.Attachments.get('me', messageId, part.body.attachmentId).data : part.body.data;
      if (data) folder.createFile(Utilities.newBlob(Utilities.base64DecodeWebSafe(data), part.mimeType, name));
    }
  }
  (part.parts || []).forEach(p => archiveAttachments(p, messageId, folder));
}

function syncAnalyticsInbox() {
  const lock = LockService.getScriptLock();
  if (!lock.tryLock(1000)) return;
  const props = PropertiesService.getScriptProperties();
  try {
    const spreadsheetId = props.getProperty('SPREADSHEET_ID');
    const folderId = props.getProperty('ARCHIVE_FOLDER_ID');
    if (!spreadsheetId || !folderId) throw new Error('Configure SPREADSHEET_ID and ARCHIVE_FOLDER_ID');
    const book = SpreadsheetApp.openById(spreadsheetId);
    const inbox = book.getSheetByName('EmailInbox') || book.insertSheet('EmailInbox');
    if (!inbox.getLastRow()) inbox.appendRow(HEADERS);
    if (inbox.getRange(1, 1, 1, HEADERS.length).getValues()[0].join('|') !== HEADERS.join('|')) {
      throw new Error('Unexpected EmailInbox schema; no data written');
    }
    const known = new Set(inbox.getLastRow() > 1 ?
      inbox.getRange(2, 1, inbox.getLastRow() - 1, 1).getDisplayValues().flat() : []);
    const root = DriveApp.getFolderById(folderId);
    // Fixed search, paginated backfill. No unread filter: reading never marks mail read.
    // Include all GA performance emails because many omit the website domain.
    const q = '(from:sc-noreply@google.com "sarzaminaryan.ir") OR ' +
      '(from:analytics-noreply@google.com subject:"performance report") OR ' +
      'from:bingwb@microsoft.com OR (from:maccount@microsoft.com subject:Clarity)';
    const start = Date.now();
    let token = props.getProperty('PAGE_TOKEN') || undefined;
    let added = 0;
    do {
      const page = Gmail.Users.Messages.list('me', {q, maxResults: 25, pageToken: token, includeSpamTrash: true});
      for (const ref of page.messages || []) {
        if (known.has(ref.id)) continue;
        const msg = Gmail.Users.Messages.get('me', ref.id, {format: 'full'});
        const headers = {};
        (msg.payload.headers || []).forEach(h => { headers[h.name.toLowerCase()] = h.value; });
        const parts = textParts(msg.payload);
        const body = parts.filter(p => p.type === 'text/plain').map(p => p.text).join('\n') ||
          parts.map(p => p.text.replace(/<[^>]*>/g, ' ')).join('\n');
        const result = classifyEmail(headers.from || '', headers.subject || '', body);
        if (result.source === 'unknown') continue;
        const received = new Date(Number(msg.internalDate)).toISOString();
        const day = childFolder(root, received.slice(0, 10));
        const bucket = childFolder(day, result.status.startsWith('quarantine') ? 'quarantine' : 'gmail');
        // Preserve full MIME JSON and attachment bytes privately; do not follow email URLs.
        const raw = putFile(bucket, ref.id + '.json', JSON.stringify(msg), 'application/json');
        archiveAttachments(msg.payload, ref.id, bucket);
        inbox.appendRow([ref.id, received, new Date().toISOString(), result.source, result.status,
          headers.subject || '', raw.getUrl(), result.issue, result.validation, 'needs_analysis'].map(literal));
        SpreadsheetApp.flush();
        known.add(ref.id); added++;
      }
      token = page.nextPageToken;
      // Commit cursor only after the WHOLE page succeeded. Failed pages replay with id deduplication.
      if (token) props.setProperty('PAGE_TOKEN', token); else props.deleteProperty('PAGE_TOKEN');
    } while (token && Date.now() - start < 180000);
    props.setProperty('LAST_SUCCESS_UTC', new Date().toISOString());
    props.setProperty('LAST_ADDED', String(added));
    props.deleteProperty('LAST_ERROR_UTC');
  } catch (e) {
    props.setProperty('LAST_ERROR_UTC', new Date().toISOString());
    // Avoid message bodies, tokens and tracking links in execution logs.
    throw new Error('Analytics collection failed. Cursor retained; inspect Google execution error securely.');
  } finally { lock.releaseLock(); }
}

function installHourlyTrigger() {
  // Must be run and OAuth-approved by mailbox owner. Arena connection does not authorize this script.
  const props = PropertiesService.getScriptProperties();
  if (!props.getProperty('SPREADSHEET_ID') || !props.getProperty('ARCHIVE_FOLDER_ID')) {
    throw new Error('Configure properties before installing');
  }
  if (!ScriptApp.getProjectTriggers().some(t => t.getHandlerFunction() === 'syncAnalyticsInbox')) {
    ScriptApp.newTrigger('syncAnalyticsInbox').timeBased().everyHours(1).create();
  }
}

if (typeof module !== 'undefined') module.exports = {classifyEmail, literal, textParts};
