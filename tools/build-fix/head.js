/* where the page starts: a new visit opens on the first screen; after a reload or the browser's Back button the visitor returns to the same place */
(function(){try{history.scrollRestoration="manual"}catch(e){}
var K="ie-y:"+location.pathname,n=(performance.getEntriesByType&&performance.getEntriesByType("navigation")[0]||{}).type,goal=0,user=false,t0=Date.now();
function save(){try{sessionStorage.setItem(K,Math.round(window.scrollY||0))}catch(e){}}
addEventListener("pagehide",save);document.addEventListener("visibilitychange",function(){if(document.visibilityState==="hidden")save()});
if(n==="reload"||n==="back_forward")try{goal=+sessionStorage.getItem(K)||0}catch(e){}
if(goal<=8)goal=0;if(location.hash&&!goal)return;window.__resume=goal>0;
function stop(){user=true;window.__resume=false}
["wheel","touchstart","keydown","pointerdown"].forEach(function(ev){addEventListener(ev,stop,{passive:true,capture:true,once:true})});
function go(){if(user)return;if(Math.abs((window.scrollY||0)-goal)>1)window.scrollTo(0,goal)}
go();["DOMContentLoaded","load","pageshow"].forEach(function(ev){addEventListener(ev,go)});
var id=setInterval(function(){go();if(user||Date.now()-t0>(goal?2500:900)){clearInterval(id);window.__resume=false}},50)})();
/* Buy pressed while the page is still loading: the press is remembered and the window opens as soon as it can */
document.addEventListener("click",function(e){if(!window.__buyReady&&e.target.closest&&e.target.closest('a[href="#reserve"],#sbtn')){e.preventDefault();e.stopImmediatePropagation();window.__buyEarly=1}},true);
