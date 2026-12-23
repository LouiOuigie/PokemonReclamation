# usage: tools/reclamation.py py playtime.py SESSION...  -> the game's own play-time clock beside the frame counter (reads only)
import sys, reclamation as m
for n in sys.argv[1:]:
    emu,_=m.open_target(n)
    with emu:
        sb2=emu.r32('gSaveBlock2Ptr'); print(n,'game clock %d:%02d'%(emu.r16(sb2+0xE),emu.r8(sb2+0x10)),' frames %.2f h'%(emu.frame()/59.7275/3600))
