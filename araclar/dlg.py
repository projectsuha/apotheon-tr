# Apotheon DialoguePipeline XNB okuyucu/yazıcı (sıkıştırmasız XNB)
import struct,sys,os,json
class R:
  def __init__(s,b): s.b=b; s.p=0
  def v7(s):
    r=sh=0
    while True:
      x=s.b[s.p]; s.p+=1; r|=(x&0x7f)<<sh; sh+=7
      if not x&0x80: return r
  def i32(s): v=struct.unpack_from('<i',s.b,s.p)[0]; s.p+=4; return v
  def raw(s,n): v=s.b[s.p:s.p+n]; s.p+=n; return v
def parse(b):
  r=R(b); assert b[:3]==b'XNB' and not b[5]&0xC0; r.p=10
  n=r.v7(); readers=[]
  for _ in range(n):
    l=r.v7(); readers.append(r.raw(l).decode()); r.raw(4)
  assert r.v7()==0
  names=[x.split('[[')[1].split(',')[0] if '[[' in x else x.split('.')[-1] for x in readers]
  def rid(): # nesne başlığı
    t=r.v7(); return None if t==0 else readers[t-1]
  strings=[]  # (alan, başlangıç, bitiş, metin)
  def rstr(field=None):
    st=r.p; t=rid()
    if t is None: s=None
    else:
      assert t.endswith('StringReader'),t; l=r.v7(); s=r.raw(l).decode('utf-8')
    strings.append((field,st,r.p,s)); return s
  def rdict(key,val):
    t=rid()
    if t is None: return
    c=r.i32()
    for _ in range(c): key(); val()
  def rlist(val):
    t=rid()
    if t is None: return
    c=r.i32()
    for _ in range(c): val()
  def obj(fn):
    def f():
      t=rid()
      if t is None: return
      fn()
    return f
  def speech():
    rstr('SpeechLineID'); r.i32(); rstr('Subtitle'); rstr('SoundSource'); r.raw(8); rstr('Animation'); rstr('Command'); r.i32(); rstr('Animation2'); r.raw(8); r.raw(8)
  def branch():
    rstr('DialogueBranchID'); rlist(lambda:rstr('SpeechLineIDs')); rstr('NextHubID')
    rdict(lambda:rstr('ConsKey'),lambda:rstr('ConsVal')); rdict(lambda:rstr('PreKey'),lambda:rstr('PreVal')); rstr('PreviewText')
  def hub():
    rstr('DialogueHubID'); rdict(lambda:r.i32(),lambda:rstr('BranchRef')); rlist(lambda:rstr('Investigate'))
  t=rid(); assert 'DialoguePipeline.Dialogue,' in t or t.endswith('Dialogue, DialoguePipeline, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null]]'),t
  rdict(lambda:rstr('SpeechKey'),obj(speech))
  rdict(lambda:rstr('BranchKey'),obj(branch))
  rdict(lambda:rstr('HubKey'),obj(hub))
  rstr('StartingBranchID'); rstr('VoiceType')
  assert r.p==len(b),(r.p,len(b))
  return strings
def enc_str(s):
  if s is None: return b'\x00'
  d=s.encode('utf-8'); l=len(d); out=bytearray()
  # string tip kimliği: StringReader dizini (3) — orijinal başlıktan kopyalanır
  return d
def rebuild(b,strings,repl):
  # repl: {başlangıç: yeni metin}
  out=bytearray(); last=0
  for field,st,en,s in strings:
    if st in repl:
      out+=b[last:st]; tid=b[st]  # orijinal tip kimliği (string için 0 olamaz)
      assert tid!=0
      d=repl[st].encode('utf-8'); l=len(d); v=bytearray()
      while True:
        x=l&0x7f; l>>=7
        v.append(x|(0x80 if l else 0))
        if not l: break
      out+=bytes([tid])+v+d; last=en
  out+=b[last:]
  struct.pack_into('<I',out,6,len(out))
  return bytes(out)
if __name__=='__main__':
  ok=0
  for d,_,fs in os.walk(sys.argv[1]):
    for f in fs:
      if not f.endswith('.xnb'): continue
      p=os.path.join(d,f); b=open(p,'rb').read()
      if b'DialoguePipeline' not in b[:300]: continue
      try: st=parse(b); ok+=1
      except Exception as e: print('HATA',p,repr(e)[:200])
  print('ayrıştırılan',ok)
