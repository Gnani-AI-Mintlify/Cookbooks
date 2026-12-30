// A pretend Google Sheets and Google Drive, just big enough to run Code.gs unchanged outside Google.
// speak_sheet.py loads this file first, then Code.gs. host(name, json) calls back into Python.

const call = (name, ...args) => {
  const answer = JSON.parse(host(name, JSON.stringify(args)));
  if (answer.error !== undefined) throw new Error(answer.error);
  return answer.value;
};
const world = {
  tabs: [], active: 0, files: {}, trashed: [], toasts: [], dialogs: [], menu: [], properties: {},
  lockedByOther: false, locked: false, stopped: false, before: {}
};

// Google can end a script at any moment. After that, no service answers and nothing more is written.
function service(name) {
  if (world.stopped) throw new Error('script ended');
  if (call('outOfTime')) { world.stopped = true; throw new Error('Exceeded maximum execution time'); }
  if (world.before[name]) world.before[name]();
}

const pretendSheet = tab => ({
  getMaxColumns: () => tab.maxColumns,
  insertColumnAfter: () => { tab.maxColumns += 1; },
  getDataRange: () => ({
    getDisplayValues: () => {
      service('read');
      const width = Math.max(1, ...tab.cells.map(row => row.length));
      const rows = tab.cells.map(row => Array.from({length: width}, (_, i) => row[i] === undefined ? '' : row[i]));
      return rows.length ? rows : [['']];
    }
  }),
  getRange: (row, column, height = 1, width = 1) => {
    if (column < 1 || row < 1 || column + width - 1 > tab.maxColumns) throw new Error('The coordinates of the range are outside the dimensions of the sheet.');
    const put = (r, c, value) => {
      service('write');
      let shown = String(value);
      if (shown[0] === '=') shown = '#ERROR!';                                         // Sheets reads this as a formula
      else if (/^\d+(\.\d+)?e\d+$/i.test(shown)) shown = Number(shown).toExponential(); // and this as a number
      while (tab.cells.length < r) tab.cells.push([]);
      while (tab.cells[r - 1].length < c) tab.cells[r - 1].push('');
      tab.cells[r - 1][c - 1] = shown;
    };
    return {
      setValue: value => put(row, column, value),
      setValues: values => {
        if (values.length !== height || values.some(v => v.length !== width)) throw new Error('The number of rows or columns in the data does not match the range.');
        values.forEach((line, i) => line.forEach((value, j) => put(row + i, column + j, value)));
      }
    };
  }
});

const pretendBook = {
  getName: () => call('bookName'),
  getSheets: () => world.tabs.map(pretendSheet),
  toast: message => { service('toast'); world.toasts.push(message); call('say', message); }
};

const pretendUi = {
  Button: {OK: 'OK', CANCEL: 'CANCEL'}, ButtonSet: {OK: 'OK', OK_CANCEL: 'OK_CANCEL'},
  createMenu: () => {
    const menu = {addItem: (label, fn) => { world.menu.push([label, fn]); return menu; }, addSeparator: () => menu, addToUi: () => {}};
    return menu;
  },
  alert: (title, message, buttons) => {
    service('alert');
    world.locked = false; // Google drops locks while a dialog is open
    world.dialogs.push(title + '\n' + message);
    return call('dialog', title, message, buttons);
  },
  showModalDialog: page => { world.page = page.html; }
};

const SpreadsheetApp = {
  getUi: () => pretendUi, getActiveSpreadsheet: () => pretendBook,
  getActiveSheet: () => pretendSheet(world.tabs[world.active]),
  flush: () => { service('flush'); call('saveSheet', world.tabs[world.active].cells); }
};
const LockService = {
  getDocumentLock: () => ({
    tryLock: () => { service('lock'); if (world.lockedByOther) return false; world.locked = true; return true; },
    releaseLock: () => { world.locked = false; }
  })
};
const PropertiesService = {
  getUserProperties: () => ({
    getProperty: name => name in world.properties ? world.properties[name] : null,
    setProperty: (name, value) => { world.properties[name] = String(value); },
    deleteProperty: name => { delete world.properties[name]; }
  })
};
const HtmlService = {
  createHtmlOutput: html => { const page = {html, setWidth: () => page, setHeight: () => page}; return page; }
};
const Utilities = {
  DigestAlgorithm: {SHA_256: 'SHA_256'}, Charset: {UTF_8: 'UTF_8'},
  computeDigest: (_, text) => call('digest', text),
  sleep: ms => { service('sleep'); call('sleep', ms); },
  newBlob: (bytes, type, name) => ({bytes, type, name})
};
const UrlFetchApp = {
  fetch: (url, options) => {
    service('fetch');
    if (!world.locked) throw new Error('Test problem: a request was sent without the lock.');
    const answer = call('fetch', url, options.headers, options.payload, options.timeoutSeconds);
    service('fetched');
    return {getResponseCode: () => answer.code, getContent: () => answer.bytes, getContentText: () => answer.text};
  }
};
const Drive = {
  Files: {
    // Like the real drive.file permission: files this script didn't make can't be seen or changed.
    own: id => { if (!world.files[id]) throw new Error('File not found: ' + id); return world.files[id]; },
    get: id => { service('drive'); return Drive.Files.own(id); },
    create: (details, blob) => {
      service('drive');
      const id = call('driveSave', details.name, blob ? blob.bytes : null);
      world.files[id] = {id, name: details.name, trashed: false};
      return {id};
    },
    update: (changes, id) => {
      service('drive');
      Object.assign(Drive.Files.own(id), changes);
      if (changes.trashed) { world.trashed.push(id); call('driveTrash', id); }
    }
  }
};
Date.now = () => call('now');
