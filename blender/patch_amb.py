# marine-drive.html: city sound (blender/real_amb.js): the sea, traffic and horns, the local train, crows and the promenade crowd, all made
# with Web Audio on the spot (no sound files). Run last (blender/md.sh does).
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_amb: expected %d, found %d: %r'%(n,c,a[:90]))
    s=s.replace(a,b)

R("// ---- Post-processing: HDR scene",open(ROOT+'/blender/real_amb.js').read()+"// ---- Post-processing: HDR scene")
R("FW.tick(dt);","FW.tick(dt);AMB.tick(dt);")
# every spray burst on the tetrapods and the wall is heard where it happens
R("const burst=(p,x,y,z,pw,kind,c)=>{","const burst=(p,x,y,z,pw,kind,c)=>{if(self.AMB)self.AMB.splash(x,z,pw,kind);")
# the trains, for their rumble, wheel clacks and horn
R("trainAt=(li,r,k)=>{","self.TRN={lines,coach,N:NCc};trainAt=(li,r,k)=>{")
# proximity voice: is anyone linked talking right now (city sound drops under them)
R("get on(){return on}}})();","get on(){return on},get talking(){for(const l of L.values())if(l.talk>0)return true;return false}}})();")

# flying: the old wind was a bright roar that got loud and hissy at speed. Now a soft, airy rush: darker noise, a gentle cut-off that
# only opens a little with speed, a slow gust swell, and about a quarter of the old top level, easing in and out
R("let wnd=null;const wind=sp=>{if(wnd){const k=Math.min(1,sp/78),t=wnd.c.currentTime;wnd.g.gain.setTargetAtTime(walk.on&&walk.fly?.02+k*k*.22:0,t,.15);wnd.f.frequency.setTargetAtTime(260+k*1300,t,.2)}};",
  "let wnd=null;const wind=sp=>{if(wnd){const k=Math.min(1,sp/78),t=wnd.c.currentTime,gu=.85+.15*Math.sin(t*.7)*Math.sin(t*.23+1);"
  "wnd.g.gain.setTargetAtTime(walk.on&&walk.fly?(.008+.05*k*Math.sqrt(k))*gu:0,t,.5);wnd.f.frequency.setTargetAtTime(220+k*420,t,.6)}};")
R("for(let i=0;i<a.length;i++){l=l*.96+(Math.random()*2-1)*.2;a[i]=l}\n      const s=c.createBufferSource(),f=c.createBiquadFilter(),g=c.createGain();s.buffer=b;s.loop=true;f.type='lowpass';g.gain.value=0;s.connect(f);f.connect(g);g.connect(c.destination);s.start();wnd={c,f,g}}catch(_){}}",
  "for(let i=0;i<a.length;i++){l=(l+.02*(Math.random()*2-1))/1.02;a[i]=l*3.5}\n      const s=c.createBufferSource(),f=c.createBiquadFilter(),h=c.createBiquadFilter(),g=c.createGain();s.buffer=b;s.loop=true;f.type='lowpass';f.Q.value=.3;h.type='highpass';h.frequency.value=70;g.gain.value=0;s.connect(h);h.connect(f);f.connect(g);g.connect(c.destination);s.start();wnd={c,f,g}}catch(_){}}")

open(P,'w').write(s); print('patch_amb ok',len(s))
