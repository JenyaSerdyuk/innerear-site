// WEB-01, WEB-02 (server half), WEB-03, IE-03. Test data only, everything in memory.
import assert from 'node:assert/strict';import {readFileSync} from 'node:fs';
import {onRequestPost} from '../functions/api/requests.js';import {price} from '../functions/api/rules.js';import {d1,gas} from './local-server.mjs';
const site='https://preview.test',uuid=()=>crypto.randomUUID(),logs=[];for(const k of ['log','warn','error','info']){const o=console[k];console[k]=(...a)=>{logs.push(a.join(' '));o(...a)}}
const R={type:'reservation',contact:'test@example.org',plan:'full',qty:1,pay:'card',lang:'en'};
const D=d1(),send=async(body,{id=uuid(),origin=site,ct='application/json',env={LEADS:D.LEADS}}={})=>{const r=await onRequestPost({request:new Request(site+'/api/requests',{method:'POST',headers:{origin,'content-type':ct,'idempotency-key':id},body:typeof body==='string'?body:JSON.stringify(body)}),env});return{status:r.status,...await r.json()}};
let n=0;const is=async(name,p,want)=>{const r=await p;assert.equal(r.status??r.error??200,want,name+': '+JSON.stringify(r));n++;return r};
// WEB-03: every refusal, and nothing written
await is('foreign origin',send(R,{origin:'https://other.example'}),403);
await is('text/plain',send(R,{ct:'text/plain'}),415);
await is('over 32768 bytes',send({...R,page:'x'.repeat(33000)}),413);
await is('limiter',send(R,{env:{LEADS:D.LEADS,LIMITER:{limit:async()=>({success:false})}}}),429);
await is('no database',send(R,{env:{}}),503);
await is('database throws',send(R,{env:{LEADS:{prepare(){throw Error('down test@example.org')}}}}),503);
await is('bad number',send(R,{id:'1'}),400);await is('not JSON',send('{'),400);
// WEB-01: bad requests on both servers
const bad=[null,[],'"x"',{...R,type:'order',email:'test@example.org',order:{name:'T',items:[{product:'inner-ear',qty:1}]}},{...R,qty:0},{...R,qty:4},{...R,qty:1.5},{...R,qty:999999},{...R,qty:null},{...R,qty:''},{...R,plan:'free'},{...R,pay:'cash'},{...R,contact:''},{...R,contact:'--------'},{...R,contact:{a:1}},{...R,variant:'z'},{...R,lang:'xx'},{...R,website:'spam'},{...R,ref:'x'.repeat(99)},{type:'contact',lang:'en',email:'a@b.co',message:' '},{type:'contact',lang:'en',email:'nope',message:'hi'},{type:'partner',lang:'en',email:'a@b.co',code:'<b>'}];
for(const b of bad)await is('refuse '+JSON.stringify(b),send(b),422);
assert.equal(D.count(),0,'refused requests must not be written');
const G=gas(),form=(o,id=uuid())=>new URLSearchParams({...o,id}).toString();
for(const b of bad.filter(b=>b&&typeof b==='object'&&!Array.isArray(b)))await is('sheet refuses '+JSON.stringify(b),G.post(form(b)),422);
await is('sheet, bad number',G.post(form(R,'7')),400);assert.equal(Object.keys(G.tabs).length,0);
// WEB-02: one number, one row
const id=uuid(),a=await is('saved',send(R,{id}),200);assert.deepEqual([a.saved,a.id],[true,id]);
await is('same again',send(R,{id}),200);await is('same number, other body',send({...R,qty:2},{id}),409);assert.equal(D.count(),1);
for(const x of [R,{...R,contact:'0049 151 0000000'.replace(/ /g,'')},{...R,contact:'+1 555 000 1234'},{type:'contact',lang:'ar',email:'test@example.org',message:'=HYPERLINK("x")'},{type:'partner',lang:'en',email:'test@example.org',code:'abc1234'}]){const i=uuid(),b=form(x,i),tab={reservation:'Preorders',contact:'Messages',partner:'Partners'}[x.type],was=G.rows(tab);
 for(const _ of [1,2]){const r=await is('sheet saves '+x.type,G.post(b),200);assert.deepEqual([r.saved,r.id],[true,i])}assert.equal(G.rows(tab),was+1);
 await is('sheet, other body',G.post(form({...x,utm_source:'z'},i)),409);assert.equal(G.rows(tab),was+1)}
assert.equal(G.opened.locks,0);const flat=JSON.stringify(G.tabs);assert(!flat.includes('[object')&&!flat.includes('#FORMULA')&&flat.includes('00491510000000'),flat);
// IE-03: the money is counted on the server; sums from a browser are ignored
assert.deepEqual(price('full',1,'card','en'),{currency:'$',total:139,now:139,rest:0});assert.deepEqual(price('dep',1,'card','en'),{currency:'$',total:229,now:69,rest:160});
assert.deepEqual(price('dep',1,'card','ru'),{currency:'₽',total:21490,now:6450,rest:15040});
const c=uuid();await is('cheat',send({...R,total:1,now:1,rest:0},{id:c}),200);const row=JSON.parse(D.db.prepare('select payload from requests where id=?').get(c).payload);assert.deepEqual([row.total,row.now,row.rest],[139,139,0]);
// both servers carry the same rules
const cut=f=>{const s=readFileSync(new URL('../'+f,import.meta.url),'utf8');return s.slice(s.indexOf('/* RULES-START */'),s.indexOf('/* RULES-END */'))};assert.equal(cut('functions/api/rules.js'),cut('server/apps-script.gs'));
assert(!logs.some(l=>/@|\d{7}/.test(l)),'contacts in the log');
console.log('PASS server',n,'cases');
