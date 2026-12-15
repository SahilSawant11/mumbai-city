# Dense painted block behind Marine Drive. Reads the untouched present-day build, writes block.html
R0='/Users/sahil/mumbai-city/';s=open(R0+'blender/old/index.before-future.html').read();J=lambda n:open(R0+'blender/'+n).read()
def R(a,b,c=1):
    global s
    assert s.count(a)==c,(s.count(a),a[:110]);s=s.replace(a,b)
F=J('patch_future.py');exec(F[F.index('# --- soft shadows'):F.index('# --- no brush strokes')])
F2=J('patch_future2.py');exec('\n'.join(l for l in F2.split('\n') if 'ig.instanceCount=N' in l or 'smoothstep(.006,.001' in l))
R('new THREE.Vector3(-.84,.40,.42)','new THREE.Vector3(-.80,.25,.54)')
# light: coral sun, indigo shade, violet-to-peach sky
R("lo=mix(vec3(.70,.52,.56),vec3(1.20,.72,.40),w),mi=mix(vec3(.50,.44,.60),vec3(.96,.56,.46),w),hi=mix(vec3(.24,.32,.52),vec3(.42,.40,.54),w*.7),tp=vec3(.10,.20,.38);",
  "lo=mix(vec3(.78,.50,.56),vec3(1.45,.74,.36),w),mi=mix(vec3(.46,.40,.66),vec3(1.10,.52,.44),w),hi=mix(vec3(.20,.27,.56),vec3(.46,.36,.60),w*.8),tp=vec3(.085,.16,.40);")
R("dusk:{zen:0x3a3f94,hor:0xff9a62,fog:0xae929e,sun:0xff8f45,amb:0x67719a,","dusk:{zen:0x3a44a0,hor:0xff9a62,fog:0xa98aa6,sun:0xff8c48,amb:0x5f68a4,")
R("multiplyScalar(1.28-.3*n)","multiplyScalar(1.35-.4*n)")
R("pk=(far>.5?.0:smoothstep(14.,90.,d)*.50);","pk=(far>.5?.0:smoothstep(90.,400.,d)*.12);")
R("edge*.5);","edge*.22);")
R("c=c*c*(3.-2.*c)*.5+c*.5;","c=c*c*(3.-2.*c)*.45+c*.55;")
R("c=mix(vec3(l),c,1.06);","c=mix(vec3(l),c,1.05);")
R("  const LMI={};for(const k in (C.lm||{}))","  const topSet=new Map();\n"+J('block_row.js')+"  const LMI={};for(const k in (C.lm||{}))")
R("  C.f.forEach(([h,cx,cz,w,d,a])=>{if(","  C.f.forEach(([h,cx,cz,w,d,a])=>{if(cx>440&&cx<1330&&cz>1960&&cz<2800||")
R("  // Mumbai locals: rakes run along",J('block_build.js')+"  // Mumbai locals: rakes run along")
R("['Whole city','संपूर्ण शहर',L(18.8650,72.7750,3200),L(18.9650,72.8250,0)]],START=6;","['Whole city','संपूर्ण शहर',L(18.8650,72.7750,3200),L(18.9650,72.8250,0)],\n  ['Girgaon','गिरगाव',L(18.9506,72.8302,120),L(18.9484,72.8262,62),[SPA,SPO],[SFA,SFO],0,0,1]],START=13;")
R("const HERE=[","const HERE=[['गिरगाव','Girgaon',18.9496,72.8283],['गिरगाव','Girgaon',18.9475,72.8290],['गिरगाव','Girgaon',18.9485,72.8260],['गिरगाव','Girgaon',18.9513,72.8285],")
R("const s=world.spawn;hero.position.set(s[0],hgt(s[0],s[1])+.5,s[1]);walk.yaw=s[2]}","const[,,,,[a,o],[fa,fo]]=VW[START],p=L(a,o),f=L(fa,fo);bodyY=1e9;hero.position.set(p.x,gAt(p.x,p.z),p.z);walk.yaw=Math.atan2(f.x-p.x,f.z-p.z)}")
la=lambda z:str(round(18.97-z/110574,6));lo=lambda x:str(round(72.82+x/(111320*__import__('math').cos(__import__('math').radians(18.97))),6))
SP=(979.4,2149.3,768,2362)  # rooftop start and where to look
s=s.replace('[SPA,SPO]','['+la(SP[1])+','+lo(SP[0])+']').replace('[SFA,SFO]','['+la(SP[3])+','+lo(SP[2])+']')
open(R0+'block.html','w').write(s)
