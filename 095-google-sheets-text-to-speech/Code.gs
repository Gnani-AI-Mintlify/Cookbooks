/**
 * Google Sheets text to speech with Gnani Timbre 3.
 *
 * Each row with something in its "Text" column becomes an MP3 in your Google Drive, with a link
 * beside the row. Everything starts from the "Gnani voice" menu. Nothing runs when you edit a cell.
 *
 * Never type your API key into this file or into the sheet. Use the menu: Gnani voice > Save my Gnani key.
 */

// ---------------------------------------------------------------------------
// Settings you can change
// ---------------------------------------------------------------------------

const SETTINGS = {
  language: 'auto',        // for rows with nothing under Language. 'auto' picks it from the script the text is written in
  voice: 'Riyaa',          // for rows with nothing under Voice
  speed: 1.0,              // 0.8, 1.0 or 1.2
  charactersPerRun: 20000, // one run never sends more than this
  charactersPerRow: 6000,  // a longer row is skipped, with a note to split it
  folderName: 'Sheet audio' // the name of the sheet is added after it
};

// ---------------------------------------------------------------------------
// What Timbre 3 and Google allow
// ---------------------------------------------------------------------------

const API_URL = 'https://api.vachana.ai/api/v1/tts/inference';
const MODEL = 'timbre-v3.0';
const AUDIO = {container: 'mp3', sample_rate: 24000, bitrate: '64k'}; // small files that play on any phone
const CHARACTERS_PER_REQUEST = 2048; // Timbre's limit, tags included
const TRIES = 3;                     // one request, plus 2 more after a temporary error
const REQUEST_GAP_MS = 1100;         // Timbre takes 1 request a second
const ANSWER_SECONDS = 90;           // the longest wait for one answer
const SMALLEST_MP3 = 200;            // bytes. Anything smaller holds no sound
const RUN_MS = 5 * 60 * 1000;        // Google ends a script after 6 minutes, so stop tidily before that
const VOICES = ['Avinash', 'Shivani', 'Lakshmi', 'Kalpana', 'Shubham', 'Prakash', 'Devansh', 'Yashraj', 'Chetana',
  'Vasudha', 'Harshad', 'Riyaa', 'Tarika'];
const TAGS = ['giggle', 'laugh', 'sigh', 'exhales', 'sniffles', 'yawns', 'coughs', 'clears throat', 'whispers',
  'shouting', 'excited', 'slow', 'pauses'];
const LANGUAGES = {
  'auto': 'auto', 'hindi': 'hi-IN', 'english': 'en-IN', 'tamil': 'ta-IN', 'telugu': 'te-IN', 'kannada': 'kn-IN',
  'malayalam': 'ml-IN', 'marathi': 'mr-IN', 'punjabi': 'pa-IN', 'bengali': 'bn-IN', 'gujarati': 'gu-IN'
};

const INPUT_COLUMNS = ['Text', 'Language', 'Voice'];                    // read, never written. Only Text is needed
const OUTPUT_COLUMNS = ['Voice status', 'Audio link', 'Audio ID'];      // written. Added to the sheet if missing
const KEY_NAME = 'GNANI_API_KEY';

// ---------------------------------------------------------------------------
// The menu
// ---------------------------------------------------------------------------

function onOpen() {
  SpreadsheetApp.getUi().createMenu('Gnani voice')
    .addItem('Count characters (sends nothing)', 'countCharacters')
    .addItem('Make audio for new and changed rows', 'makeAudio')
    .addSeparator()
    .addItem('Save my Gnani key', 'askForKey')
    .addItem('Remove my Gnani key', 'removeKey')
    .addToUi();
}

function countCharacters() {
  const ui = SpreadsheetApp.getUi();
  try {
    ui.alert('Count only. Nothing was sent.', describe_(plan_(readTable_(SpreadsheetApp.getActiveSheet()))), ui.ButtonSet.OK);
  } catch (err) {
    ui.alert('Gnani voice', err.message, ui.ButtonSet.OK);
  }
}

function makeAudio() {
  const ui = SpreadsheetApp.getUi();
  const book = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = SpreadsheetApp.getActiveSheet();
  try {
    const key = PropertiesService.getUserProperties().getProperty(KEY_NAME);
    if (!key) throw new Error('No key saved yet. Choose Gnani voice > Save my Gnani key first.');
    const plan = plan_(readTable_(sheet));
    if (plan.send.length) {
      const answer = ui.alert('Make audio?', describe_(plan) + '\n\nPress OK to send them to Gnani.', ui.ButtonSet.OK_CANCEL);
      if (answer !== ui.Button.OK) return;
    }
    // The lock comes after the question: Google drops locks while a dialog is open.
    const lock = LockService.getDocumentLock();
    if (!lock.tryLock(1000)) {
      throw new Error('Someone else is making audio in this sheet right now. Nothing was sent. Try again in a few minutes.');
    }
    try {
      const approved = {};
      plan.send.forEach(row => { approved[row.id] = true; });
      book.toast(run_(book, sheet, key, approved), 'Gnani voice', -1);
    } finally {
      SpreadsheetApp.flush();
      lock.releaseLock();
    }
  } catch (err) {
    ui.alert('Gnani voice', err.message, ui.ButtonSet.OK);
  }
}

// ---------------------------------------------------------------------------
// The key. It is kept in your own user properties: not in the sheet, and not in this file.
// ---------------------------------------------------------------------------

function askForKey() {
  const page = '<style>body{font:14px Arial,sans-serif}input{width:100%;box-sizing:border-box;padding:8px;margin:8px 0}</style>' +
    '<label for="k">Paste your key from app.gnani.ai. It starts with vach_</label>' +
    '<input id="k" type="password" autocomplete="off">' +
    '<button id="b">Save</button> <span id="m" role="status"></span>' +
    '<script>document.getElementById("b").onclick=function(){' +
    'var m=document.getElementById("m");m.textContent="Saving...";' +
    'google.script.run.withSuccessHandler(function(t){document.getElementById("k").value="";m.textContent=t;})' +
    '.withFailureHandler(function(e){m.textContent=e.message;}).saveKey(document.getElementById("k").value);};</script>';
  SpreadsheetApp.getUi().showModalDialog(HtmlService.createHtmlOutput(page).setWidth(420).setHeight(150), 'Save my Gnani key');
}

/** Called by the box above. It never gives the key back. */
function saveKey(typed) {
  const key = String(typed || '').trim();
  if (!/^vach_\S+$/.test(key)) throw new Error('That is not a Gnani key. It should start with vach_ and have no spaces.');
  PropertiesService.getUserProperties().setProperty(KEY_NAME, key);
  return 'Saved for you only. You can close this box.';
}

function removeKey() {
  PropertiesService.getUserProperties().deleteProperty(KEY_NAME);
  const ui = SpreadsheetApp.getUi();
  ui.alert('Gnani voice', 'Your key was removed from this sheet.', ui.ButtonSet.OK);
}

// ---------------------------------------------------------------------------
// Reading the sheet and deciding what to send. Nothing here costs anything.
// ---------------------------------------------------------------------------

function readTable_(sheet) {
  // Display values, so a formula, a price or a date is spoken the way it looks in the cell.
  const cells = sheet.getDataRange().getDisplayValues();
  const headers = cells[0].map(h => h.trim().toLowerCase());
  const columns = {};
  INPUT_COLUMNS.concat(OUTPUT_COLUMNS).forEach(name => {
    const at = headers.indexOf(name.toLowerCase());
    if (at !== headers.lastIndexOf(name.toLowerCase())) throw new Error('Two columns are called "' + name + '". Rename one of them.');
    columns[name] = at;
  });
  if (columns.Text < 0) throw new Error('No column called "Text" in row 1 of this tab. Type Text above the column you want spoken.');
  const value = (row, name) => columns[name] < 0 ? '' : row[columns[name]].trim();
  const rows = cells.slice(1).map((row, i) => {
    const language = value(row, 'Language') || SETTINGS.language;
    const item = {
      number: i + 2, // the row number people see
      text: value(row, 'Text'),
      voice: value(row, 'Voice') || SETTINGS.voice,
      language: LANGUAGES[language.toLowerCase()] ||
        Object.values(LANGUAGES).find(code => code.toLowerCase() === language.toLowerCase()) || '?' + language,
      status: value(row, 'Voice status'), link: value(row, 'Audio link'), madeId: value(row, 'Audio ID')
    };
    item.id = audioId_(item);
    return item;
  });
  return {columns: columns, width: headers.length, rows: rows};
}

/** Short code for the words and the way they are spoken. Same code, same audio, wherever the row moves to. */
function audioId_(row) {
  const parts = JSON.stringify([MODEL, AUDIO, SETTINGS.speed, row.voice, row.language, row.text]);
  const bytes = Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, parts, Utilities.Charset.UTF_8);
  // It starts with a letter, or Sheets could turn a code like 12e45678 into a number.
  return 'a' + bytes.slice(0, 10).map(b => ('0' + (b & 255).toString(16)).slice(-2)).join('');
}

/** Why a row can't be sent, or '' if it can. */
function problem_(row) {
  if (/^#(REF!|N\/A|VALUE!|NAME\?|DIV\/0!|NUM!|NULL!|ERROR!)$/.test(row.text) || row.text === 'Loading...') {
    return 'the formula shows ' + row.text;
  }
  if (row.language[0] === '?') return 'unknown language "' + row.language.slice(1) + '"';
  if (VOICES.indexOf(row.voice) < 0) return 'unknown voice "' + row.voice + '"';
  // A tag has a letter right after the <, so "5 < 10" is ordinary text.
  const badTag = (row.text.match(/<[A-Za-z][^<>\n]*>/g) || []).find(tag => TAGS.indexOf(tag.slice(1, -1)) < 0);
  if (badTag) return 'unknown tag ' + badTag;
  if (!/[\p{L}\p{N}]/u.test(row.text.replace(/<[A-Za-z][^<>\n]*>/g, ''))) return 'nothing to say in "' + row.text.slice(0, 20) + '"';
  if (row.text.length > SETTINGS.charactersPerRow) {
    return 'too long, ' + row.text.length + ' characters. Split it into rows of up to ' + SETTINGS.charactersPerRow;
  }
  return '';
}

/** Sorts the rows into: send, copy (same words already have audio), skip, later (over the run's limit), done, empty. */
function plan_(table) {
  const plan = {send: [], copy: [], skip: [], later: [], done: [], empty: [], characters: 0};
  const links = {}; // audio this sheet already has, by its ID
  table.rows.forEach(row => { if (row.madeId && row.link) links[row.madeId] = row.link; });
  const sending = {};
  table.rows.forEach(row => {
    if (!row.text) return plan.empty.push(row);
    row.problem = problem_(row);
    if (row.problem) return plan.skip.push(row);
    if (row.madeId === row.id && row.link) return plan.done.push(row);
    if (links[row.id] || sending[row.id]) return plan.copy.push(row);
    if (plan.characters + row.text.length > SETTINGS.charactersPerRun) return plan.later.push(row);
    sending[row.id] = true;
    plan.characters += row.text.length;
    plan.send.push(row);
  });
  plan.links = links;
  return plan;
}

function describe_(plan) {
  const lines = [plan.send.length + ' row(s) to send, ' + plan.characters + ' characters.'];
  if (plan.done.length) lines.push(plan.done.length + ' row(s) already have audio.');
  if (plan.copy.length) lines.push(plan.copy.length + ' row(s) repeat the words of another row and will share its audio.');
  if (plan.later.length) {
    lines.push(plan.later.length + ' row(s) wait for the next run, to stay under ' + SETTINGS.charactersPerRun + ' characters.');
  }
  plan.skip.slice(0, 5).forEach(row => lines.push('Row ' + row.number + ' will be skipped: ' + row.problem + '.'));
  if (plan.skip.length > 5) lines.push('...and ' + (plan.skip.length - 5) + ' more to skip.');
  return lines.join('\n');
}

// ---------------------------------------------------------------------------
// Making the audio
// ---------------------------------------------------------------------------

/** Sends the approved rows one by one, and saves each link before starting the next. Returns the closing message. */
function run_(book, sheet, key, approved) {
  const started = Date.now();
  addColumns_(sheet);
  const table = readTable_(sheet); // read again: the sheet may have changed while the question was open
  const plan = plan_(table);
  const queue = plan.send.filter(row => approved[row.id]);
  const folder = queue.length ? folder_(book) : ''; // before the first request, so a Drive problem costs nothing

  plan.empty.forEach(row => { row.status = ''; });
  plan.skip.forEach(row => { row.status = 'Skipped: ' + row.problem; });
  plan.send.concat(plan.later, plan.copy).forEach(row => { row.status = 'Waiting'; });
  if (table.rows.length) {
    sheet.getRange(2, table.columns['Voice status'] + 1, table.rows.length, 1).setValues(table.rows.map(row => [row.status]));
  }
  // Audio of a row that was emptied, or can't be spoken any more, no longer matches the row.
  // A formula can show an error for a moment, so its audio stays until the words really change.
  plan.empty.concat(plan.skip).filter(row => row.madeId && !/^the formula shows/.test(row.problem)).forEach(row => {
    write_(sheet, table, row.number, {'Audio link': '', 'Audio ID': ''});
    retire_(book, row.link);
  });
  plan.copy.filter(row => plan.links[row.id]).forEach(row => finish_(book, sheet, table, row, plan.links[row.id], 'Done, shares audio'));
  SpreadsheetApp.flush();

  const failed = [];
  let made = 0, sent = 0, failuresInARow = 0, stop = '';
  for (const row of queue) {
    if (Date.now() - started + timeNeeded_(row.text) > RUN_MS) {
      stop = 'Stopped before Google\'s 6-minute limit.';
      break;
    }
    if (!place_(sheet, table, row)) continue; // edited or deleted since. The next run picks it up
    write_(sheet, table, row.number, {'Voice status': 'Making audio...'});
    SpreadsheetApp.flush();
    let link = '';
    try {
      const audio = speak_(row, key);
      sent += row.text.length;
      link = save_(audio, row, folder);
    } catch (err) {
      failed.push(row);
      failuresInARow += 1;
      if (place_(sheet, table, row)) write_(sheet, table, row.number, {'Voice status': 'Failed: ' + err.message});
      if (err.stop || failuresInARow === 3) {
        stop = 'Stopped: ' + err.message;
        break;
      }
      continue;
    }
    failuresInARow = 0;
    made += 1;
    // Someone may have sorted the sheet or edited this row while Timbre was speaking, so find the row again.
    const sameWords = plan.copy.filter(other => other.id === row.id);
    let used = false;
    [row].concat(sameWords).forEach(target => {
      if (!place_(sheet, table, target)) return;
      finish_(book, sheet, table, target, link, target === row ? 'Done, ' + row.text.length + ' characters' : 'Done, shares audio');
      used = true;
    });
    if (!used) retire_(book, link);
    SpreadsheetApp.flush();
  }

  const left = plan_(readTable_(sheet)).send.length;
  return [stop, queue.length ? 'Made ' + made + ' audio file(s), ' + sent + ' characters.' : 'Nothing was sent: no new or changed rows.',
    plan.skip.length ? plan.skip.length + ' row(s) skipped. See Voice status.' : '',
    failed.length ? failed.length + ' row(s) failed. See Voice status.' : '',
    left ? left + ' row(s) still to do: choose Make audio again.' : ''].filter(Boolean).join(' ');
}

/** Milliseconds a row could take, on the safe side. */
function timeNeeded_(text) {
  return 10000 + text.length * 20;
}

/** Asks Timbre for one row and returns the MP3. Text over one request's limit is sent in parts and joined. */
function speak_(row, key) {
  let bytes = [];
  split_(row.text, CHARACTERS_PER_REQUEST).forEach(part => {
    const audio = request_({text: part, model: MODEL, voice: row.voice, language: row.language, speed: SETTINGS.speed,
      audio_config: AUDIO}, key);
    bytes = bytes.length ? bytes.concat(audio) : audio; // MP3 pieces with the same settings can be put end to end
  });
  return bytes;
}

function request_(body, key) {
  let problem = '';
  for (let attempt = 1; attempt <= TRIES; attempt++) {
    Utilities.sleep(attempt === 1 ? REQUEST_GAP_MS : 2000 * attempt);
    let response;
    try {
      response = UrlFetchApp.fetch(API_URL, {
        method: 'post', contentType: 'application/json', headers: {'X-API-Key-ID': key},
        payload: JSON.stringify(body), muteHttpExceptions: true, timeoutSeconds: ANSWER_SECONDS
      });
    } catch (err) { // no answer at all. Not sent again: Timbre may have done the work already
      throw new Error('could not reach Gnani. ' + String(err.message).slice(0, 150));
    }
    const code = response.getResponseCode();
    if (code === 200) {
      const audio = response.getContent();
      if (audio.length > SMALLEST_MP3) return audio;
      problem = 'Gnani sent back empty audio';
    } else if (code === 401 || code === 403) {
      const err = new Error('Gnani did not accept your key (' + code + '). Save it again from the menu.');
      err.stop = true;
      throw err;
    } else if (code === 429 || code >= 500) {
      problem = 'Gnani is busy (' + code + ')';
    } else {
      let detail = response.getContentText();
      try { detail = JSON.parse(detail).message || detail; } catch (err) { /* not JSON: show it as it is */ }
      throw new Error('Gnani returned ' + code + '. ' + String(detail).slice(0, 150));
    }
  }
  throw new Error(problem + ' on all ' + TRIES + ' tries. Make audio again in a minute.');
}

/** Cuts text into parts of up to `limit` characters: after a sentence if possible, else at a space. */
function split_(text, limit) {
  const parts = [];
  let rest = text;
  while (rest.length > limit) {
    const head = rest.slice(0, limit);
    const sentence = Math.max(...['।', '.', '!', '?', '\n'].map(mark => head.lastIndexOf(mark + (mark === '\n' ? '' : ' ')))) + 1;
    let cut = sentence > limit / 2 ? sentence : head.lastIndexOf(' ');
    if (cut <= 0) cut = limit;
    const tag = rest.lastIndexOf('<', cut - 1); // never cut inside a tag such as <clears throat>
    if (tag > 0 && rest.indexOf('>', tag) >= cut && rest.indexOf('>', tag) - tag < 20) cut = tag;
    parts.push(rest.slice(0, cut).trim());
    rest = rest.slice(cut).trim();
  }
  if (rest) parts.push(rest);
  return parts;
}

// ---------------------------------------------------------------------------
// Writing to the sheet
// ---------------------------------------------------------------------------

function addColumns_(sheet) {
  const table = readTable_(sheet);
  let next = table.width;
  OUTPUT_COLUMNS.filter(name => table.columns[name] < 0).forEach(name => {
    next += 1;
    if (next > sheet.getMaxColumns()) sheet.insertColumnAfter(sheet.getMaxColumns());
    sheet.getRange(1, next).setValue(name);
  });
}

/** Finds where the row is now, by its words. Updates row.number. False if it is gone or was edited. */
function place_(sheet, table, row) {
  const now = readTable_(sheet);
  table.columns = now.columns;
  const matches = now.rows.filter(other => other.id === row.id && !(other.madeId === row.id && other.link));
  const found = matches.find(other => other.number === row.number) || matches[0];
  if (!found) return false;
  row.number = found.number;
  row.link = found.link;
  row.madeId = found.madeId;
  return true;
}

function write_(sheet, table, number, values) {
  Object.keys(values).forEach(name => sheet.getRange(number, table.columns[name] + 1).setValue(values[name]));
}

/** Writes the link and the ID, then puts the row's earlier audio in the bin. */
function finish_(book, sheet, table, row, link, status) {
  const before = row.madeId ? row.link : '';
  write_(sheet, table, row.number, {'Audio link': link, 'Audio ID': row.id, 'Voice status': status});
  if (before && before !== link) retire_(book, before);
}

// ---------------------------------------------------------------------------
// Google Drive. With the drive.file permission, this script can only touch files it made itself.
// ---------------------------------------------------------------------------

/** This user's folder for this sheet. Made once, then remembered. */
function folder_(book) {
  const store = PropertiesService.getUserProperties();
  const known = store.getProperty('FOLDER_ID');
  if (known) {
    try {
      if (!Drive.Files.get(known, {fields: 'id,trashed'}).trashed) return known;
    } catch (err) { /* deleted for good: make a new one */ }
  }
  const made = Drive.Files.create({name: SETTINGS.folderName + ' - ' + book.getName(), mimeType: 'application/vnd.google-apps.folder'});
  store.setProperty('FOLDER_ID', made.id);
  return made.id;
}

function save_(bytes, row, folder) {
  const words = row.text.replace(/<[^>]*>/g, ' ').replace(/[\\/:*?"<>|\s]+/g, ' ').trim().slice(0, 40).trim();
  const name = words + ' ' + row.id.slice(0, 7) + '.mp3';
  try {
    const file = Drive.Files.create({name: name, parents: [folder]}, Utilities.newBlob(bytes, 'audio/mpeg', name), {fields: 'id'});
    return 'https://drive.google.com/file/d/' + file.id + '/view';
  } catch (err) {
    const problem = new Error('Google Drive could not save the audio. ' + String(err.message).slice(0, 150));
    problem.stop = true; // the next row would be paid for and lost too
    throw problem;
  }
}

/** Moves an audio file to the Drive bin, unless a cell in any tab still links to it. */
function retire_(book, link) {
  const id = (String(link).match(/\/d\/([\w-]+)/) || [])[1];
  if (!id) return;
  const used = book.getSheets().some(tab => tab.getDataRange().getDisplayValues().some(row => row.some(cell => cell.indexOf(id) >= 0)));
  if (used) return;
  try {
    Drive.Files.update({trashed: true}, id);
  } catch (err) { /* made by someone else, or already gone: leave it */ }
}
