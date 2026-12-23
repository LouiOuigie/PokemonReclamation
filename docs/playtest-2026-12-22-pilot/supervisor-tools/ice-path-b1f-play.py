# Plays the pushes in session 'icet': tools/reclamation.py py ice-path-b1f-play.py CBDA ABCD
import runpy,os
globals().update(runpy.run_path(os.path.join(os.path.dirname(__file__),'ice-path-b1f-boulders.py')))
import sys
import reclamation as m
emu,_=m.open_target('icet'); pair=dict(zip('ABCD',H)); log=[]
with emu:
    import io,contextlib
    def run(*l):
        with contextlib.redirect_stdout(io.StringIO()):
            for x in l: m.emu_run_line(emu,x,'b')
    def st():
        a=emu.addr('gObjectEvents'); bs=set(); p=None
        for i in range(16):
            o=a+i*0x24
            if emu.r8(o)&1:
                v=emu.r32(o+0x10); c=((v&0xffff)-7,(v>>16)-7)
                if emu.r8(o+8)==255: p=c
                elif emu.r8(o+5)==G: bs.add(c)
        s1=emu.r32('gSaveBlock1Ptr'); return emu.r16(s1+4),p,frozenset(bs)
    import re
    G=int(re.search(r'OBJ_EVENT_GFX_PUSHABLE_BOULDER\s+(\d+)',open('game/include/constants/event_objects.h').read())[1])
    run('setflag FLAG_CHEAT_REPEL'); left=sys.argv[2]
    for n in sys.argv[1]:
        run('setflag FLAG_SYS_USE_STRENGTH'); b=B[n]; A=B['A']; done=[]; steps=0
        others={B[x] for x in left if x not in ('A',n)}
        while b!=pair[n]:
            _,p,bs=st(); o=plan(p,left,n,pair[n],A,b)
            if not o: print('no plan',n,p,b,A); raise SystemExit
            for d,P,t,c in o:
                run('walk '+d.upper()+' 1',*(['frames 40'] if P else [])); steps+=1
                _,p2,bs=st()
                if P:
                    x=(t[0]+D[d][0],t[1]+D[d][1])
                    if t in bs and x not in bs: break          # only turned: plan again
                    if t==b: b=x; done.append((d,'P',t,None))
                    else: A=x; print('   middle boulder',d)
                    break
                if p2!=t: break
            else: break
            _,p,bs=st()
            if A!=B['A'] and A not in bs: A=B['A']
            if b!=pair[n] and b!=B[n] and b not in bs: print('   it went back'); b=B[n]
            if steps>400: print('too long'); raise SystemExit
        run('frames 90'); left=left.replace(n,''); print('dropped',n,'steps',steps,pushes(done),'| still seen',sorted(st()[2]),'player',st()[1],flush=True)
    run('savestate icet-after.ss')
