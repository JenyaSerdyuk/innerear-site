/* scene-form: the first scene has one standard form, the computer one; the phone form is only for phones. In a narrower window the computer form is drawn denser and with larger cards, and nothing is cut at the edges */
(function(){var mq=matchMedia("__PH__");window.__ph=function(){return mq.matches};
window.__geo=function(sv){var S=sv.style;if(mq.matches){S.transform="";return}
var wrap=sv.closest(".flowwrap"),B=wrap.clientWidth,H=wrap.clientHeight,iw=document.documentElement.clientWidth;if(!B||!H)return;
var t=Math.max(0,Math.min(1,(1240-iw)/520)),L=function(a,b){return a+(b-a)*t},q=function(x){return sv.querySelector(x)},set=function(e,n,v){if(e&&e.getAttribute(n)!==v)e.setAttribute(n,v)},r=function(v){return+v.toFixed(2)};
var hs=L(1,.8),rs=L(1,.8),cs=L(1.1,1.4),pt=L(98,106),x0=-45,head=x0+171*hs,rl=head+L(190,155),rr=rl+200*rs,c1=rr+L(156,72),w=220*cs,g1=c1+w+L(26,20),R=g1+w;
set(q(".moaiph"),"transform",t?"translate("+x0+" 237) scale("+r(hs)+") translate(45 -237)":"translate(0 0)");
[".plate",".platesh",".pulse"].forEach(function(k){set(q(k),"transform",t?"translate("+r(rl)+" 260) scale("+r(rs)+") translate(-316 -260)":"translate(0 0)")});
[2,-2,-1,0,1].forEach(function(n,k){var y0=258+98*n,y=r(258+pt*n),m=(rr+c1-8)/2+L(40,8);
set(q("#op"+k),"d","M"+r(rr)+" 260 C "+r(m)+" 260, "+r(m)+" "+y+", "+r(c1-8)+" "+y);set(q("#gp"+k),"d","M"+r(c1+w)+" "+y+" L"+r(g1)+" "+y);
set(q("#cd"+k),"transform","translate("+r(c1)+" "+y+") scale("+r(cs)+") translate(-700 "+(-y0)+")");set(q("#gd"+k),"transform","translate("+r(g1)+" "+y+") scale("+r(cs)+") translate(-960 "+(-y0)+")")});
var top=258-2*pt-32*cs;[[".colh.r",c1+w/2],[".colh.g",g1+w/2]].forEach(function(a){set(q(a[0]),"x",r(a[1]));set(q(a[0]),"y",r(t?top-11*L(1,1.3):16));q(a[0]).style.fontSize=r(17*L(1,1.3))+"px"});
var y0=r(L(-6,-42)),vh=r(L(510,582)),s0=Math.min(B/1200,H/vh),s=Math.min(1.1*s0,(iw-24)/(R-x0)),cx=Math.max(R-(iw/2-24)/s,Math.min(x0+iw/2/s,(R+x0)/2+31.5));
sv.setAttribute("viewBox",r(cx-600)+" "+y0+" 1200 "+vh);S.transform="scale("+(s/s0).toFixed(4)+")";
/* where the words are born and where they go */window.__fg={a:x0+137*hs,b:rl-L(111,100),y:function(v){return 237+(v-237)*hs}}}})();
