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
// Duplicates: the same request with a new number, from another page, in another letter case or five at once is still one row a day
{const d=d1(),to={env:{LEADS:d.LEADS}},s=(o,x={})=>send(o,{...to,...x}),g=gas(),f=o=>g.post(form(o)),tel={...R,contact:'+1 555 000 1234'};
 assert.equal((await is('first',s(R),200)).repeat,undefined);
 for(const o of [R,{...R,contact:' Test@Example.org '.trim()},{...R,lang:'de',page:'/de/',utm_source:'ig',ref:'abcd'},{...R,variant:'b'}])assert.equal((await is('repeat',s(o),200)).repeat,true);
 assert.equal(d.count(),1);await Promise.all([1,2,3,4,5].map(()=>is('at once',s(tel),200)));assert.equal(d.count(),2);assert.equal((await is('same phone, other spelling',s({...R,contact:'001 (555) 000-1234'}),200)).repeat,true);assert.equal(d.count(),2);
 // a changed order is a new order; so are another person and another day
 for(const o of [{...R,qty:2},{...R,plan:'dep'},{...R,pay:'crypto'},{...R,lang:'ru'},{...R,contact:'other@example.org'}])assert.equal((await is('other order',s(o),200)).repeat,undefined);assert.equal(d.count(),7);
 d.db.exec("UPDATE requests SET created_at=datetime('now','-25 hours')");assert.equal((await is('next day',s(R),200)).repeat,undefined);assert.equal(d.count(),8);
 // the same in the sheet
 assert.equal(f(R).repeat,undefined);for(const o of [R,{...R,contact:'TEST@example.org'},{...R,lang:'de'},{...R,variant:'b'}])assert.equal((await is('sheet repeat',f(o),200)).repeat,true);assert.equal(g.rows('Preorders'),1);
 f(tel);assert.equal(f({...R,contact:'15550001234'}).repeat,true);assert.equal(g.rows('Preorders'),2);f({...R,qty:3});f({...R,lang:'ru'});assert.equal(g.rows('Preorders'),4);
 g.tabs.Preorders.slice(1).forEach(r=>r[0]=new Date(Date.now()-90000e3));assert.equal(f(R).repeat,undefined);assert.equal(g.rows('Preorders'),5);
 const m={type:'contact',lang:'en',email:'test@example.org',message:'hello  there'};f(m);assert.equal(f({...m,message:'hello there '}).repeat,true);f({...m,message:'second question'});assert.equal(g.rows('Messages'),2);
 const c={type:'partner',lang:'en',email:'test@example.org',code:'abcd123'};f(c);assert.equal(f(c).repeat,true);assert.equal(g.rows('Partners'),1);assert.equal(g.opened.locks,0)}
// a flood stops at 60 a minute
{const g=gas();let n=0;for(let i=0;i<70;i++)if(g.post(form({...R,contact:`t${i}@example.org`})).saved)n++;assert(n>=60&&n<70,'flood '+n);assert.equal(g.rows('Preorders'),n);assert.equal(g.opened.locks,0)}
// Time Keeper goes to its own tabs of the same sheet; Inner Ear tabs stay untouched; a letter is sent once per new row and its failure changes nothing
{const g=gas(),tk=(b,id=uuid(),x={})=>g.post(new URLSearchParams({site:'tk',body:typeof b==='string'?b:JSON.stringify(b),id,...x}).toString()),O={type:'order',email:'Test@Example.org',lang:'en',order:{name:'Test',items:[{product:'Watch',version:'watch2',qty:2},{product:'Keychain',version:'',qty:1}],gift:true,comment:'=1+1',country:'US',chat:''}},S={type:'reservation',email:'test@example.org',format:'Painting',start:1790000000000,lang:'de'},o=(x)=>({...O,order:{...O.order,...x}});
 for(const b of [null,[],'{','x',{...O,email:'no'},{...O,type:'x'},{...O,website:'s'},o({name:' '}),o({items:[]}),o({items:[{product:'constructor',qty:1}]}),o({items:[{product:'Watch',version:'',qty:1}]}),o({items:[{product:'Keychain',qty:0}]}),o({items:[{product:'Keychain',qty:11}]}),o({items:[{product:'Keychain',qty:'1'}]}),o({items:[{product:'Keychain',qty:1},{product:'Keychain',version:'',qty:1}]}),o({gift:'yes'}),o({comment:'x'.repeat(501)}),{...S,start:5},{...S,format:{}}])await is('tk refuses '+JSON.stringify(b),tk(b),422);
 assert.equal(Object.keys(g.tabs).length,0);assert.equal(g.opened.mails.length,0);
 const i=uuid(),a=await is('tk order',tk(O,i),200);assert.deepEqual([a.saved,a.id,a.total],[true,i,786]);const again=await is('tk again',tk(O,i),200);assert.deepEqual([again.saved,again.total],[true,786]);await is('tk other body',tk(o({name:'Other'}),i),409);assert.equal(g.rows('TK Orders'),1);
 assert.equal((await is('tk second order on purpose',tk(O),200)).saved,true);assert.equal(g.rows('TK Orders'),2);
 const d=uuid();await is('tk draw',tk(S,d),200);await is('tk draw again',tk(S,d),200);assert.equal(g.rows('TK Draw'),1);
 g.post(form(R));assert.equal(g.rows('Preorders'),1);assert.deepEqual(Object.keys(g.tabs).sort(),['Preorders','TK Draw','TK Orders']);
 assert.deepEqual(g.opened.mails.map(m=>m[1].split(':')[0]),['Time Keeper','Time Keeper','Time Keeper','Inner Ear','Inner Ear']);assert(!JSON.stringify(g.tabs).includes('#FORMULA'));
 g.opened.mailDown=1;assert.equal(tk(O).saved,true);assert.equal(g.rows('TK Orders'),3);assert.equal(g.opened.locks,0)}
// the buyer's letter: once per new order with an email, the same number as on the screen, no letter for a phone, a repeat, a message or Time Keeper, none when the daily limit runs low
{const g=gas(),to=()=>g.opened.mails.filter(m=>m[0]!=='whytfnotinc@gmail.com'),id=uuid(),B={...R,contact:'buyer@example.org',plan:'dep',qty:2,pay:'card',lang:'en'};
 const a=g.post(form(B,id));assert.equal(a.saved,true);assert.equal(to().length,1);const [who,subj,body,opt]=to()[0];assert.equal(who,'buyer@example.org');assert(subj.endsWith(id.slice(0,8).toUpperCase()));assert(body.includes('Inner Ear × 2, 30% deposit')&&body.includes('Total: $412')&&body.includes('First payment: $124')&&body.includes('have not been charged'));assert.equal(opt.replyTo,'hello@innerear.ai');
 g.post(form(B,id));g.post(form(B));assert.equal(to().length,1);g.post(form({...B,contact:'+1 415 555 0100'}));assert.equal(to().length,1);
 g.post(form({...B,contact:'ru@example.org',lang:'ru',plan:'full'}));assert(to()[1][2].includes('Номер заказа')&&to()[1][2].includes('₽'));g.post(form({...B,contact:'de@example.org',lang:'de'}));assert(to()[2][2].includes('Order number'));
 g.opened.quota=10;assert.equal(g.post(form({...B,contact:'low@example.org'})).saved,true);assert.equal(to().length,3)}
// IE-03: the money is counted on the server; sums from a browser are ignored
assert.deepEqual(price('full',1,'card','en'),{currency:'$',total:139,now:139,rest:0});assert.deepEqual(price('dep',1,'card','en'),{currency:'$',total:229,now:69,rest:160});
assert.deepEqual(price('dep',1,'card','ru'),{currency:'₽',total:21490,now:6450,rest:15040});
const c=uuid();await is('cheat',send({...R,contact:'cheat@example.org',total:1,now:1,rest:0},{id:c}),200);const row=JSON.parse(D.db.prepare('select payload from requests where id=?').get(c).payload);assert.deepEqual([row.total,row.now,row.rest],[139,139,0]);
// both servers carry the same rules
const cut=f=>{const s=readFileSync(new URL('../'+f,import.meta.url),'utf8');return s.slice(s.indexOf('/* RULES-START */'),s.indexOf('/* RULES-END */'))};assert.equal(cut('functions/api/rules.js'),cut('server/apps-script.gs'));
assert(!logs.some(l=>/@|\d{7}/.test(l)),'contacts in the log');
console.log('PASS server',n,'cases');
