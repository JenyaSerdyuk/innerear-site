/* checkout window: plan, quantity and one contact. No card data is asked for. "Order received" appears only after the order is really saved */
(function(){const K=__K__,P=__P__;
  const $=s=>box.querySelector(s),box=document.createElement("div"),isR=P.cur==="₽",QD=[0,.10,.20];
  const fm=n=>isR?String(Math.round(n/10)*10).replace(/\B(?=(\d{3})+(?!\d))/g," ")+" ₽":(K.lang==="ar"?"\u2066$"+Math.round(n)+"\u2069":"$"+Math.round(n));/* in Arabic the price keeps its own direction, otherwise it reads 139$ */
  let plan="full",qty=1,last=null,openedAt=-1e4,unread=false,doneAt=-1e4;
  /* one place for every price: unit → quantity discount */
  const round=n=>isR?Math.round(n/10)*10:Math.round(n),sum=(u,q)=>round(round(u)*q*(1-QD[q-1]));
  const money=()=>{const now=sum(P[plan],qty),total=plan==="dep"?sum(P.list,qty):now;return{now,total,rest:total-now}};
  box.className="co";box.id="co";box.hidden=true;box.setAttribute("role","dialog");box.setAttribute("aria-modal","true");box.setAttribute("aria-labelledby","coT");
  box.innerHTML=`<div class="co-bg" data-close></div><div class="co-card" tabindex="-1">
   <div class="co-top"><b id="coT">${K.pay}</b><button type="button" class="co-x" data-close aria-label="${K.close}">×</button></div>
   <form class="co-step" id="coF1" novalidate>
    <div class="co-g co-ct"><label class="co-f w"><span>${K.ct}</span><input id="coCt" name="contact" type="text" autocomplete="email" autocapitalize="off" spellcheck="false" maxlength="254" required aria-describedby="coErr"><em id="coErr" role="alert"></em></label></div>
    <div class="co-act"><p class="co-sum" id="coSum" hidden></p><button class="btn" type="submit" id="coGo"></button></div>
    <p class="co-proto">${K.note}<br>__SHIP__</p></form>
   <div class="co-step co-done" id="coDone" hidden><span class="ck" aria-hidden="true">✓</span><b style="font-size:22px;color:var(--ink);font-weight:500">${K.doneT}</b><p id="coDoneP"></p><p id="coNum"></p><button type="button" class="btn" data-close>${K.close}</button><button type="button" id="coNew" hidden>${K.fresh}</button></div>
  </div>`;
  document.body.appendChild(box);
  /* the choices live in the page markup of each language and move into this window */
  const f1=$("#coF1"),act=$(".co-act"),pl=document.getElementById("plans"),qs=document.getElementById("qsel"),go=$("#coGo"),ct=$("#coCt");
  if(pl)f1.insertBefore(pl,act);if(qs)f1.insertBefore(qs,act);
  const upd=()=>{const m=money();
    box.querySelectorAll("[data-plan]").forEach(b=>b.setAttribute("aria-checked",b.dataset.plan===plan));
    box.querySelectorAll("[data-qs]").forEach(b=>{const k=+b.dataset.qs,sp=b.querySelector("span");b.setAttribute("aria-checked",k===qty);if(sp)sp.textContent=fm(sum(P[plan],k))});
    const s=$("#coSum");s.hidden=plan!=="dep";s.innerHTML=`<span>${K.tot}<b>${fm(m.total)}</b></span><span>${K.now}<b>${fm(m.now)}</b></span><span>${K.rest}<b>${fm(m.rest)}</b></span>`;
    if(!go.disabled)go.innerHTML=`${K.pay} · ${fm(m.now)} <span aria-hidden="true">→</span>`};
  const err=t=>{ct.closest(".co-f").classList.toggle("err",!!t);$("#coErr").textContent=t||"";ct.setAttribute("aria-invalid",t?"true":"false")};
  const done=on=>{f1.hidden=on;$("#coDone").hidden=!on;$("#coT").textContent=on?"":K.pay;$(".co-card").scrollTop=0};
  let closing=-1e4,again=null;const hide=()=>{if(box.hidden)return;/* the answer came at the very moment of closing: nobody has read it */if(performance.now()-doneAt<400)unread="done";box.hidden=true;box.style.pointerEvents="";closing=-1e4;document.documentElement.classList.remove("co-open");if(last&&last.focus)last.focus({preventScroll:true});/* Buy pressed while the window was still closing: it opens again */const f=again;again=null;if(f)open(f)};
  /* the browser Back button (and the back swipe on phones) closes the window and leaves the page where it was */
  const close=()=>{/* a double press on the cross is one step back, not two: the second one would leave the site */if(performance.now()-closing<800)return;if(history.state&&history.state.ieCo){try{closing=performance.now();/* the window is on its way out: a press now belongs to the page under it, not to the choices inside */box.style.pointerEvents="none";history.back();setTimeout(()=>{if(closing>0&&performance.now()-closing>=790)hide()},800);return}catch(_){}}hide()};
  /* Forward after Back brings the window back, so its history step and the window never part */addEventListener("popstate",()=>{if(history.state&&history.state.ieCo)open(null,true);else hide()});
  if(history.state&&history.state.ieCo)try{history.replaceState(null,"")}catch(_){}
  /* the state of the request lives apart from the window: closed while the request is on its way, it opens again on "saving", on the answer nobody has seen yet, or on the error */
  const open=(from,back)=>{if(!box.hidden){if(closing>0)again=from||document.body;return}last=from&&from.focus?from:document.activeElement;const seen=unread;unread=false;$("#coNew").hidden=seen!=="done";if(seen==="done")done(true);else{done(false);if(!go.disabled&&seen!=="fail")err("")}upd();box.hidden=false;openedAt=from?performance.now():-1e4;document.documentElement.classList.add("co-open");
    if(!back){try{history.pushState({ieCo:1},"")}catch(_){}window.ieTrack("checkout_start",{plan,qty})}
    /* on phones the keyboard does not jump out by itself */const t=seen==="done"?$("#coDone .btn"):matchMedia("(pointer:coarse)").matches?$(".co-card"):ct;setTimeout(()=>t.focus({preventScroll:true}),30)};
  window.openCheckout=()=>open();
  /* a double press on Buy: the second press belongs to Buy, it must not close the window or change the choice under the finger */
  box.addEventListener("click",e=>{const dt=performance.now()-openedAt;if(e.detail&&(dt<500||(e.detail>1&&dt<900))){e.preventDefault();e.stopImmediatePropagation()}},true);
  box.addEventListener("click",e=>{const t=e.target.closest("[data-close],[data-plan],[data-qs]");if(!t)return;const d=t.dataset;
    if("close" in d){if(t.closest("#coDone"))doneAt=-1e4;close();return}
    if(go.disabled)return;
    if(d.plan)plan=d.plan==="dep"&&plan==="dep"?"full":d.plan;else qty=[1,2,3].includes(+d.qs)?+d.qs:1;upd()});
  $("#coNew").addEventListener("click",()=>{done(false);err("");upd();(matchMedia("(pointer:coarse)").matches?$(".co-card"):ct).focus({preventScroll:true})});
  addEventListener("keydown",e=>{if(box.hidden)return;if(e.key==="Escape"){close();return}
    if(e.key!=="Tab")return;const f=[...box.querySelectorAll("button,input,a[href]")].filter(x=>x.offsetWidth&&!x.disabled);if(!f.length)return;const a=f[0],z=f[f.length-1],n=document.activeElement;
    if(e.shiftKey&&(n===a||!f.includes(n))){e.preventDefault();z.focus()}else if(!e.shiftKey&&(n===z||!box.contains(n))){e.preventDefault();a.focus()}});
  ct.addEventListener("input",()=>{if($("#coErr").textContent)err("")});
  const isMail=v=>/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v),isTel=v=>/^\+?[\d\s()\-.]+$/.test(v)&&/^\d{7,15}$/.test(v.replace(/\D/g,""));
  /* the ad page that brought the visitor (offer A or B) travels with the request */const vq=new URLSearchParams(location.search).get("offer"),variant=(()=>{let v=/^[ab]$/.test(vq||"")?vq:"";try{v?sessionStorage.setItem("ie-offer",v):v=sessionStorage.getItem("ie-offer")||""}catch(_){}return v})();
  f1.addEventListener("submit",async e=>{e.preventDefault();if(go.disabled)return;const v=ct.value.trim();
    if(!isMail(v)&&!isTel(v)){err(v?K.ctBad:K.req);ct.focus();ct.scrollIntoView({block:"nearest"});return}err("");
    go.disabled=true;ct.readOnly=true;go.textContent=K.send;
    /* the server counts the money itself from plan, quantity, payment and language */
    try{const{id,repeat,known}=await window.ieSend({type:"reservation",contact:v,plan,qty,pay:"card",lang:K.lang,variant});
      if(!repeat)window.ieTrack("lead_saved",{id,plan,qty,variant});$("#coDoneP").textContent=K.doneP.replace("{c}",v);/* the number the Terms ask for when an order is cancelled */$("#coNum").textContent=known?K.num+": "+id.slice(0,8).toUpperCase():"";$("#coNew").hidden=true;done(true);doneAt=performance.now();if(box.hidden)unread="done";else $("#coDone .btn").focus({preventScroll:true})}
    catch(_){err(K.fail);if(box.hidden)unread="fail";else ct.scrollIntoView({block:"nearest"})}
    finally{go.disabled=false;ct.readOnly=false;upd()}});
  document.addEventListener("click",e=>{const a=e.target.closest('a[href="#reserve"]');if(!a)return;e.preventDefault();e.stopImmediatePropagation();window.ieTrack("preorder_click");open(a)},true);
  document.addEventListener("submit",e=>{if(e.target.id!=="form")return;e.preventDefault();e.stopImmediatePropagation();window.ieTrack("preorder_click");open(e.submitter||e.target)},true);
  upd();
  /* Buy pressed before this script was ready */window.__buyReady=1;if(window.__buyEarly)setTimeout(()=>{window.ieTrack("preorder_click");open()},0);
  /* offer pages A and B link to ?offer=a#reserve: the window opens at once */if(location.hash==="#reserve"&&vq)addEventListener("load",()=>setTimeout(()=>open(),60),{once:true});
  /* funnel: page, product seen, demo touched */
  window.ieTrack("page_view");{const r=document.querySelector("#reserve .bcard");if(r&&window.IntersectionObserver){const io=new IntersectionObserver(x=>{if(x.some(y=>y.isIntersecting)){io.disconnect();window.ieTrack("view_product")}},{threshold:.4});io.observe(r)}}
  {const l=document.getElementById("life");if(l)l.addEventListener("click",function f(e){if(e.isTrusted&&e.target.closest("button")){l.removeEventListener("click",f);window.ieTrack("demo_interact")}})}
})();
