R0='/Users/sahil/mumbai-city/';s=open(R0+'blender/old/index.before-hills.html').read()
def R(a,b,c=1):
    global s
    assert s.count(a)==c,(s.count(a),a[:110]);s=s.replace(a,b)
R("return 50*sm(k1)*(1-.35*t)+32*sm(k2)};","return 50*sm(k1)*(1-.35*t)+32*sm(k2)+(DEM&&z<-8100?demH(x,z):0)};")
R("const hgt=(x,z)=>{","""// Bandra: real ground heights on a 40 m grid
let DEM=null;const demH=(x,z)=>{const D=DEM,a=(x-D.x)/D.s,b=(z-D.z)/D.s,i=Math.floor(a),j=Math.floor(b);if(i<0||j<0||i>D.w-2||j>D.h-2)return 0;const f=a-i,g=b-j,k=j*D.w+i,v=D.v;return((v[k]*(1-f)+v[k+1]*f)*(1-g)+(v[k+D.w]*(1-f)+v[k+D.w+1]*f)*g)*.1};
const hgt=(x,z)=>{""")
R("  const M=C.meta,WX=M.x1-M.x0","  DEM=C.dem||null;const M=C.meta,WX=M.x1-M.x0")
R("const gg=new THREE.PlaneGeometry(WX,WZ,300,540).rotateX(-Math.PI/2).translate((M.x0+M.x1)/2,0,(M.z0+M.z1)/2);","""const cuts=(a,b,c,d)=>{const o=[],f=(p,q,s)=>{const n=Math.max(1,Math.round((q-p)/s));for(let i=0;i<n;i++)o.push(p+(q-p)*i/n)};f(a,c,38.7);f(c,d,14);f(d,b,38.7);o.push(b);return o},gX=cuts(M.x0,M.x1,-560,1640),gZ=cuts(M.z0,M.z1,M.z0+30,-8180);
  const gg=new THREE.PlaneGeometry(1,1,gX.length-1,gZ.length-1);{const p=gg.attributes.position,u=gg.attributes.uv,w=gX.length;for(let i=0;i<p.count;i++){const x=gX[i%w],z=gZ[i/w|0];p.setXYZ(i,x,0,z);u.setXY(i,(x-M.x0)/WX,1-(z-M.z0)/WZ)}}""")
R("city.json?v=7","city.json?v=9");R("land.png?v=2","land.png?v=3");R("landmarks.json?v=11","landmarks.json?v=12")
# trains carry on to Bandra and Khar
R("chain=(i,j,d,used)=>{const P=[];let len=0,g=0;while(len<9000&&g++<60)","chain=(i,j,d,used,far)=>{const P=[];let len=0,g=0;while(len<far&&g++<120)")
R("c=chain(i,j,d,u);","c=chain(i,j,d,u,tx<1000?17600:9000);")
R("const RK=5,","const RK=8,")
R("['दादर','Dadar',19.0186,72.8430],['छत्र","['दादर','Dadar',19.0186,72.8430],['माटुंगा रोड','Matunga Road',19.0283,72.8466],['माहीम','Mahim',19.0405,72.8467],['वांद्रे','Bandra',19.0547,72.8406],['खार रोड','Khar Road',19.0698,72.8401],['छत्र")
# Bandra scene
R("const PRS=[[[336,-9314]","const PRS=[[[204,-11213],[210,-11183],[218,-11157],[227,-11133],[238,-11115],[281,-11041],[293,-10999],[288,-10991],[292,-10945],[283,-10916],[266,-10875],[258,-10825],[259,-10808],[273,-10758],[284,-10717],[291,-10698],[312,-10623],[324,-10563],[324,-10529],[314,-10476],[301,-10434],[266,-10363],[246,-10273],[235,-10249],[205,-10108],[205,-10085],[218,-10039]],[[336,-9314]")
R("RK.push([q[0]+(rr()-.5)*5,-.25+rr()*.35-Math.max(0,-u-14)*.03,q[1]+(rr()-.5)*5,s]);","RK.push([q[0]+(rr()-.5)*5,-.25+rr()*.35-Math.max(0,-u-14)*.03,q[1]+(rr()-.5)*5,s*(li?1:1.15),li===0&&rr()<.62]);")
R("rm.setColorAt(i,cc.set(pk([0x3b3536,0x46403f,0x4f4744,0x35302f])))","const g=RK[i][4];if(g){o.scale.set(s*.95,s*1.7,s*.95);o.updateMatrix();rm.setMatrixAt(i,o.matrix)}rm.setColorAt(i,cc.set(pk(g?[0x3f5a2c,0x4a6a33,0x35502a]:[0x3b3536,0x46403f,0x4f4744,0x35302f])))")
R("lmPut('MountMary',278,.5,-8466);for(const z of[-8475.1,-8451.8])solid(249.8,z,0,2.8,2.8,16);","const CY=hgt(278,-8466)+.5;lmPut('MountMary',278,CY,-8466);for(const z of[-8475.1,-8451.8])solid(249.8,z,0,2.8,2.8,CY+15.5);")
R("push({x:239.5,y:.5,z:-8479+i*4.1,","push({x:239.5,y:hgt(239.5,-8479+i*4.1)+.5,z:-8479+i*4.1,")
R("for(let i=0;i<16;i++)S.push([241.5+rr()*3,-8480+rr()*30,rr()*6.3,.5]);","for(let i=0;i<16;i++){const x=241.5+rr()*3,z=-8480+rr()*30;S.push([x,z,rr()*6.3,hgt(x,z)+.5])}\n"+open(R0+'blender/hills.js').read())
R("for(const c of[q=>q[1]<-8300,q=>q[1]>=-8300])people(","for(const c of[q=>q[1]<-9950,q=>q[1]>=-9950&&q[0]>1600,q=>q[1]>=-9950&&q[0]<=1600&&q[1]<-8640,q=>q[1]>=-8640&&q[1]<-8300,q=>q[1]>=-8300])people(")
R("['कार्टर रोड','Carter Road',19.0595,72.8224],","['कार्टर रोड','Carter Road',19.0610,72.8222],['कार्टर रोड','Carter Road',19.0650,72.8228],['कार्टर रोड','Carter Road',19.0695,72.8226],['पाली हिल','Pali Hill',19.0675,72.8276],['पाली हिल','Pali Hill',19.0640,72.8285],['खार','Khar',19.0700,72.8360],['वांद्रे स्टेशन','Bandra Station',19.0551,72.8398],")
R("about 9,000 buildings","about 11,000 buildings");R("OpenStreetMap contributors</a>.","OpenStreetMap contributors</a>; Bandra’s hills from NASA SRTM via Mapzen terrain tiles.")
R("  ['Whole city','संपूर्ण शहर',","  ['Bandra Station','वांद्रे स्टेशन',L(19.05475,72.83945,17),L(19.0551,72.84018,6),[19.055008,72.840013],[19.055048,72.840146],0,0,1],\n  ['Whole city','संपूर्ण शहर',")
R("const hb={'Mount Mary Church':9,'Bandra Fort':4.4}","const hb={'Mount Mary Church':9,'Bandra Fort':4.4,'Bandra Station':.05}")
R("if(hd<.75&&(k.pu>0||","if(k.zz>2.5&&o.c!==k.c&&(k.dir>0?k.s:k.c.len-k.s)<16&&(o.dir>0?o.c.len-o.s:o.s)<16)continue;if(hd<.75&&(k.pu>0||")
R("landmarks.json?v=12","landmarks.json?v=13")
open(R0+'index.html','w').write(s)
