/* contact form: "sent" is shown only after the sheet answered; the text stays in the form if it did not */(function(){var f=document.getElementById("cform");if(!f)return;var C=__C__,b=f.querySelector("button"),o=document.getElementById("cOk"),q=function(i){return document.getElementById(i)};
f.addEventListener("submit",function(e){e.preventDefault();if(b.disabled)return;var em=q("cEm").value.trim(),m=q("cMsg").value.trim(),say=function(t,k){o.className="cmsg "+k;o.textContent=t};o.className="cmsg";
if(!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(em)){say(C.bad,"bad");q("cEm").focus();return}if(!m){say(C.empty,"bad");q("cMsg").focus();return}
b.disabled=true;o.textContent="";var hp=f.querySelector("[name=website]");
window.ieSend({type:"contact",email:em,whatsapp:q("cWa").value.trim(),message:m,lang:"__L__",website:hp?hp.value:""}).then(function(){say(C.ok,"ok");f.reset();window.ieTrack("contact_submit")},function(){say(C.err,"bad")}).then(function(){b.disabled=false})})})();
