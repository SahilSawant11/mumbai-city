p='index.html';s=open(p).read()
def R(a,b,c=1):
    global s
    assert s.count(a)==c,(s.count(a),a[:110]);s=s.replace(a,b)
# smoother reflections and contact shading
R("normalize(vec3((vn(P.xz*3.)-.5)*.025,1.,(vn(P.xz*3.+9.)-.5)*.025))","normalize(vec3((vn(P.xz*2.)-.5)*.02*rk0,1.,(vn(P.xz*2.+9.)-.5)*.02*rk0))")
R("V=normalize(P-uCam),Rr=","V=normalize(P-uCam);float rk0=1.-smoothstep(8.,40.,d);vec3 Rr=")
R("float t=.5+.06*hh(vU*913.);for","float t=.35;for")
R("if(g>0.&&g<t*.55+.6){rc=mix(texture2D(tS,uv).rgb,rc,smoothstep(.85,1.,uv.y));break;}t*=1.27;}","""if(g>0.&&g<t*.55+.6){float lo=t/1.27,hi=t;for(int j=0;j<5;j++){float m=(lo+hi)*.5;q=uPV*vec4(P+Rr*m,1.);uv=q.xy/q.w*.5+.5;if(q.w>ld(uv))hi=m;else lo=m;}rc=mix(texture2D(tS,uv).rgb,rc,smoothstep(.85,1.,uv.y));break;}t*=1.27;}""")
R("an=hh(vU*777.)*3.1416;","an=fract(52.9829*fract(dot(floor(gl_FragCoord.xy),vec2(.06711,.00584))))*.52;")
# foliage: softer light wrap, olive greens
R("k==='Rain'?0x66744f:0x8a9468,vertexColors:true","k==='Rain'?0x78805c:0x8a9468,emissive:0x101a12,vertexColors:true")
# windows: dark glass with sky in it, not red
R("rs2=mix(rs2,uSunCol*.8,.35*smoothstep(.5,1.,dot(rf,uSun)));","rs2=mix(rs2,uSunCol*.7,.4*smoothstep(.93,1.,dot(rf,uSun)));")
R("col=mix(col,vec3(.30,.22,.20)*(uAmb+uSunCol*.3),fr);","col=mix(col,vec3(.34,.31,.29)*(uAmb+uSunCol*.2),fr);")
R("vC*a*uI*vF*(.45+.55*uNight)","vC*a*uI*vF*(.16+.84*smoothstep(0.,.5,uNight))")
# button says what it does
R("walkBtn.setAttribute('aria-pressed','true');","walkBtn.setAttribute('aria-pressed','true');walkBtn.textContent='Exit';")
R("walkBtn.setAttribute('aria-pressed','false');document","walkBtn.setAttribute('aria-pressed','false');walkBtn.textContent='Play as the hero';document")
open(p,'w').write(s)
