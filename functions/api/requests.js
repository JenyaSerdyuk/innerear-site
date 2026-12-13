// Cloudflare Pages Function. Bind LEADS to a dedicated D1 database per site.
// A receipt acknowledges storage only. Never fulfill or charge based on posted totals.
const reply=(status,data={saved:false})=>Response.json(data,{status,headers:{'Cache-Control':'no-store'}});
const mail=x=>typeof x==='string'&&x.length<=254&&/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(x);
function valid(p){
 if(!p||typeof p!=='object'||p.website)return false;
 if(p.type==='contact')return mail(p.email)&&typeof p.message==='string'&&!!p.message.trim();
 if(p.type==='order')return mail(p.email)&&typeof p.order?.name==='string'&&!!p.order.name.trim()&&Array.isArray(p.order.items)&&p.order.items.length>0&&p.order.items.every(l=>typeof l.product==='string'&&Number.isSafeInteger(l.qty)&&l.qty>0);
 if(p.type!=='reservation')return false;
 if('contact' in p)return (mail(p.contact)||(typeof p.contact==='string'&&/^\+?[\d ()-]+$/.test(p.contact)&&/^\d{7,15}$/.test(p.contact.replace(/\D/g,''))))&&[1,2,3].includes(p.qty);
 return mail(p.email);
}
export async function onRequestPost({request,env,waitUntil}){
 if(new URL(request.url).origin!==request.headers.get('Origin'))return reply(403);
 if(request.headers.get('content-type')?.split(';')[0]!=='application/json')return reply(415);
 const id=request.headers.get('idempotency-key');
 if(!id||!/^([0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12})$/i.test(id))return reply(400);
 if(!env.LEADS)return reply(503);
 try{
  if(env.LIMITER&&!(await env.LIMITER.limit({key:request.headers.get('CF-Connecting-IP')||'unknown'})).success)return reply(429);
  const bytes=await request.arrayBuffer();
  if(bytes.byteLength>32768)return reply(413);
  const raw=new TextDecoder().decode(bytes);
  let p;
  try{p=JSON.parse(raw)}catch{return reply(400)}
  if(!valid(p))return reply(422);
  const result=await env.LEADS.prepare('INSERT INTO requests(id,kind,payload) VALUES(?,?,?) ON CONFLICT(id) DO NOTHING').bind(id,p.type,raw).run();
  if(!result.success)return reply(503);
  if(!result.meta.changes){
    const existing=await env.LEADS.prepare('SELECT payload FROM requests WHERE id=?').bind(id).first();
    if(!existing)return reply(503);
    if(existing.payload!==raw)return reply(409);
  }else if(env.FORWARD_URL){
    // Optional legacy mirror, explicitly separate from durable receipt.
    waitUntil(mirror(env,id,p).catch(()=>console.warn('mirror not confirmed',id)));
  }
  return reply(200,{saved:true,id});
 }catch{return reply(503)}
}
async function mirror(env,id,p){
 const target=new URL(env.FORWARD_URL);
 if(target.protocol!=='https:')return;
 const row={...p,id,at:new Date().toISOString()};
 const form=target.hostname==='script.google.com';
 const r=await fetch(target,{method:'POST',body:form?new URLSearchParams(row):JSON.stringify(row),signal:AbortSignal.timeout(9000)});
 if(r.ok)await env.LEADS.prepare("UPDATE requests SET mirror_http_ok=1 WHERE id=?").bind(id).run();
}
