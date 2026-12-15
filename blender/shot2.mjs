// node shot2.mjs page.html name "js" [name "js" ...] : loads in real time, waits for the city, then one picture per view. Also prints frame times.
import{spawn}from'child_process';import fs from'fs';import os from'os';import path from'path';
const R=path.resolve(path.dirname(new URL(import.meta.url).pathname),'..'),[pg,...v]=process.argv.slice(2),port=9340+Math.floor(Math.random()*400),ud=fs.mkdtempSync(path.join(os.tmpdir(),'shot-')),tmp='_t'+port+'.html';
const a="if(location.hash==='#walk')enterWalk()",s=fs.readFileSync(path.join(R,pg),'utf8');if(s.split(a).length!==2)throw'anchor';
fs.writeFileSync(path.join(R,tmp),s.replace(a,()=>a+';'+fs.readFileSync(path.join(R,'blender/view.js'),'utf8')+';window.__ev=q=>eval(q);window.__up=1'));
const ch=spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',['--headless=new','--use-angle=metal','--enable-gpu','--window-size=1440,900','--user-data-dir='+ud,'--remote-debugging-port='+port,'about:blank'],{stdio:'ignore'}),Z=t=>new Promise(r=>setTimeout(r,t));
try{let T;for(let i=0;i<40&&!T;i++){await Z(250);try{T=(await(await fetch(`http://127.0.0.1:${port}/json`)).json()).find(t=>t.type==='page')}catch{}}
const w=new WebSocket(T.webSocketDebuggerUrl);await new Promise(r=>w.onopen=r);let id=0;const P=new Map();w.onmessage=m=>{const d=JSON.parse(m.data);if(d.id){P.get(d.id)(d.result||d);P.delete(d.id)}else if(d.method==='Runtime.exceptionThrown')console.log('EXC',d.params.exceptionDetails.exception?.description?.slice(0,400));else if(d.method==='Runtime.consoleAPICalled'){const t=d.params.args.map(q=>q.value).join(' ');if(/BLOCK|PIERS/.test(t)||d.params.type==='error')console.log(t.slice(0,900))}};
const C=(method,params={})=>new Promise(r=>{P.set(++id,r);w.send(JSON.stringify({id,method,params}))}),E=async q=>(await C('Runtime.evaluate',{expression:q,awaitPromise:true,returnByValue:true})).result?.value;
await C('Runtime.enable');await C('Page.enable');await C('Page.navigate',{url:`http://localhost:8765/${tmp}#walk`});
for(let i=0;i<120;i++){await Z(500);if(await E('!!window.__up'))break}await Z(9000);
for(let i=0;i<v.length;i+=2){const e=await E(`(()=>{try{__ev(${JSON.stringify(v[i+1])});return'ok'}catch(e){return String(e)}})()`);if(e!=='ok')console.log(v[i],e);await Z(3500);
 const f=await E(`new Promise(r=>{let n=0,t0;const g=t=>{t0??=t;if(++n>90)r(((t-t0)/90).toFixed(1));else requestAnimationFrame(g)};requestAnimationFrame(g)})`);const q=await C('Page.captureScreenshot',{format:'png'});fs.writeFileSync(path.join(R,'blender/preview',v[i]+'.png'),Buffer.from(q.data,'base64'));console.log(v[i],'ms/frame',f)}
}finally{ch.kill();fs.rmSync(path.join(R,tmp),{force:true});await Z(500);fs.rmSync(ud,{recursive:true,force:true,maxRetries:5})}process.exit(0)
