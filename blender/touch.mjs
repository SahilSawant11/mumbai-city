// Phone test: real touch events through DevTools. usage: node --experimental-websocket touch.mjs W H prefix
import{spawn}from'child_process';import fs from'fs';
const[W,H,pre]=[+process.argv[2],+process.argv[3],process.argv[4]],P='/Users/sahil/mumbai-city/blender/preview/';
const ch=spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',['--headless=new','--use-angle=metal','--enable-gpu','--remote-debugging-port=9333','--user-data-dir=/tmp/mumbai-touch',`--window-size=${W},${H}`,'about:blank'],{stdio:'ignore'});
const src=fs.readFileSync('/Users/sahil/mumbai-city/index.html','utf8'),hk="if(location.hash==='#walk')enterWalk()";fs.writeFileSync('/Users/sahil/mumbai-city/_tt.html',src.replace(hk,hk+';window.__T=e=>eval(e)'));
const zz=t=>new Promise(r=>setTimeout(r,t));let ws;
try{let t;for(let i=0;i<40&&!t;i++){await zz(250);try{t=(await(await fetch('http://127.0.0.1:9333/json')).json()).find(q=>q.type==='page')}catch{}}
 ws=new WebSocket(t.webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r);let id=0;const wait=new Map();ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.id){wait.get(m.id)(m.result||m);wait.delete(m.id)}else if(m.method==='Runtime.exceptionThrown')console.log('ERR',m.params.exceptionDetails.exception?.description?.slice(0,300))};
 const S=(method,params={})=>new Promise(r=>{wait.set(++id,r);ws.send(JSON.stringify({id,method,params}))}),E=async(x,raw)=>{const r=await S('Runtime.evaluate',{expression:raw?x:'window.__T?__T('+JSON.stringify(x)+'):undefined',returnByValue:true,awaitPromise:true});return r.exceptionDetails?'EXC '+r.exceptionDetails.exception.description.slice(0,200):r.result.value};
 const T=(type,pts)=>S('Input.dispatchTouchEvent',{type,touchPoints:pts.map(([x,y,i])=>({x,y,id:i||0}))}),shot=async n=>fs.writeFileSync(P+pre+n+'.png',Buffer.from((await S('Page.captureScreenshot',{format:'png'})).data,'base64'));
 await S('Runtime.enable');await S('Page.enable');await S('Emulation.setDeviceMetricsOverride',{width:W,height:H,deviceScaleFactor:2,mobile:true});await S('Emulation.setTouchEmulationEnabled',{enabled:true,maxTouchPoints:5});
 await S('Page.navigate',{url:'http://localhost:8765/_tt.html?t='+Date.now()});for(let i=0;i<80;i++){await zz(500);if(await E("typeof world!=='undefined'&&!!world&&!document.body.innerText.includes('Building the city')"))break}await zz(2500);
 const box=q=>E(`(()=>{const e=document.querySelector(${JSON.stringify(q)});if(!e)return null;const r=e.getBoundingClientRect();return r.width?[r.x+r.width/2,r.y+r.height/2,r.width,r.height]:null})()`),tap=async q=>{const b=await box(q);if(!b)return console.log('NO BOX',q);await T('touchStart',[[b[0],b[1]]]);await zz(60);await T('touchEnd',[]);await zz(120)};
 const pos=()=>E('hero.position.toArray().map(v=>+v.toFixed(1))');
 console.log('coarse',await E("matchMedia('(pointer:coarse)').matches"));await shot('title');
 await tap('#go, #start, button');await zz(1500);console.log('walking',await E('walk.on'),await pos());await shot('walk');
 const j=await box('#joy');console.log('joy',j,'jump',await box('#jump'),'swing',await box('#swing'));
 if(j){const a=await pos();await T('touchStart',[[j[0],j[1],1]]);await T('touchMove',[[j[0],j[1]-40,1]]);await zz(1500);const yw=await E('look.yaw');
  await T('touchStart',[[j[0],j[1]-40,1],[W*.6,H*.4,2]]);for(let i=1;i<9;i++){await T('touchMove',[[j[0],j[1]-40,1],[W*.6+i*9,H*.4,2]]);await zz(25)}console.log('walk',a,'>',await pos(),'look while walking',(await E('look.yaw')-yw).toFixed(2));await T('touchEnd',[]);await zz(500);const b=await pos();await zz(500);console.log('stops',b,await pos())}
 await tap('#jump');await zz(150);console.log('jump y',await pos());await zz(1200);await tap('#jump');await zz(120);await tap('#jump');await zz(700);console.log('fly',await E('walk.fly'),await pos());await shot('fly');
 {const b=await box('#down');if(b){await E('hero.position.y+=60;0');await zz(300);const a=await pos();await T('touchStart',[[b[0],b[1]]]);await zz(900);await T('touchEnd',[]);console.log('down',a,await pos())}else console.log('NO DOWN')}
 console.log('alt',await box('#alt'),'ALL',await E("[...document.querySelectorAll('button,[role=button],#joy')].filter(e=>e.offsetWidth).map(e=>(e.id||e.textContent.slice(0,14))+':'+Math.round(e.getBoundingClientRect().x)+','+Math.round(e.getBoundingClientRect().y)+' '+e.offsetWidth+'x'+e.offsetHeight).join(' | ')"));
 console.log('FPS',await E("new Promise(r=>{let n=0,t0=performance.now();const f=()=>{if(++n<90)requestAnimationFrame(f);else r(((performance.now()-t0)/90).toFixed(1)+' ms')};f()})"));
 await E("dropAt(0);hero.position.set(...boats.off());walk.fly&&setFly(false);0");await zz(900);await shot('ask');console.log('ask',await E('askT'),await box('#ask'));await tap('#ask');await zz(1500);console.log('boat',await E('!!walk.boat'));await shot('boat');
}catch(e){console.log('FAIL',e)}finally{fs.rmSync('/Users/sahil/mumbai-city/_tt.html',{force:true});try{ws.close()}catch{}ch.kill()}
