// Runs the real server code of this repo on this computer: requests.js over SQLite in memory, apps-script.gs over a pretend Google Sheet.
import vm from 'node:vm';import http from 'node:http';import {readFileSync} from 'node:fs';import {DatabaseSync} from 'node:sqlite';
import {onRequestPost} from '../functions/api/requests.js';
const file=n=>readFileSync(new URL('../'+n,import.meta.url),'utf8');
export function d1(){const db=new DatabaseSync(':memory:');db.exec(file('db/requests.sql'));
 return{db,count:()=>db.prepare('select count(*) n from requests').get().n,LEADS:{prepare:sql=>({bind:(...p)=>({run:async()=>({success:true,meta:db.prepare(sql).run(...p)}),first:async()=>db.prepare(sql).get(...p)})})}}}
export function gas(){const tabs={},opened={locks:0,mails:[]};
 // like the real sheet: a leading apostrophe is swallowed, digits become numbers
 const put=v=>typeof v==='string'&&v[0]==="'"?v.slice(1):typeof v==='string'&&/^\d+$/.test(v)?Number(v):typeof v==='string'&&v[0]==='='?'#FORMULA':v;
 const sheet=n=>({getLastRow:()=>tabs[n].length,appendRow:r=>tabs[n].push(r.map(put)),getRange:(a,c,h,w)=>typeof a==='string'?{createTextFinder:t=>({matchEntireCell:()=>({findNext:()=>{const i=tabs[n].findIndex(r=>r[1]===t);return i<0?null:{getRow:()=>i+1}}})})}:{getValues:()=>tabs[n].slice(a-1,a-1+h).map(r=>r.slice(c-1,c-1+w))}});
 const book={getSheetByName:n=>tabs[n]?sheet(n):null,insertSheet:n=>{tabs[n]=[];return sheet(n)}};
 const mem={};const box={CacheService:{getScriptCache:()=>({get:k=>mem[k]??null,put:(k,v)=>{mem[k]=v}})},SpreadsheetApp:{getActiveSpreadsheet:()=>book,flush(){}},LockService:{getScriptLock:()=>({waitLock(){opened.locks++},releaseLock(){opened.locks--}})},MailApp:{getRemainingDailyQuota:()=>opened.quota??100,sendEmail:(...a)=>{if(opened.mailDown)throw Error('quota');opened.mails.push(a)}},ContentService:{MimeType:{JSON:'json'},createTextOutput:t=>({t,setMimeType(){return this}})}};
 vm.createContext(box);vm.runInContext(file('server/apps-script.gs'),box);
 return{tabs,opened,box,post:(body)=>JSON.parse(box.doPost({parameter:Object.fromEntries(new URLSearchParams(body)),postData:{contents:body}}).t),rows:n=>Math.max(0,(tabs[n]||[]).length-1)}}
if(process.argv[2]==='serve'){let g=gas(),d=d1();
 http.createServer((q,r)=>{let b=[];q.on('data',x=>b.push(x)).on('end',async()=>{b=Buffer.concat(b).toString();
  const out=(c,o)=>{r.writeHead(c,{'content-type':'application/json'});r.end(JSON.stringify(o))};
  if(q.url==='/reset'){g=gas();d=d1();return out(200,{})}
  if(q.url==='/rows')return out(200,{Preorders:g.tabs.Preorders||[],Messages:g.tabs.Messages||[],Partners:g.tabs.Partners||[],d1:d.db.prepare('select id,payload from requests').all()});
  if(q.url==='/gas')return out(200,g.post(b));
  if(q.url==='/api'){const x=await onRequestPost({request:new Request('https://site.test/api/requests',{method:'POST',headers:{origin:'https://site.test','content-type':q.headers['content-type']||'','idempotency-key':q.headers['idempotency-key']||''},body:b}),env:{LEADS:d.LEADS}});return out(x.status,await x.json())}
  out(404,{})})}).listen(Number(process.argv[3]),'127.0.0.1',()=>console.log('ready'))}
