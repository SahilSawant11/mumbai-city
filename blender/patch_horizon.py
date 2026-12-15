p='index.html';s=open(p).read()
def R(a,b,c=1):
    global s
    assert s.count(a)==c,(s.count(a),a[:90]);s=s.replace(a,b)
# sample depth on exact texel centres so flat surfaces never ink themselves
R("float d=ld(uw),e=0.;if(uSp","vec2 ud=(floor(uw/uPx)+.5)*uPx;float d=ld(ud),e=0.;if(uSp")
R("*uPx*1.5;e=max(e,(2./d-1./ld(uw+o)-1./ld(uw-o))*d);","*uPx*2.;e=max(e,(2./d-1./ld(ud+o)-1./ld(ud-o))*d);")
# pavement checks: each walker every 4th frame
R("per=NC2/3,CL=","per=NC2/3;let cf=0;const CL=")
R("M3.forEach(m=>{m.visible=on});if(!on)return;","M3.forEach(m=>{m.visible=on});if(!on)return;cf++;")
R("if(objTop(ax,az,.3)>0)a.to=","const chk=a.nw||(k+cf)%4===0;a.nw=false;if(chk&&objTop(ax,az,.3)>0)a.to=")
R("if(inB(x,z)||!isLand(x,z)||onRoad(x,z,.1))a.bad=9;else if(!(a.tn>0)&&","if(chk&&(inB(x,z)||!isLand(x,z)||onRoad(x,z,.1)))a.bad=9;else if(chk&&!(a.tn>0)&&")
R("a.bad=0;return}a.w=-1};","a.bad=0;a.nw=true;a.tn=0;return}a.w=-1};")
open(p,'w').write(s)
