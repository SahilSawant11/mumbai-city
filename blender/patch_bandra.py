R0='/Users/sahil/mumbai-city/';s=open(R0+'blender/old/index.traffic.html').read()
def R(a,b,c=1):
    global s
    assert s.count(a)==c,(s.count(a),a[:110]);s=s.replace(a,b)
# second detailed district
R("for(const[u,v]of[[-1,-1],[1,-1],[1,1],[-1,1]]){const X=u*w/2,Z=v*d/2;q.push(cx+X*c-Z*s,cz+X*s+Z*c)}polys.push([h,2,q])});","for(const[u,v]of[[-1,-1],[1,-1],[1,1],[-1,1]]){const X=u*w/2,Z=v*d/2;q.push(cx+X*c-Z*s,cz+X*s+Z*c)}polys.push([h,2,q])});\n  {const n=polys.length;(C.bb||[]).forEach(b=>polys.push([b[0],b[1],b.slice(2)]));const hb={'Mount Mary Church':9,'Bandra Fort':4.4};for(const k in C.blm||{}){const i=n+C.blm[k];polys[i][0]=hb[k];polys[i][1]=3;LMX.set(i,null)}}")
R("U.uB2.value.set(c0,c1,c2,c3)}\n","U.uB2.value.set(c0,c1,c2,c3);if(M.core2){const A=U.uTex2.value,[d0,d1,d2,d3]=M.core2,B=paint(d0,d1,d2,d3,Math.min(3072,ren.capabilities.maxTextureSize));let on=0;extra.push(()=>{const w=cam.position.z<-5200?1:0;if(w!==on){on=w;U.uTex2.value=w?B:A;U.uB2.value.set(...(w?M.core2:M.core))}})}}\n")
R("if(z<-2200||trees.length>=45000)return;","if(z<-2200&&!inC2(x,z)||trees.length>=45000)return;")
R("  // ---- Street trees: broad canopies","  const inC2=(x,z)=>{const K=M.core2;return!!K&&x>K[0]&&z>K[1]&&x<K[0]+K[2]&&z<K[1]+K[3]};\n  // ---- Street trees: broad canopies")
R("yard.length>14000||q[0]<K[0]||q[0]>K[0]+K[2]||q[1]<K[1]||q[1]>K[1]+K[3])return;","yard.length>20000||!inC2(q[0],q[1])&&(q[0]<K[0]||q[0]>K[0]+K[2]||q[1]<K[1]||q[1]>K[1]+K[3]))return;")
R("inC=(x,z)=>!M.core||(","inC=(x,z)=>!M.core||inC2(x,z)||(")
R("city.json?v=5","city.json?v=7");R("landmarks.json?v=9","landmarks.json?v=11")
R("let colaba=null,","let bandra=null,colaba=null,")
R("    stationBuild=(solid,walkMat)=>{",open(R0+'blender/bandra.js').read()+"    stationBuild=(solid,walkMat)=>{")
R("solid(1533,5311,.6623,4.6,7,23.5,13)}}","solid(1533,5311,.6623,4.6,7,23.5,13)}if(bandra&&C.bb)bandra(solid,walkMat,plate,lod,stream,treeM(),isLand,inB,onRoad)}")
# menu, names
R("  ['Whole city','संपूर्ण शहर',","  ['Bandra','वांद्रे',L(19.0386,72.8158,46),L(19.0450,72.8200,14),[19.042038,72.819278],[19.03593,72.81706],0,0,1],\n  ['Whole city','संपूर्ण शहर',")
R("['मरीन ड्राइव्ह','Marine Drive',18.9430,72.8236],","['वांद्रे किल्ला','Bandra Fort',19.0422,72.8189],['बँडस्टँड','Bandstand',19.0470,72.8198],['बँडस्टँड','Bandstand',19.0505,72.8214],['बँडस्टँड','Bandstand',19.0540,72.8228],['माउंट मेरी','Mount Mary',19.0466,72.8226],['हिल रोड','Hill Road',19.0530,72.8275],['कार्टर रोड','Carter Road',19.0595,72.8224],['मरीन ड्राइव्ह','Marine Drive',18.9430,72.8236],",1)
R("about 7,000 buildings","about 9,000 buildings")
# title page fits a phone held sideways, stop names never touch
R("@media(prefers-reduced-motion:reduce)","@media(max-height:520px){#hud{left:16px;top:12px;width:300px}#hud .board{padding:9px 16px 8px}#hud .board p{display:none}h1{font-size:25px}h1 span{font-size:34px}#hud .go{margin-top:8px;min-height:48px}#bar{padding-top:8px}.line button{min-height:58px;flex-basis:74px}.credit{font-size:11px}}\n@media(prefers-reduced-motion:reduce)")
R("flex:1 0 66px","flex:1 0 63px");R("gap:4px 36px","gap:4px 22px");R("width:150px;height:12px","width:104px;height:12px")
R("text-align:center;font-size:14px;line-height:1.15;min-height:70px","text-align:center;font-size:13px;line-height:1.15;min-height:70px");R(".line small{font-size:13px",".line small{font-size:12px")
open(R0+'index.html','w').write(s)
