p='index.html';s=open(p).read()
def R(a,b,c=1):
    global s
    assert s.count(a)==c,(s.count(a),a[:110]);s=s.replace(a,b)
R("fragmentShader:`uniform vec3 uSun,uSunCol,uAmb,uFog;uniform float uNight,uFogD;varying vec3 vW,vN,vC;varying vec2 vUV,vB;","fragmentShader:`uniform vec3 uSun,uSunCol,uAmb,uFog,uZen;uniform float uNight,uFogD;varying vec3 vW,vN,vC;varying vec2 vUV,vB;")
R("dusk:{zen:0x2c62b4,hor:0xffc08a,fog:0x93a0c4,sun:0xffb06a,amb:0x6f80ad,","dusk:{zen:0x31549c,hor:0xffa968,fog:0xb79cb0,sun:0xff9d52,amb:0x6c78a8,")
R("new THREE.Vector3(-.80,.50,.42)","new THREE.Vector3(-.84,.40,.42)")
R("k==='Rain'?0x93a66e:0xa8b482","k==='Rain'?0x66744f:0x8a9468")
R("float t=.5+.35*hh(vU*913.);for","float t=.5+.06*hh(vU*913.);for")
R("t*=1.36;}","t*=1.27;}"); R("for(int i=0;i<18;i++){vec4 q=uPV","for(int i=0;i<24;i++){vec4 q=uPV")
open(p,'w').write(s)
