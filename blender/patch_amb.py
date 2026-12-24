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

open(P,'w').write(s); print('patch_amb ok',len(s))
