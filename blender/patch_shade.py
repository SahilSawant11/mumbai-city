# marine-drive.html: walls, sea, road, far city and landmarks skip work that is multiplied by nothing. Runs last in md.sh.
# Same picture: a frozen frame drawn with the old and the new shaders matched on every pixel (roof, street; see HANDOVER.md).
# Shadow look-ups are skipped on faces turned away from the sun, sea ripples and foam past where they fade out, road wear where there is
# no patch or paint, and glass and edge effects where there is no glass or edge. Only noise and shadow maps are skipped, never a picture
# that needs its neighbours to pick a size (foam reads the land map, but only fades to nothing at the cut).
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P=ROOT+'/marine-drive.html'; s=open(P).read()
def R(a,b,n=1):
    global s
    c=s.count(a)
    if c!=n: raise SystemExit('patch_shade: expected %d, found %d: %r'%(n,c,a[:100]))
    s=s.replace(a,b)
# wall: no shadow look-up facing away
R('sh=d<45.?min(shF(vW+g0*.2),softS(vW+g0*.5,vec2(br*2.))):softS(vW+g0*.6,vec2(br*2.4)),s=smoothstep(-.12,.55,nd)*sh;',
  'sh=nd<=-.12?1.:d<45.?min(shF(vW+g0*.2),softS(vW+g0*.5,vec2(br*2.))):softS(vW+g0*.6,vec2(br*2.4)),s=smoothstep(-.12,.55,nd)*sh;')
# wall: hatching only in dusk shade
R('float ht=smoothstep(.62,.86,vn(vec2(s0.x*.9+s0.y*.9,(s0.y-s0.x)*5.5)))*(1.-s)*(1.-uDay);',
  'float hk=(1.-s)*(1.-uDay),ht=hk>0.?smoothstep(.62,.86,vn(vec2(s0.x*.9+s0.y*.9,(s0.y-s0.x)*5.5)))*hk:0.;')
# wall: sky mirror only on glass
R('if(row>-.5){vec3 R=reflect(-V,n);',
  'if(row>-.5&&gl+gs+lit>0.){vec3 R=reflect(-V,n);')
# wall: worn edge noise only at edges
R('ed=(1.-smoothstep(0.,w,e))*smoothstep(.45,.7,vn(wq*vec2(.7,2.)+seed))*(1.-smoothstep(120.,420.,d));',
  'ed=(1.-smoothstep(0.,w,e))*(1.-smoothstep(120.,420.,d))*(1.-uDay);if(ed>0.)ed*=smoothstep(.45,.7,vn(wq*vec2(.7,2.)+seed));')
# wall: worn edge day factor moved
R(',ed*mix(.16,.34,s)*(1.-.6*uNight)*(1.-uDay));',
  ',ed*mix(.16,.34,s)*(1.-.6*uNight));')
# sea: ripples stop where they fade out
R('n2=vn(b)+.5*vn(b*2.3+3.),n3=vn(b*3.7+vec2(uT*.3,0.)),fa=1.-smoothstep(40.,520.,dist),',
  'fa=1.-smoothstep(40.,520.,dist),n2=fa>0.?vn(b)+.5*vn(b*2.3+3.):.75,')
# sea: small ripples, part 2
R('fb=1.-smoothstep(300.,4000.,dist);\nvec3 N=',
  'fb=1.-smoothstep(300.,4000.,dist),n3=vn(b*3.7+vec2(uT*.3,0.));\nvec3 N=')
# sea: swell only where it shows
R('vec3 SW=swell(vW.xz);N=normalize(N+',
  'vec3 SW=dist<1100.?swell(vW.xz):vec3(0.);N=normalize(N+')
# sea: foam only near
R('{float sa=.08+.55*uWnd.z,hn=SW.x*vSf/(1.25*sa),fd=1.-smoothstep(70.,230.,dist),c0=lnd(vW.xz),sh=0.;',
  'if(dist<230.){float sa=.08+.55*uWnd.z,hn=SW.x*vSf/(1.25*sa),fd=1.-smoothstep(70.,230.,dist),c0=lnd(vW.xz),sh=0.;')
# sea: foam only near, part 2
R('*(1.-.75*mdK(vW.xz)));c*=1.-.18*mdK(vW.xz);}',
  '*(1.-.75*mdK(vW.xz)));}c*=1.-.18*mdK(vW.xz);')
# road: patch edges only on patches
R('float ed=min(ee.x,ee.y)+(vn(p*6.)-.5)*.08,pt=step(.76,hs(ce+3.));\n    c=mix(c,vec3(.25,.25,.252)*(.9+.2*vn(p*30.)),pt*smoothstep(0.,.06,ed)*.65);c*=1.-.22*pt*smoothstep(.06,.0,abs(ed));',
  'float pt=step(.76,hs(ce+3.));if(pt>0.){float ed=min(ee.x,ee.y)+(vn(p*6.)-.5)*.08;\n    c=mix(c,vec3(.25,.25,.252)*(.9+.2*vn(p*30.)),smoothstep(0.,.06,ed)*.65);c*=1.-.22*smoothstep(.06,.0,abs(ed));}')
# road: oil stains only mid-lane
R('c*=1.-.15*smoothstep(.5,.0,lf)*smoothstep(.35,.7,f4(vec2(u*.12,q*3.)));',
  'if(lf<.5)c*=1.-.15*smoothstep(.5,.0,lf)*smoothstep(.35,.7,f4(vec2(u*.12,q*3.)));')
# road: paint wear only on paint
R('c=mix(c,vec3(.74,.73,.69),mk*fa*.9*mix(',
  'if(mk*fa>0.)c=mix(c,vec3(.74,.73,.69),mk*fa*.9*mix(')
# far city: no shadow look-up facing away
R('uSunCol*max(dot(Nb,uSun),0.)*1.5*shF(vW+vN*.14);',
  'uSunCol*(dot(Nb,uSun)>0.?dot(Nb,uSun)*1.5*shF(vW+vN*.14):0.);')
# far city: glass tower noise only on glass
R('col=mix(col,mix(uAmb*1.2,uSunCol*.6+uAmb,.3+.4*vn(vW.xz*.02+v*.02)),gl*win*(1.-on)*.65);',
  'if(gl*win>0.)col=mix(col,mix(uAmb*1.2,uSunCol*.6+uAmb,.3+.4*vn(vW.xz*.02+v*.02)),gl*win*(1.-on)*.65);')
# landmarks: no shadow look-up facing away
R('float s1=smoothstep(-.12,.55,dot(n,normalize(uSun)))*shF(vW+n*.42),',
  'float s1=smoothstep(-.12,.55,dot(n,normalize(uSun)));if(s1>0.)s1*=shF(vW+n*.42);float ')
# sea-front: shadow look-up later
R(',sh=shF(vW+N*.14+vec3(0.,.04,0.)),fy=',
  ',sh=0.,fy=')
# sea-front: shadow look-up on glass
R('// glass: a furnished room',
  'sh=shF(vW+N*.14+vec3(0.,.04,0.));// glass: a furnished room')
# sea-front: shadow look-up only in sun
R('float nl=max(dot(N,S),0.),oc=',
  'float nl=max(dot(N,S),0.);if(nl>0.)sh=shF(vW+normalize(vN)*.14+vec3(0.,.04,0.));float oc=')
open(P,'w').write(s); print('patch_shade ok',len(s))
