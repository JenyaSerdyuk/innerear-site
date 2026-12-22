// Variant 1 of the server: Cloudflare Pages Function. Needs its own D1 database bound as LEADS and, better, a rate limiter bound as LIMITER.
// A receipt means "written down", never "paid". GitHub Pages cannot run this file; there the same page talks to server/apps-script.gs.
import { clean, twin } from './rules.js';

const MAX = 32768, UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;
const reply = (status, data = { saved: false }) => Response.json(data, { status, headers: { 'Cache-Control': 'no-store' } });

export async function onRequestPost({ request, env }) {
  if (new URL(request.url).origin !== request.headers.get('Origin')) return reply(403);
  if ((request.headers.get('content-type') || '').split(';')[0].trim().toLowerCase() !== 'application/json') return reply(415);
  const id = request.headers.get('idempotency-key') || '';
  if (!UUID.test(id)) return reply(400);
  if (Number(request.headers.get('content-length')) > MAX) return reply(413);
  if (!env.LEADS) return reply(503);
  try {
    if (env.LIMITER && !(await env.LIMITER.limit({ key: request.headers.get('CF-Connecting-IP') || 'unknown' })).success) return reply(429);
    const bytes = await request.arrayBuffer();
    if (bytes.byteLength > MAX) return reply(413);
    let p;
    try { p = JSON.parse(new TextDecoder().decode(bytes)); } catch { return reply(400); }
    const row = clean(p);
    if (!row) return reply(422);
    const text = JSON.stringify(row);
    const key = twin(row);
    // one statement, so two requests at the same moment cannot both get in
    const done = await env.LEADS.prepare("INSERT INTO requests(id,kind,payload,twin) SELECT ?,?,?,? WHERE NOT EXISTS(SELECT 1 FROM requests WHERE twin=? AND created_at>datetime('now','-1 day')) ON CONFLICT(id) DO NOTHING").bind(id, row.type, text, key, key).run();
    if (!done.success) return reply(503);
    if (done.meta.changes) return reply(200, { saved: true, id });
    const old = await env.LEADS.prepare('SELECT payload FROM requests WHERE id=?').bind(id).first();
    if (old) return old.payload === text ? reply(200, { saved: true, id }) : reply(409);
    // another number, but the same request is already written down today: no second row
    const same = await env.LEADS.prepare("SELECT id FROM requests WHERE twin=? AND created_at>datetime('now','-1 day')").bind(key).first();
    return same ? reply(200, { saved: true, id, repeat: true }) : reply(503);
  } catch { return reply(503); }
}
