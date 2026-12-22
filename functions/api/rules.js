// One set of rules for both servers. server/apps-script.gs carries a byte-for-byte copy of the block below (checked by tests/run.sh).
/* RULES-START */
var MONEY = {
  usd: { sign: '$', full: 139, dep: 69, list: 229, step: 1 },
  rub: { sign: '₽', full: 12990, dep: 6450, list: 21490, step: 10 }
};
var LANGS = ['en', 'ru', 'de', 'es', 'fr', 'it', 'pt', 'zh', 'ja', 'ko', 'hi', 'ar'];
var OPTIONAL = { ref: 16, page: 120, utm_source: 120, utm_medium: 120, utm_campaign: 120, utm_content: 120, utm_term: 120 };

function isMail(x) { return typeof x === 'string' && x.length <= 254 && /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(x); }
function isPhone(x) { return typeof x === 'string' && x.length <= 40 && /^\+?[\d\s()\-.]+$/.test(x) && /^\d{7,15}$/.test(x.replace(/\D/g, '')); }
function isText(x, max) { return typeof x === 'string' && x.trim().length > 0 && x.length <= max; }

/* The money is counted here, from the plan, the quantity, the way to pay and the language. Sums sent by a browser are never read. */
function price(plan, qty, pay, lang) {
  var m = lang === 'ru' ? MONEY.rub : MONEY.usd;
  var round = function (n) { return Math.round(n / m.step) * m.step; };
  var sum = function (unit) { return round(round(pay === 'crypto' ? unit * 0.92 : unit) * qty * [1, 0.9, 0.8][qty - 1]); };
  var now = sum(m[plan]), total = plan === 'dep' ? sum(m.list) : now;
  return { currency: m.sign, total: total, now: now, rest: total - now };
}

/* Returns a clean request, or null when anything in it is wrong. */
function clean(p) {
  if (!p || typeof p !== 'object' || Array.isArray(p) || p.website) return null;
  if (LANGS.indexOf(p.lang) < 0) return null;
  var o = { type: p.type, lang: p.lang }, k;
  for (k in OPTIONAL) {
    if (p[k] === undefined || p[k] === '') continue;
    if (typeof p[k] !== 'string' || p[k].length > OPTIONAL[k]) return null;
    o[k] = p[k];
  }
  if (p.type === 'reservation') {
    var qty = typeof p.qty === 'string' && /^[1-3]$/.test(p.qty) ? Number(p.qty) : p.qty;
    if (!(isMail(p.contact) || isPhone(p.contact)) || [1, 2, 3].indexOf(qty) < 0) return null;
    if (['full', 'dep'].indexOf(p.plan) < 0 || ['card', 'crypto'].indexOf(p.pay) < 0) return null;
    if (p.variant !== undefined && ['a', 'b'].indexOf(p.variant) < 0) return null;
    o.contact = p.contact.trim(); o.plan = p.plan; o.qty = qty; o.pay = p.pay; o.variant = p.variant || 'main';
    var m = price(p.plan, qty, p.pay, p.lang);
    o.currency = m.currency; o.total = m.total; o.now = m.now; o.rest = m.rest;
    return o;
  }
  if (p.type === 'contact') {
    if (!isMail(p.email) || !isText(p.message, 4000)) return null;
    if (p.whatsapp !== undefined && p.whatsapp !== '' && !isText(p.whatsapp, 60)) return null;
    o.email = p.email.trim(); o.whatsapp = (p.whatsapp || '').trim(); o.message = p.message.trim();
    return o;
  }
  if (p.type === 'partner') {
    if (!isMail(p.email) || typeof p.code !== 'string' || !/^[a-z0-9]{4,16}$/.test(p.code)) return null;
    o.email = p.email.trim(); o.code = p.code;
    return o;
  }
  return null; /* a cart ("order") does not exist on this site: one product, 1 to 3 pieces */
}
/* What makes two requests the same one, whatever number, page or letter case they came with. The servers keep one such request a day. */
function twin(o) {
  var who = function (x) { x = String(x).trim(); return x.indexOf('@') < 0 ? x.replace(/\D/g, '').replace(/^00/, '') : x.toLowerCase(); };
  if (o.type === 'reservation') return ['r', who(o.contact), o.plan, o.qty, o.pay, o.currency].join('|');
  if (o.type === 'contact') return ['c', who(o.email), String(o.message).trim().replace(/\s+/g, ' ')].join('|');
  return ['p', who(o.email), o.code].join('|');
}
/* RULES-END */
export { price, clean, twin };
