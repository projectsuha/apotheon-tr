import struct,sys
def info(p):
    b=open(p,'rb').read(); pe=struct.unpack_from('<I',b,0x3c)[0]
    mach,nsec=struct.unpack_from('<HH',b,pe+4); opt=pe+24; magic=struct.unpack_from('<H',b,opt)[0]
    sub=struct.unpack_from('<H',b,opt+68)[0]; dllch=struct.unpack_from('<H',b,opt+70)[0]
    dd=opt+96; dirs=[struct.unpack_from('<II',b,dd+8*i) for i in range(16)]
    secs=[]; so=opt+struct.unpack_from('<H',b,pe+20)[0]
    for i in range(nsec):
        n=b[so+40*i:so+40*i+8].rstrip(b'\0').decode(); vs,va,rs,rp=struct.unpack_from('<IIII',b,so+40*i+8); secs.append((n,va,vs,rp,rs))
    def off(rva):
        for n,va,vs,rp,rs in secs:
            if va<=rva<va+max(vs,rs): return rva-va+rp
    cli=off(dirs[14][0]); flags=struct.unpack_from('<I',b,cli+16)[0]; rt=struct.unpack_from('<HH',b,cli+4)
    print(p,'mach',hex(mach),'magic',hex(magic),'subsys',sub,'dllch',hex(dllch),'cliflags',hex(flags),'rt',rt,'res',dirs[2],'secs',[(s[0],s[2]) for s in secs])
for p in sys.argv[1:]: info(p)
