// ---- proximity voice (blender/real_voice.js, added to marine-drive.html by patch_voice.py): talk to the players near you.
// Off until you tap Voice (or press V). Then the browser asks for the microphone, and you hear and are heard by the nearest
// players who have Voice on too: up to 6 (4 on phones) within about 40 m, linked again as you walk about, dropped past 55 m.
// Voice goes straight between browsers (WebRTC); the room server in server/ only passes the setup messages and never hears it.
// Each voice is placed where that player stands (Web Audio panner): quieter with distance, silent at 40 m, left or right of you.
// Blocked players are never linked; muted ones are silenced. Their gamer tag turns green while they talk.
// Linked players can see each other's IP address, as with any peer-to-peer call. No relay (TURN) is set up, so on a few strict
// networks two players may not connect; ICE holds the free public STUN servers.
const VOICE=(()=>{const AC=window.AudioContext||window.webkitAudioContext,MD=navigator.mediaDevices;
  const ok=!!(window.RTCPeerConnection&&MD&&MD.getUserMedia&&window.isSecureContext&&AC&&SOCIAL.barEl);
  const lite=typeof LITE!=='undefined'&&LITE,NEAR=40,FAR=55,MAXL=lite?4:6,ICE=[{urls:['stun:stun.cloudflare.com:3478','stun:stun.l.google.com:19302']}];
  let on=false,busy=false,told=false,mic=null,ac=null,n=0;
  const L=new Map(),V=new Set(),fwd=new THREE.Vector3();
  const css=document.createElement('style');css.textContent='.nt-live::after{content:"";display:inline-block;width:8px;height:8px;border-radius:50%;background:#3ddc84;margin-left:6px;vertical-align:1px}';document.head.appendChild(css);
  const btn=document.createElement('button');btn.type='button';btn.textContent='Voice';btn.title='Talk to players near you (V)';btn.setAttribute('aria-pressed','false');
  if(ok)SOCIAL.barEl.append(btn);
  const me=()=>SOCIAL.hooks.me?SOCIAL.hooks.me():0,tx=o=>SOCIAL.hooks.send&&SOCIAL.hooks.send(o),sig=(to,d)=>tx({t:'rtc',to,d});
  const peer=id=>typeof NET!=='undefined'&&NET?NET.players.get(id):null;
  const dist=id=>{const p=peer(id),h=hero.position;return p&&p.cur?Math.hypot(p.cur.x-h.x,p.cur.y-h.y,p.cur.z-h.z):1e9};
  // ---- one link per nearby player. Both sides may start at once; the one with the higher id gives way (perfect negotiation).
  const close=(id,say)=>{const l=L.get(id);if(!l)return;L.delete(id);if(say)sig(id,{k:'bye'});try{l.pc.close()}catch(_){}
    if(l.src){try{l.src.disconnect();l.pan.disconnect()}catch(_){}}if(l.el){l.el.srcObject=null}};
  const hear=(l,st)=>{if(l.src||!ac)return;
    // Chrome only feeds a far-end stream into Web Audio while a media element holds it too (muted, it plays nothing itself)
    l.el=new Audio();l.el.muted=true;l.el.srcObject=st;l.el.play().catch(()=>{});
    l.src=ac.createMediaStreamSource(st);l.an=ac.createAnalyser();l.an.fftSize=256;l.buf=new Uint8Array(256);
    const p=l.pan=ac.createPanner();p.panningModel='equalpower';p.distanceModel='linear';p.refDistance=3;p.maxDistance=NEAR;p.rolloffFactor=1;
    l.g=ac.createGain();l.src.connect(l.an);l.src.connect(p);p.connect(l.g);l.g.connect(ac.destination)};
  const open=(id,start)=>{const pc=new RTCPeerConnection({iceServers:ICE}),l={pc,mk:false,ign:false,polite:me()>id,talk:0};L.set(id,l);
    if(start)mic.getTracks().forEach(t=>pc.addTrack(t,mic));
    pc.onnegotiationneeded=async()=>{try{l.mk=true;await pc.setLocalDescription();sig(id,{k:'sdp',y:pc.localDescription.type,s:pc.localDescription.sdp})}catch(_){}finally{l.mk=false}};
    pc.onicecandidate=e=>{const c=e.candidate;if(c&&c.candidate)sig(id,{k:'ice',c:c.candidate,m:c.sdpMid,i:c.sdpMLineIndex})};
    pc.ontrack=e=>hear(l,e.streams[0]||new MediaStream([e.track]));
    pc.onconnectionstatechange=()=>{const s=pc.connectionState;if(s==='failed'&&pc.restartIce)pc.restartIce();if(s==='closed')close(id,false)};
    return l};
  const msg=async m=>{if(m.t==='voice'){if(m.on)V.add(m.id);else{V.delete(m.id);close(m.id,false)}return}
    const id=m.from,d=m.d;if(!on||!d||typeof d!=='object'||SOCIAL.blocked(id))return;let l=L.get(id);
    if(d.k==='bye'){close(id,false);return}
    if(!l){if(d.k!=='sdp'||d.y!=='offer'||L.size>=MAXL+2||dist(id)>FAR)return;V.add(id);l=open(id,false)}
    const pc=l.pc;
    try{if(d.k==='sdp'){const offer=d.y==='offer',clash=offer&&(l.mk||pc.signalingState!=='stable');l.ign=!l.polite&&clash;if(l.ign)return;
        await pc.setRemoteDescription({type:d.y,sdp:d.s});
        if(offer){const T=pc.getTransceivers().filter(x=>x.mid!=null&&x.receiver.track&&x.receiver.track.kind==='audio'),t=T.find(x=>!x.sender.track);
          if(t&&mic&&!T.some(x=>x.sender.track)){t.direction='sendrecv';await t.sender.replaceTrack(mic.getAudioTracks()[0])}
          await pc.setLocalDescription();sig(id,{k:'sdp',y:pc.localDescription.type,s:pc.localDescription.sdp})}}
      else if(d.k==='ice')await pc.addIceCandidate({candidate:d.c,sdpMid:d.m,sdpMLineIndex:d.i})}catch(_){}};
  // ---- every 100 ms: place each voice where its player stands, notice who is talking; every half second, link and unlink
  const put=(n,x,y,z)=>{if(n.positionX){n.positionX.value=x;n.positionY.value=y;n.positionZ.value=z}else n.setPosition(x,y,z)};
  const tick=()=>{if(!on||!ac)return;const h=hero.position,Ls=ac.listener;put(Ls,h.x,h.y+1.6,h.z);cam.getWorldDirection(fwd);
    if(Ls.forwardX){Ls.forwardX.value=fwd.x;Ls.forwardY.value=fwd.y;Ls.forwardZ.value=fwd.z;Ls.upX.value=0;Ls.upY.value=1;Ls.upZ.value=0}else Ls.setOrientation(fwd.x,fwd.y,fwd.z,0,1,0);
    for(const[id,l]of L){if(!l.pan)continue;const p=peer(id);if(p&&p.cur)put(l.pan,p.cur.x,p.cur.y+1.6,p.cur.z);l.g.gain.value=SOCIAL.muted(id)?0:1;
      l.an.getByteTimeDomainData(l.buf);let s=0;for(let i=0;i<256;i+=4){const v=l.buf[i]-128;s+=v*v}l.talk=s/64>12&&!SOCIAL.muted(id)?6:Math.max(0,l.talk-1)}
    if(++n%5||!me())return;
    for(const id of[...L.keys()])if(!V.has(id)||SOCIAL.blocked(id)||dist(id)>FAR)close(id,true);
    const want=[...V].filter(id=>!SOCIAL.blocked(id)).map(id=>[id,dist(id)]).filter(x=>x[1]<NEAR).sort((a,b)=>a[1]-b[1]).slice(0,MAXL);
    for(const[id]of want)if(!L.has(id)&&L.size<MAXL)open(id,true)};
  setInterval(tick,100);
  // ---- on and off
  const ui=()=>{btn.classList.toggle('nt-live',on);btn.setAttribute('aria-pressed',on?'true':'false');btn.title=on?'Voice is on: players near you can hear you (V to turn off)':'Talk to players near you (V)'};
  const stop=()=>{on=false;for(const id of[...L.keys()])close(id,true);if(mic){mic.getTracks().forEach(t=>t.stop());mic=null}tx({t:'voice',on:false});ui()};
  const start=async()=>{if(busy)return;busy=true;try{ac=ac||new AC();ac.resume&&ac.resume();
      mic=await MD.getUserMedia({audio:{echoCancellation:true,noiseSuppression:true,autoGainControl:true,channelCount:1}});
      on=true;tx({t:'voice',on:true});ui();
      if(!told){told=true;SOCIAL.note('Voice is on. Players with Voice on within about 40 m can hear you, and see your IP address while you\'re linked. Headphones stop the echo.')}}
    catch(_){mic=null;SOCIAL.note('Voice needs your microphone. Allow it for this site in your browser settings, then tap Voice again.')}busy=false};
  const toggle=()=>{on?stop():start()};
  btn.addEventListener('click',toggle);
  addEventListener('keydown',e=>{if(!ok||e.code!=='KeyV'||e.repeat||e.ctrlKey||e.metaKey||e.altKey||/^(INPUT|TEXTAREA|SELECT)$/.test(e.target.tagName)||SOCIAL.barEl.style.display==='none')return;toggle()});
  return{
    msg,
    // joined a room: who already has Voice on; tell the room if you do
    hi:peers=>{V.clear();(Array.isArray(peers)?peers:[]).forEach(q=>{if(q&&q.vo)V.add(q.id)});if(on)tx({t:'voice',on:true})},
    left:id=>{V.delete(id);close(id,false)},
    // lost the room: drop every link, keep the microphone so it picks up again when the room comes back
    reset:()=>{V.clear();for(const id of[...L.keys()])close(id,false)},
    // a talking player's gamer tag goes green
    tint:(id,s)=>{const l=L.get(id),t=l&&l.talk>0;if(s.userData.vt!==t){s.userData.vt=t;s.material.color.setRGB(t?.45:1,1,t?.6:1)}},
    get on(){return on}}})();
