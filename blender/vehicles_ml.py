# Cars for Marine Lines: same bodies as vehicles.py with real lamp units, quieter chrome and darker alloys
import os
s=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'vehicles.py')).read()
def R(a,b,c=1):
    global s
    assert s.count(a)==c,(s.count(a),a[:80]); s=s.replace(a,b)
R("0xb9bcc4","0x8b8f98")
R("lens((sx*hx,f+.012,zl),(.165,.035,.085),CHROME); lens((sx*(hx+.010),f-.012,zl),(.125,.030,.062),LAMP); lens((sx*(hx-.03),f-.055,zl-.215),(.055,.02,.04),CREAM)",
"""
        if steel: lens((sx*(hx-.01),f+.006,zl),(.104,.030,.104),CHROME); lens((sx*(hx-.01),f-.020,zl),(.080,.022,.080),LAMP); lens((sx*(hx-.01),f-.050,zl-.20),(.045,.015,.026),lin(0xf08a24))
        else:
            lens((sx*(hx+.004),f+.008,zl),(.172,.034,.066),TRIM)
            for q in (-.070,.045): lens((sx*(hx+q),f-.016+(.012 if q>0 else 0),zl+.004),(.044,.016,.040),CHROME); lens((sx*(hx+q),f-.026+(.012 if q>0 else 0),zl+.004),(.032,.012,.030),LAMP)
            lens((sx*(hx-.02),f-.050,zl-.225),(.075,.012,.036),TRIM); lens((sx*(hx-.02),f-.060,zl-.225),(.026,.010,.024),CREAM)""")
R("wheel(sx*(W/2-.085),y,R,.19,CHROME,steel)","wheel(sx*(W/2-.085),y,R,.19,CHROME if steel else lin(0x676b73),steel)")
exec(compile(s,'vehicles_ml','exec'))
