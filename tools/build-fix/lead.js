/* lead: pre-orders, messages and partner sign-ups. ieSend resolves only with a receipt {saved:true,id} that carries the very number we sent; an error page, someone else's number, a plain "ok" or silence is a failure, and the page says so */
(function(){var URL_=window.IE_LEADS||"__URL__",U=["utm_source","utm_medium","utm_campaign","utm_content","utm_term"],busy={},ids={};
function utm(){var o={};try{o=JSON.parse(localStorage.getItem("ie-utm")||"{}")||{}}catch(_){}try{var q=new URLSearchParams(location.search);U.forEach(function(k){if(q.get(k))o[k]=q.get(k)})}catch(_){}return o}
function uuid(){var b=crypto.getRandomValues(new Uint8Array(16));b[6]=b[6]&15|64;b[8]=b[8]&63|128;var h=[].map.call(b,function(x){return(x+256).toString(16).slice(1)}).join("");return h.replace(/^(.{8})(.{4})(.{4})(.{4})/,"$1-$2-$3-$4-")}
/* the same request keeps its number for a day, also after a reload and after it was saved, so sending it again never makes a second one (only a fingerprint is stored, no contacts) */
function mark(s){for(var a=5381,b=52711,i=0;i<s.length;i++){var c=s.charCodeAt(i);a=a*33^c;b=b*31^c}return"ie-rq:"+(a>>>0).toString(36)+(b>>>0).toString(36)}
/* funnel events for analytics; they wait in dataLayer until a counter is connected after the cookie consent. There is no Purchase event here on purpose: it may come only from the payment server */
/* Google Analytics (account WHY TF NOT, property Inner Ear): nothing is loaded or sent before "Accept", and only on the live addresses. Events that came earlier are sent right after the consent; "Necessary only" stops it and removes its cookies. No contacts are ever sent. */
var GA="G-RD84E417YL",LIVE=/^((www\.)?innerear\.ai|innerear\.whytfnot\.studio)$/.test(location.hostname),wait=[],gaOn=false;
function ga(){window.gaLayer.push(arguments)}
window.ieTrack=function(n,p){var d=window.dataLayer=window.dataLayer||[];d.push(Object.assign({event:n},p||{}));if(n==="page_view")return;if(gaOn)ga("event",n,p||{});else if(LIVE&&wait.length<50)wait.push([n,p||{}])};
function consent(){var yes=window.ieConsent==="all";if(!LIVE)return;window["ga-disable-"+GA]=!yes;
  if(!yes){gaOn=false;if(window.gaLayer)document.cookie.split(";").forEach(function(c){var n=c.split("=")[0].trim();if(/^_ga/.test(n))["",";domain=."+location.hostname,";domain=."+location.hostname.split(".").slice(-2).join(".")].forEach(function(h){document.cookie=n+"=;max-age=0;path=/"+h})});return}
  if(gaOn)return;gaOn=true;if(!window.gaLayer){window.gaLayer=[];ga("js",new Date());ga("config",GA,{allow_google_signals:false,allow_ad_personalization_signals:false});var s=document.createElement("script");s.async=true;s.src="https://www.googletagmanager.com/gtag/js?id="+GA+"&l=gaLayer";document.head.appendChild(s)}
  wait.splice(0).forEach(function(x){ga("event",x[0],x[1])})}
document.addEventListener("ie-consent",consent);addEventListener("DOMContentLoaded",function(){if(window.ieConsent)consent()});
window.ieSend=function(data){var u=utm(),o={},ref="";try{ref=localStorage.getItem("ie-ref")||""}catch(_){}
  Object.keys(data).forEach(function(k){if(data[k]!=null&&data[k]!=="")o[k]=data[k]});if(ref)o.ref=ref;o.page=location.pathname;U.forEach(function(k){if(u[k])o[k]=String(u[k]).slice(0,120)});
  var body=JSON.stringify(o),key=mark(body);if(busy[key])return busy[key];
  var rec=ids[key];if(!rec)try{rec=JSON.parse(sessionStorage.getItem(key))}catch(_){}if(!rec||!rec.id||!(Date.now()-rec.t<864e5))rec={id:uuid(),t:Date.now()};var id=rec.id,keep=function(){ids[key]=rec;try{sessionStorage.setItem(key,JSON.stringify(rec))}catch(_){}};keep();
  var own=new URL(URL_,location.href).origin===location.origin,c=new AbortController(),t=setTimeout(function(){c.abort()},20000),opt={method:"POST",signal:c.signal,credentials:"omit"};
  if(own){opt.headers={"Content-Type":"application/json","Idempotency-Key":id};opt.body=body}else{opt.body=new URLSearchParams(o);opt.body.append("id",id)}
  return busy[key]=fetch(URL_,opt).then(function(r){if(!r.ok)throw Error("http");return r.json()}).then(function(x){if(!x||x.saved!==true||x.id!==id)throw Error("no receipt");var again=!!(rec.ok||x.repeat);rec.ok=1;keep();return{id:id,repeat:again,known:!x.repeat}}).finally(function(){clearTimeout(t);delete busy[key]})}})();
