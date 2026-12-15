import struct,sys
def v7(b,p):
  r=s=0
  while True:
    x=b[p];p+=1;r|=(x&0x7f)<<s;s+=7
    if not x&0x80: return r,p
for f in sys.argv[1:]:
  b=open(f,'rb').read(); assert b[:3]==b'XNB'; flags=b[5]; size=struct.unpack('<I',b[6:10])[0]
  assert size==len(b),(size,len(b)); assert not flags&0xC0
  p=10; n,p=v7(b,p); rd=[]
  for _ in range(n):
    l,p=v7(b,p); rd.append(b[p:p+l].decode()); p+=l+4
  sh,p=v7(b,p); assert sh==0
  i,p=v7(b,p); assert 'SpriteFontReader' in rd[i-1]
  i,p=v7(b,p); assert 'Texture2DReader' in rd[i-1]
  fmt,w,h,mips,ds=struct.unpack('<iIIII',b[p:p+20]); p+=20; assert ds==w*h*4 and fmt==0, (fmt,w,h,ds); p+=ds
  def lst(kind,sz):
    global p
    i,p=v7(b,p); assert kind in rd[i-1],rd[i-1]; c=struct.unpack('<I',b[p:p+4])[0]; p+=4
    out=[b[p+k*sz:p+(k+1)*sz] for k in range(c)] if sz else None
    return c,out
  cg,_=lst('Rectangle',16); p+=16*cg
  cc,_=lst('Rectangle',16); p+=16*cc
  # char list: chars are UTF-8 encoded
  i,p=v7(b,p); assert 'System.Char' in rd[i-1]; cn=struct.unpack('<I',b[p:p+4])[0]; p+=4
  chars=[]
  for _ in range(cn):
    x=b[p]; l=1 if x<0x80 else 2 if x<0xE0 else 3; chars.append(b[p:p+l].decode()); p+=l
  ls,hs=struct.unpack('<if',b[p:p+8]); p+=8
  ck,_=lst('Vector3',12); p+=12*ck
  hasdef=b[p]; p+=1
  if hasdef: p+=1
  assert p==len(b),(p,len(b))
  assert cg==cc==cn==ck==107
  assert chars==sorted(chars,key=ord)
  print(f.split('/')[-1],'OK',w,'x',h,'chars',cn,''.join(chars[95:]),'lineSpacing',ls,'spacing',hs,'default',hasdef)
