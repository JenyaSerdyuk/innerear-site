/** @OnlyCurrentDoc */
// Anonymous step counter of the click-test page. A separate script bound to its own Google Sheet: it does not touch orders.
// Keeps no names, contacts, addresses or cookies: only the step, the time, the ad labels and a random number that lives until the page is closed.
// Run setup() once, then deploy as a web app (execute as me, access: anyone).
var STEPS = ['view', 'scroll', 'price', 'buy', 'pay', 'queue'];
var NAMES = { view: 'Opened the page', scroll: 'Scrolled on', price: 'Saw the price', buy: 'Pressed Buy now', pay: 'Pressed Pay', queue: 'Left an email' };
var LOG = 'Clicks', SUM = 'Summary', PER_MINUTE = 600;

/* A clean row without the time, or null. A text that starts like a formula is kept as a text. */
function row(p) {
  if (!p || !/^[a-z0-9]{16}$/.test(p.v || '') || STEPS.indexOf(p.s) < 0) return null;
  var t = function (x) { x = String(x || '').replace(/[\u0000-\u001f]/g, ' ').trim().slice(0, 100); return /^[=+\-@']/.test(x) ? "'" + x : x; };
  return [p.v, p.s, t(p.source) || 'no label', t(p.campaign) || 'no label', t(p.content) || 'no label', p.d === 'phone' ? 'phone' : 'computer', t(p.page)];
}
function doPost(e) {
  try {
    var r = row(e && e.parameter); if (!r) return say('no');
    var c = CacheService.getScriptCache(), k = 'm' + Math.floor(Date.now() / 60000), n = Number(c.get(k) || 0) + 1; c.put(k, String(n), 120);
    if (n > PER_MINUTE) return say('busy');
    var now = new Date();
    /* one at a time: without the lock rows written at the same moment replace each other (7 of 25 were left) */
    var lock = LockService.getScriptLock(); lock.waitLock(25000);
    try {
      SpreadsheetApp.getActiveSpreadsheet().getSheetByName(LOG).appendRow([now, Utilities.formatDate(now, 'America/New_York', 'yyyy-MM-dd EEE')].concat(r)); SpreadsheetApp.flush();
    } finally { lock.releaseLock(); }
    return say('ok');
  } catch (err) { return say('no'); }
}
function doGet() { return say('Inner Ear counter'); }
function say(t) { return ContentService.createTextOutput(t); }

function setup() {
  var b = SpreadsheetApp.getActiveSpreadsheet(), l = b.getSheetByName(LOG) || b.insertSheet(LOG), s = b.getSheetByName(SUM) || b.insertSheet(SUM, 0);
  b.setSpreadsheetLocale('en_US'); /* in a Russian table the formulas below are not read: it wants ; between the arguments */
  b.rename('Inner Ear clicks'); b.getSheets().forEach(function (x) { if (x.getName() !== LOG && x.getName() !== SUM && !x.getLastRow()) b.deleteSheet(x); });
  if (!l.getLastRow()) { l.appendRow(['Time', 'Day (New York)', 'Visit', 'Step', 'Source', 'Campaign', 'Ad', 'Device', 'Page']); l.setFrozenRows(1); l.getRange('B:I').setNumberFormat('@'); }
  s.clear();
  s.getRange(1, 1, 1, 3).setValues([['Step', 'Visits', '% of all visits']]);
  STEPS.forEach(function (x, i) {
    var r = i + 2; s.getRange(r, 1).setValue(NAMES[x]);
    s.getRange(r, 2).setFormula('=IFERROR(ROWS(UNIQUE(FILTER(Clicks!C2:C,Clicks!D2:D="' + x + '"))),0)'); s.getRange(r, 3).setFormula('=IFERROR(B' + r + '/B$2,0)');
  });
  table(s, 10, 'Campaign', 'F'); table(s, 46, 'Ad', 'G'); table(s, 82, 'Day (New York)', 'B'); table(s, 118, 'Device', 'H');
  s.getRange('C2:C7').setNumberFormat('0.0%'); s.getRange('H:I').setNumberFormat('0.0%');
  ['A1:C1', 'A10:I10', 'A46:I46', 'A82:I82', 'A118:I118'].forEach(function (a) { s.getRange(a).setFontWeight('bold'); });
  s.setColumnWidth(1, 220);
}
/* takes away the rows of our own checks: the source starts with TEST */
function removeTests() {
  var l = SpreadsheetApp.getActiveSpreadsheet().getSheetByName(LOG), v = l.getDataRange().getValues();
  for (var i = v.length - 1; i > 0; i--) if (/^TEST/.test(v[i][4])) l.deleteRow(i + 1);
}
/* one table: the list builds itself, every number is counted from the log */
function table(s, top, title, col) {
  s.getRange(top, 1, 1, 9).setValues([[title].concat(STEPS.map(function (x) { return NAMES[x]; }), ['Buy, %', 'Pay, %'])]);
  s.getRange(top + 1, 1).setFormula('=IFERROR(ARRAY_CONSTRAIN(SORT(UNIQUE(FILTER(Clicks!' + col + '2:' + col + ',Clicks!' + col + '2:' + col + '<>"")),1,' + (col === 'B' ? 'FALSE' : 'TRUE') + '),30,1),"")');
  var f = []; for (var r = top + 1; r <= top + 30; r++) f.push(STEPS.map(function (x) { return '=IF($A' + r + '="","",IFERROR(ROWS(UNIQUE(FILTER(Clicks!$C$2:$C,Clicks!$' + col + '$2:$' + col + '=$A' + r + ',Clicks!$D$2:$D="' + x + '"))),0))'; }).concat(['=IF($A' + r + '="","",IFERROR(E' + r + '/B' + r + ',0))', '=IF($A' + r + '="","",IFERROR(F' + r + '/B' + r + ',0))']));
  s.getRange(top + 1, 2, 30, 8).setFormulas(f);
}
if (typeof module !== 'undefined') module.exports = { row: row, STEPS: STEPS };
