import {onRequestPost} from '../functions/api/requests.js';
import {DatabaseSync} from 'node:sqlite';
import assert from 'node:assert/strict';
import fs from 'node:fs';
const db=new DatabaseSync(':memory:');db.exec("CREATE TABLE IF NOT EXISTS requests(\n id TEXT PRIMARY KEY, kind TEXT NOT NULL, payload TEXT NOT NULL,\n created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP, mirror_http_ok INTEGER NOT NULL DEFAULT 0\n);\nCREATE INDEX IF NOT EXISTS recent_requests ON requests(created_at DESC);\n");
const env={LEADS:{prepare:sql=>({bind:(...params)=>({run:()=>({success:true,meta:db.prepare(sql).run(...params)}),first:()=>db.prepare(sql).get(...params)})})}};
const url='https://preview.test';
const submit=(data,id,origin=url,params=env)=>onRequestPost({request:new Request(url+'/api/requests',{method:'POST',headers:{origin,'idempotency-key':id,'Content-Type':'application/json'},body:JSON.stringify(data)}),env:params});
const p={type:'reservation',contact:'test@example.org',qty:1};
const id=crypto.randomUUID();
for(let [body,key,origin,e,expected] of [[p,id,url,env,200],[p,id,url,env,200],[{...p,qty:2},id,url,env,409],[p,id,'https://other.example',env,403],[p,'bad',url,env,400],[p,id,url,{},503],[{...p,contact:'--------'},id,url,env,422],[{...p,qty:10},id,url,env,422],[{...p,website:'spam'},id,url,env,422],[{...p,comment:'x'.repeat(34000)},id,url,env,413],[p,id,url,{...env,LIMITER:{limit:async()=>({success:false})}},429]])assert.equal((await submit(body,key,origin,e)).status,expected);
assert.equal(db.prepare('select count(*) n from requests').get().n,1);
globalThis.window={};globalThis.sessionStorage=new Map();
let calls=0, mode='offline',ids=[];
globalThis.fetch=async (_,opts)=>{
 calls++;let key=opts.headers['Idempotency-Key'];ids.push(key);
 if(mode==='offline')throw Error('offline');
 if(mode==='html')return new Response('<html>');
 if(mode==='wrong')return Response.json({id:'wrong',saved:true});
 if(mode==='500')return Response.json({saved:true,id:key},{status:500});
 return submit(JSON.parse(opts.body),key);
};
(function(){
  const pending=new Map();
  const retries=new Map();
  window.saveRequest=async function(payload){
    const body=JSON.stringify(payload);
    if(pending.has(body)) return pending.get(body);
    const task=(async()=>{
      const hash=await crypto.subtle.digest('SHA-256',new TextEncoder().encode(body));
      const key='reservation:'+Array.from(new Uint8Array(hash),v=>v.toString(16).padStart(2,'0')).join('');
      let id=retries.get(key);
      try{id=id||sessionStorage.getItem(key)}catch{}
      id=id||crypto.randomUUID();
      retries.set(key,id);
      try{sessionStorage.setItem(key,id)}catch{}
      const controller=new AbortController();
      const timer=setTimeout(()=>controller.abort(),12000);
      try{
        const response=await fetch('/api/requests',{method:'POST',headers:{'Content-Type':'application/json','Idempotency-Key':id},body,signal:controller.signal,redirect:'error'});
        if(!response.ok)throw Error('http');
        const receipt=await response.json();
        if(receipt.saved!==true||receipt.id!==id)throw Error('receipt');
        retries.delete(key);
        try{sessionStorage.removeItem(key)}catch{}
        return id;
      }finally{clearTimeout(timer)}
    })();
    pending.set(body,task);
    try{return await task}finally{pending.delete(body)}
  };
})();
const order={type:'order',email:'test@example.org',order:{name:'Test',items:[{product:'watch',qty:2}]}};
for(mode of ['offline','html','wrong','500'])await assert.rejects(window.saveRequest(order));
mode='ok';
await Promise.all([window.saveRequest(order),window.saveRequest(order)]);
assert.equal(calls,5);assert.equal(new Set(ids).size,1);
assert.equal(db.prepare('select count(*) n from requests').get().n,2);
console.log('PASS receipt verification, failed/duplicate submissions, cart payload, storage, rate limit, validation');