# Golden future, spot 1 (Marine Drive). Reads the untouched present-day build, writes future.html beside it
import os
R0='/Users/sahil/mumbai-city/';s=open(R0+'blender/old/index.before-future.html').read();J=lambda n:open(R0+'blender/'+n).read()
def R(a,b,c=1):
    global s
    assert s.count(a)==c,(s.count(a),a[:110]);s=s.replace(a,b)
# --- light and colour
R("lo=mix(vec3(.70,.52,.56),vec3(1.20,.72,.40),w),mi=mix(vec3(.50,.44,.60),vec3(.96,.56,.46),w),hi=mix(vec3(.24,.32,.52),vec3(.42,.40,.54),w*.7),tp=vec3(.10,.20,.38);",
  "lo=mix(vec3(.86,.74,.66),vec3(1.42,.90,.44),w),mi=mix(vec3(.50,.66,.74),vec3(1.06,.80,.56),w),hi=mix(vec3(.22,.47,.64),vec3(.42,.58,.66),w*.8),tp=vec3(.055,.235,.43);")
R("vec3 cs=mix(vec3(.46,.40,.56),vec3(.80,.46,.46),w),cl=mix(vec3(.86,.66,.68),vec3(1.32,.88,.62),w)","vec3 cs=mix(vec3(.56,.64,.74),vec3(.92,.66,.50),w),cl=mix(vec3(1.05,.95,.88),vec3(1.5,1.12,.74),w)")
R("dusk:{zen:0x3a3f94,hor:0xff9a62,fog:0xae929e,sun:0xff8f45,amb:0x67719a,br:0xb9aeb4,rk:0x7a716c}","dusk:{zen:0x2f7fae,hor:0xffc070,fog:0xc2b6a6,sun:0xffac5e,amb:0x7f9bb4,br:0xd2ccc2,rk:0x857d74}")
R("multiplyScalar(1.28-.3*n)","multiplyScalar(1.62-.6*n)")
R("vec3 deep=mix(vec3(.055,.135,.165)","vec3 deep=mix(vec3(.030,.200,.215)")
# --- soft shadows: area-weighted samples instead of hard on/off ones
R("""ns=0.;for(int i=0;i<9;i++){vec2 o=vec2(mod(float(i),3.)-1.,floor(float(i)/3.)-1.)*.9/2048.;ns+=step(a.z-.0005,texture2D(uSh2,a.xy+o).x);}ns/=9.;if(eg<.86)return ns;""",
  """ns=0.;vec2 t=a.xy*2048.-.5,f=fract(t),b=(floor(t)+.5)/2048.;for(int i=0;i<4;i++)for(int j=0;j<4;j++){float wx=i==0?1.-f.x:i==3?f.x:1.,wy=j==0?1.-f.y:j==3?f.y:1.;ns+=wx*wy*step(a.z-.0006,texture2D(uSh2,b+vec2(float(i)-1.,float(j)-1.)/2048.).x);}ns/=9.;if(eg<.86)return ns;""")
R("""fs=0.;for(int i=0;i<4;i++){vec2 o=vec2(i==0||i==2?-.6:.6,i<2?-.6:.6)/2048.;fs+=step(q.z-.0004,texture2D(uSh,q.xy+o).x);}fs=mix(fs*.25,1.""",
  """fs=0.;vec2 t=q.xy*2048.-.5,f=fract(t),b=(floor(t)+.5)/2048.;for(int i=0;i<3;i++)for(int j=0;j<3;j++){float wx=i==0?1.-f.x:i==2?f.x:1.,wy=j==0?1.-f.y:j==2?f.y:1.;fs+=wx*wy*step(q.z-.0005,texture2D(uSh,b+vec2(float(i)-1.,float(j)-1.)/2048.).x);}fs=mix(fs*.25,1.""")
# --- no brush strokes, no ink outlines, no purple wash
R("pk=(far>.5?.0:smoothstep(14.,90.,d)*.50);","pk=0.;")
a=s.index("vec3 X=wp(ud+vec2(uPx.x,0.))-P");b=s.index("  vec3 hz=skyB(normalize(vec3(D.x,.02,D.z))");s=s[:a]+s[b:]
R("k=1.-exp(-pow(d/3400.,1.15)*(.35+.65*hh2))","k=1.-exp(-pow(d/4600.,1.2)*(.35+.65*hh2))")
R("edge*.5);","edge*.07);")
R("c=c*c*(3.-2.*c)*.5+c*.5;","c=c*c*(3.-2.*c)*.30+c*.70;")
R("c=mix(c*mix(vec3(.98,.95,1.05),vec3(.90,.94,1.12),uNight)+vec3(.005,.004,.012),c*vec3(1.05,.99,.92),smoothstep(.12,.62,l));c=mix(vec3(l),c,1.06);",
  "c=mix(c*mix(vec3(.95,1.02,1.05),vec3(.90,.94,1.12),uNight)+vec3(.004,.010,.014),c*vec3(1.04,1.,.94),smoothstep(.10,.60,l));c=mix(vec3(l),c,1.18);")
R("1.-.26*pow(","1.-.14*pow(")
R("*.014;\ngl_FragColor","*.006;\ngl_FragColor")
for f in('patch_future2.py',):
    if os.path.exists(R0+'blender/'+f):exec(J(f))
open(R0+'future.html','w').write(s)
