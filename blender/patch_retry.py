# marine-drive.html: a dropped download no longer leaves the loading screen spinning for good. Runs last in md.sh.
# - Every file the city needs is tried up to five times, with a longer wait each time (7.5 s in all). A file that is not there (404) is not retried.
#   A server that does not answer within 30 s counts as a failed try. Pictures get the same retries.
# - If a file still cannot be had, the loading wall says so, in its own error style. Before, it only knew messages starting with
#   "Could not", never the browser's own "Failed to fetch" / "Load failed", and a download still running could write over the message.
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_retry: expected %d, found %d: %r'%(n,c,a[:100]))
    s=s.replace(a,b)
R("const gzBuf=u=>{",r"""const RTRY=4,rWait=i=>new Promise(r=>setTimeout(r,500*2**i));let netBad=false;
const netGet=async(u,read=r=>r.arrayBuffer())=>{for(let i=0;;i++){const ac=new AbortController(),t=setTimeout(()=>ac.abort(),3e4);
  try{const r=await fetch(u,{signal:ac.signal});clearTimeout(t);if(!r.ok){const e=Error(u+' '+r.status);e.st=r.status;throw e}return await read(r)}
  catch(e){clearTimeout(t);const gone=e.st&&e.st<500&&e.st!==408&&e.st!==429;if(gone||i>=RTRY){if(!gone)e.net=true;throw e}await rWait(i)}}};
const netImg=async u=>{for(let i=0;;i++){try{return await new Promise((ok,no)=>{const m=new Image();m.onload=()=>ok(m);m.onerror=()=>no(Error('picture '+u));m.src=u})}catch(e){if(i>=RTRY)throw e;await rWait(i)}}};
{const LD=THREE.ImageLoader.prototype.load;THREE.ImageLoader.prototype.load=function(u,ok,pr,er){if(/^(data|blob):/.test(u))return LD.call(this,u,ok,pr,er);let i=0;const go=()=>LD.call(this,u,ok,pr,e=>{if(i<RTRY)rWait(i++).then(go);else if(er)er(e)});return go()}}
const gzBuf=u=>{""")
R("raw=()=>fetch(u).then(r=>{if(!r.ok)throw Error(u+' '+r.status);return r.arrayBuffer()});","raw=()=>netGet(u);")
R("return fetch(a+'.gz'+(b?'?'+b:'')).then(r=>{if(!r.ok)throw 0;return r.arrayBuffer()}).then(z=>","return netGet(a+'.gz'+(b?'?'+b:'')).then(z=>")
R(":z}).catch(raw)};",":z}).catch(e=>{if(e&&e.net)throw e;return raw()})};")
R("const getJSON=async url=>{const r=await fetch(url);if(!r.ok)throw Error('Could not load the map data.');\n","const getJSON=url=>netGet(url,async r=>{\n")
R("    msg.textContent=`Loading Marine Drive…","    if(!netBad)msg.textContent=`Loading Marine Drive…")
R("  return JSON.parse(await new Blob(parts).text())};","  return JSON.parse(await new Blob(parts).text())});")
R("const getImg=url=>new Promise((ok,no)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=()=>no(Error('Could not load the coastline.'));i.src=url});","const getImg=netImg;")
R("fetch('assets/real/people/people.json?v=3').then(r=>r.json())","netGet('assets/real/people/people.json?v=3',r=>r.json())")
R("fetch('assets/real/plants.json').then(r=>r.json())","netGet('assets/real/plants.json',r=>r.json())")
R("const im=n=>new Promise(ok=>{const i=new Image();i.onload=()=>ok(i);i.onerror=()=>ok(null);i.src='textures/'+n+(LITE?'-phone':'')+'.jpg?v=1'}),","const im=n=>netImg('textures/'+n+(LITE?'-phone':'')+'.jpg?v=1').catch(()=>null),")
R("gzBuf(u):fetch(u).then(r=>{if(!r.ok)throw Error(u+' '+r.status);return r.arrayBuffer()})).then(b=>","gzBuf(u):netGet(u)).then(b=>")
R("  .catch(e=>{msg.textContent=e.message});","  .catch(e=>{netBad=true;console.error(e);msg.textContent='Could not download the city. Check your connection, then reload the page.'});")
open(P,'w').write(s); print('patch_retry ok',len(s))
