/* step counter of the click test: no cookies, nothing is stored in the browser, no contacts. The number of the visit is random and disappears when the page is closed */
(function(){var U="__COUNT__",q=new URLSearchParams(location.search);if(!U||q.get("ieemu")||q.has("own")||window.__ownTest!==1&&(navigator.webdriver||!/(^|\.)innerear\.ai$|^innerear\.whytfnot\.studio$/.test(location.hostname)))return;
var id="",sent={};crypto.getRandomValues(new Uint8Array(16)).forEach(function(b){id+=(b%36).toString(36)});
function step(s){if(sent[s])return;sent[s]=1;var o=new URLSearchParams({v:id,s:s,d:matchMedia("(pointer:coarse)").matches?"phone":"computer",page:location.pathname,source:q.get("utm_source")||"",campaign:q.get("utm_campaign")||"",content:q.get("utm_content")||""});
try{if(navigator.sendBeacon&&navigator.sendBeacon(U,o))return}catch(_){}try{fetch(U,{method:"POST",mode:"no-cors",keepalive:true,credentials:"omit",body:o}).catch(function(){})}catch(_){}}
var view=function(){if(document.visibilityState==="visible")step("view")};view();document.addEventListener("visibilitychange",view);
addEventListener("scroll",function f(){if(scrollY>innerHeight*.8){removeEventListener("scroll",f);step("scroll")}},{passive:true});
if(window.IntersectionObserver)["offer","reserve"].forEach(function(i){var e=document.getElementById(i),p=e&&e.querySelector(".bx-p,.bc-p");if(!p)return;var io=new IntersectionObserver(function(x){if(x.some(function(y){return y.isIntersecting})){io.disconnect();step("price")}},{threshold:1});io.observe(p)});
var M={buy_click:"buy",pay_click:"pay",queue_join:"queue"},t=window.ieTrack;window.ieTrack=function(n,p){if(M[n])step(M[n]);return t&&t(n,p)}})();
