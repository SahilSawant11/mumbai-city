# marine-drive.html: sea spray drawn as brush-like streaks of water that fly up and fall, instead of big star-shaped cutouts with
# ink outlines (they looked like grey flowers against a sunset). Runs last in md.sh; the bursts themselves (when, where, how
# strong) are still patch_waves.py.
# - Each drop is a thin soft streak, stretched along the way it is moving on screen, so it leans over and falls like water.
# - Drawn see-through without writing depth or alpha: the ink pass reads both, and would outline every drop.
# - More, smaller drops: 640 (200 on phones) instead of 200 (96). No textures, no downloads.
import os
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_spray: expected %d, found %d: %r'%(n,c,a[:90]))
    s=s.replace(a,b)
R("SPN=LITE?96:200,","SPN=LITE?200:640,")
R("float sz=(.22+aS.z*.3)*(1.+age*1.8)*(.7+.5*B.z);","float sz=(.05+aS.z*aS.z*.14)*(.8+.5*B.z);")
R("mv.xy+=(uv-.5)*sz;gl_Position=projectionMatrix*mv;}`,\n        fragmentShader:`uniform vec3 uAmb",
  "vec2 d=(viewMatrix*vec4(v+vec3(0.,-9.2*age,0.),0.)).xy;float l=max(length(d),.01);d/=l;vec2 u=(uv-.5)*sz;mv.xy+=d*u.x*(1.8+min(l,7.)*.6)+vec2(-d.y,d.x)*u.y*.62;gl_Position=projectionMatrix*mv;}`,\n        fragmentShader:`uniform vec3 uAmb")
R("float an=atan(q.y,q.x),r=length(q);if(r>.78+.14*sin(an*5.+vR*20.)+.08*sin(an*9.-vR*13.))discard;\n if(fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233))+vR*7.)*43758.5)>vA)discard;",
  "float r=length(q),al=.8*vA*(1.-smoothstep(.25,1.,r+.22*sin(q.x*9.+vR*30.)*abs(q.y)));if(al<.01)discard;")
R("+vec3(1.,.62,.28)*.10*uNight)*(.82+.18*(1.-r));gl_FragColor=vec4(pow(max(c,vec3(0.)),vec3(2.2)),1.);}`}));\n      m.frustumCulled=false;",
  "+vec3(1.,.62,.28)*.10*uNight)*(1.02+.16*(1.-r));gl_FragColor=vec4(pow(max(c,vec3(0.)),vec3(2.2)),al);}`,\n        transparent:true,depthWrite:false,blending:THREE.CustomBlending,blendSrc:THREE.SrcAlphaFactor,blendDst:THREE.OneMinusSrcAlphaFactor,blendSrcAlpha:THREE.ZeroFactor,blendDstAlpha:THREE.OneFactor}));\n      m.frustumCulled=false;m.renderOrder=6;")
open(P,'w').write(s)
print('patch_spray ok',len(s))
