/* final-up: a pull up on the closed last scene only opens it. The page is held until the curtains are apart and the movement has ended, the next movement scrolls */
const FU={on:false,touch:false,hold:false,y:0,w:0,at:0,d:0,same:false};
const fuShut=()=>{const F=splits&&splits[1];return!!F&&F.tgt===1&&!window.__jump&&F.sec.getBoundingClientRect().top<=2&&!document.querySelector("#co:not([hidden])")};
const fuGo=()=>{const F=splits[1];F.tgt=0;F.arr=0;F.ready=false;F.rev=1;FU.on=true;FU.at=0;if(window.__finalShow)window.__finalShow();wake()};
const fuMove=e=>{if(!FU.hold||!e.touches||e.touches.length!==1)return;if(e.cancelable)e.preventDefault();const y=e.touches[0].clientY;if(FU.on)return;FU.y=Math.min(FU.y,y);if(y-FU.y>=12&&fuShut())fuGo()};
const fuWheel=e=>{if(e.ctrlKey)return;if(!FU.on&&(e.deltaY>=0||!fuShut()))return;if(e.cancelable)e.preventDefault();FU.w=performance.now();FU.same=e.deltaY<=-80&&e.deltaY===FU.d;FU.d=e.deltaY;if(!FU.on)fuGo()};
addEventListener("touchstart",e=>{FU.touch=true;FU.y=e.touches[0].clientY;FU.hold=e.touches.length===1&&(FU.on||fuShut())},{passive:true,capture:true});
["touchend","touchcancel"].forEach(n=>addEventListener(n,e=>{if(e.touches&&e.touches.length)return;FU.touch=FU.hold=false;if(FU.on)wake()},{passive:true,capture:true}));
addEventListener("keydown",e=>{const up=["ArrowUp","PageUp","Home"].includes(e.key)||e.key===" "&&e.shiftKey;if(!up||e.target.closest&&e.target.closest("input,textarea,select"+(e.key===" "?",button,a":"")))return;if(!FU.on&&!fuShut())return;e.preventDefault();e.stopImmediatePropagation();if(!FU.on)fuGo();if(e.key==="Home")pendKey="Home"},true);
const fuTick=now=>{if(!FU.on)return;const F=splits[1];awake=now+1400;if(F.tgt===1||window.__jump){FU.on=false;return}if(F.moving||F.anim>.002){FU.at=0;return}if(!FU.at)FU.at=now;if(now-FU.at>3000||!FU.touch&&(now-FU.w>200||now-FU.at>(FU.same?500:1800)))FU.on=false};
