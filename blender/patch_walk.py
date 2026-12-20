# NPC walking on the Marine Drive promenade (blender/real_walk.js): people pick a clear line a few steps ahead and ease onto
# it, so they go round stalls, vendors, benches and each other without bumping and shaking; people walking up to a stall go
# round the cart and the vendor by its corners; walkers stop smoothly to look at the sea or check the phone, and glance
# about while they walk. Runs last in md.sh, after patch_moves.py.
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F=ROOT+"/marine-drive.html";s=open(F).read()
J={};k=None
for ln in open(ROOT+"/blender/real_walk.js").read().split("\n"):
  if ln.startswith("//@@"):k=ln[4:].strip();J[k]=[];continue
  if k:J[k].append(ln)
J={k:"\n".join(v).rstrip("\n") for k,v in J.items()}
def cut(a,b):
  global s
  i=s.find(a);assert i>=0 and s.count(a)==1,a[:60];j=s.find(b,i);assert j>=0,b[:60];return i,j+len(b)
def R(a,b):
  global s
  assert s.count(a)==1,("patch_walk: not found once",a[:80]);s=s.replace(a,b)
# the walking itself
i,j=cut("  // one person walking: keeps to a line","return mv};");s=s[:i]+J["stroll"]+s[j:]
# a stop: sea wall, phone, a look round
i,j=cut("      else if(g.st===2){const a=g.A[0];a.v=0;","g.st=0;g.t=20+R()*30}}");s=s[:i]+J["pause"]+s[j:]
# walking up to a stall
i,j=cut("      else if(g.st===3||g.st===4){const a=g.A[0],[x,z]=spot(g.c,g.i);if(g.st===3){","a.ph+=a.v*dt*6.2832/((SP[a.k][1]||1.5)*a.sc)}}");s=s[:i]+J["buyer"]+s[j:]
# glances while walking
R("        let any=false;for(const a of g.A){if(!stroll(a,g,dt,g.v))",J["glance"]+"\n        let any=false;for(const a of g.A){if(!stroll(a,g,dt,g.v))")
# people who hadn't moved yet on their first frame had no heading to turn to, so it became NaN and stayed NaN: about half
# the walkers and pairs on the promenade were never drawn. Give everybody a heading before turning.
R("const turn=(a,dt,r=3.6)=>{const d=angD(a.fy,a.yaw);","const turn=(a,dt,r=3.6)=>{if(!(a.yaw>-1e9))a.yaw=a.fy>-1e9?a.fy:0;if(!(a.fy>-1e9))a.fy=a.yaw;const d=angD(a.fy,a.yaw);")
open(F,"w").write(s);print("patch_walk ok",len(s))
