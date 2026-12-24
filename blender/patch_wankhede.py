# marine-drive.html: Wankhede looks real inside and shows when a match is on (blender/real_wankhede.js). Run last (blender/md.sh does).
# Model colours (seats in blue, green and grey, striped grass, dark board frame) are in blender/wankhede.py.
# Here: the page's landmark shader gives Wankhede's grass long mown stripes with little mottle (it was a bright, blotchy checker under the
# lights); the crowd is in real kit colours, mostly blue shirts, not confetti; the crowd fills for match nights only (uWkF, set by
# real_wankhede.js) instead of by the light; the players only take the field on match nights; and the crowd's roar is heard near the ground.
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_wankhede: expected %d, found %d: %r'%(n,c,a[:100]))
    s=s.replace(a,b)
# grass: stripes 8.7 m wide across the ground, near Wankhede only (the green seats would otherwise get the grass look too)
R("if(lf<.5&&vI<.5)c=(c*1.5+vec3(.035,.045,.015))*(.72+.56*vn(vW.xz*7.+vW.y*5.))*det(tGr,(wl>.5?vec2(al,vW.y):vW.xz)/1.3,.39,.4);",
  "if(lf<.5&&vI<.5){if(vW.y<1.6&&length(vW.xz-vec2(611.,3439.))<72.){float sp=step(.5,fract((vW.x-611.)/8.7));c=(c*1.08+vec3(.02,.03,.01))*(.95+.06*vn(vW.xz*1.1))*mix(vec3(1.),det(tGr,vW.xz/1.3,.39,.4),.3)*(.9+.14*sp);}"
  "else c=(c*1.5+vec3(.035,.045,.015))*(.72+.56*vn(vW.xz*7.+vW.y*5.))*det(tGr,(wl>.5?vec2(al,vW.y):vW.xz)/1.3,.39,.4);}")
# the crowd: real colours, and it fills for the match, not for the dark
R("c*=.82+.3*smoothstep(-.2,.2,p.x);","c=mix(vec3(dot(c,vec3(.3,.59,.11))),c,.6)*.8;if(k<.58)c=mix(c,vec3(.07,.2,.5),.45);c*=.82+.3*smoothstep(-.2,.2,p.x);")
R("uniform float uT,uNight;varying vec3 vW;varying vec2 q;varying vec4 vS;varying float up;","uniform float uT,uNight,uWkF;varying vec3 vW;varying vec2 q;varying vec4 vS;varying float up;")
R("float full=mix(.34,.965,smoothstep(.25,.7,uNight))","float full=uWkF")
# the match itself only on match nights
R("(g.big||nt<.62)","(g.big?!self.WKM||self.WKM.on>.5:nt<.62)")
R("// The crowd at Wankhede: one seat",open(ROOT+'/blender/real_wankhede.js').read()+"\n  // The crowd at Wankhede: one seat")
# the crowd's roar: two noise layers near the ground, swelling now and then, only while the stands are full
R("rail=null,voices=[],chat=null,","rail=null,voices=[],chat=null,stad=null,stad2=null,swell=0,")
R("    }catch(_){ok=false;x=null;return}\n    if(x.state==='suspended')x.resume()};",
  "      stad=loop(NP,'bandpass',900,.5);stad2=loop(NB,'lowpass',420);\n    }catch(_){ok=false;x=null;return}\n    if(x.state==='suspended')x.resume()};")
R("to(chat.gain,Math.min(.5,(.55*LF.p*prom+.12*LF.w)*gnd),.5)};",
  "to(chat.gain,Math.min(.5,(.55*LF.p*prom+.12*LF.w)*gnd),.5);\n"
  "    // Wankhede's crowd on match nights: a roar that grows as you get close, swelling as if for a boundary every half a minute or so\n"
  "    if(stad){const W=self.WKM,f=W?W.fill:0,dx=611-c.x,dz=3439-c.z,d=Math.hypot(dx,dz),k=f*Math.exp(-Math.max(0,d-70)/150);if(R()<st/30)swell=1;swell=Math.max(0,swell-st/5);\n"
  "      const v=k*(.12+.2*swell*swell)*(.4+.6*air);to(stad.g.gain,v,.4);to(stad2.g.gain,v*.8,.5);to(stad.f.frequency,Math.min(dull(d),800+500*swell),.4);if(stad.p&&d>40)to(stad.p.pan,side(dx,dz),.4)}};")
open(P,'w').write(s); print('patch_wankhede ok',len(s))
