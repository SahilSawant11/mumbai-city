# marine-drive.html: you start on the roof of Wankhede Stadium, looking along the Queen's Necklace.
# - The stadium's fabric roof (north and south stands) holds you up. ROOFW is the curve the model is built from (blender/wankhede.py,
#   top() and the vaults), so feet follow the cloth. Like other decks it only counts from above: the stands below stay as they were.
# - SPAWN: where you start and where the black hole drops you. x, z in metres, yaw is the way you face.
import os
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_spawn: expected %d, found %d: %r'%(n,c,a[:90]))
    s=s.replace(a,b)
R("const objTop=(x,z,m=0)=>{let t=-9;","""const roofY=LM3.Wankhede?hgt(611,3439)+.5:0,ROOFW=(x,z)=>{const dx=x-611,dz=3439-z,r=Math.hypot(dx,dz);if(r<80||r>108.6)return -9;const a=(Math.atan2(dz,dx)*180/Math.PI+360)%360,a0=a>=55&&a<=151?55:a>=221&&a<=347?221:-1;if(a0<0)return -9;
    return roofY+34.7-(r-79)*.055+2.1*Math.sin(Math.PI*((a-a0)/6%1))*(.55+.45*(r-80)/28)};
  const objTop=(x,z,m=0)=>{let t=-9;if(roofY&&x>500&&x<722&&z>3328&&z<3550){const h=ROOFW(x,z);if(bodyY>h-1.2)t=h}""")
R("const enterWalk=()=>{","const SPAWN={x:524.4,z:3385.2,yaw:-2.45};\nconst enterWalk=()=>{")
R("const p={x:353.5,z:2930},f={x:60,z:4700};bodyY=1e9;hero.position.set(p.x,gAt(p.x,p.z),p.z);walk.yaw=Math.atan2(f.x-p.x,f.z-p.z)}","const p=SPAWN;bodyY=1e9;hero.position.set(p.x,gAt(p.x,p.z),p.z);walk.yaw=p.yaw}")
R("const s=world.spawn;hero.position.set(s[0],gAt(s[0],s[1])+1,s[1]);","bodyY=1e9;hero.position.set(SPAWN.x,gAt(SPAWN.x,SPAWN.z)+1,SPAWN.z);")
open(P,'w').write(s)
print('patch_spawn ok',len(s))
