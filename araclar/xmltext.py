# Apotheon XML metinleri: çıkarma ve uygulama (dosyanın geri kalanı bayt bayt korunur)
import re,os,sys,json,html
TOK=re.compile(r'<!--.*?-->|<\?.*?\?>|<(/?)([\w:.-]+)((?:[^>"\']|"[^"]*"|\'[^\']*\')*?)(/?)>',re.S)
def rules(rel,path):
  r=rel.replace('\\','/'); p=path; last=p[-1]
  if r.endswith('Settings/Singleplayer.xml'):
    return (len(p)>=2 and p[-2]=='Map' and last=='Name') or (len(p)>=2 and p[-2]=='WorldmapSection' and last in('DisplayName','Description'))
  if r.endswith('Settings/Objectives.xml'):
    return (len(p)>=2 and p[-2]=='Objective' and last in('Description','HelpText')) or last in('ConsoleMessage','ConsoleMessageObjectiveText')
  if r.endswith('Settings/Misc.xml'):
    return last=='string' and len(p)>=2 and p[-2] in('Tips','KeyboardTips','PS4Tips','GamepadTips')
  if '/GameObjects/' in '/'+r:
    return len(p)==2 and last in('Displayname','DisplaynamePlural','ItemInfo','Signature')
  if '/Characters/' in '/'+r:
    return (len(p)==2 and last in('Name','ClassDescription')) or last=='Text'
  return False
def scan(raw,rel):
  out=[]; stack=[]; pend=None
  for m in TOK.finditer(raw):
    s=m.group(0)
    if s.startswith('<!--') or s.startswith('<?'): pend=None; continue
    close,tag,_,selfc=m.group(1),m.group(2),m.group(3),m.group(4)
    if selfc: pend=None; continue
    if not close:
      stack.append(tag); pend=(tag,m.end()); continue
    if pend and pend[0]==tag:
      a,b=pend[1],m.start(); txt=raw[a:b]
      if '<' not in txt and rules(rel,tuple(stack)) and re.search('[A-Za-z]',txt):
        out.append((a,b,html.unescape(txt)))
    pend=None
    if stack and stack[-1]==tag: stack.pop()
  return out
def read(p):
  b=open(p,'rb').read(); bom=b.startswith(b'\xef\xbb\xbf'); return b,bom,b.decode('utf-8-sig')
if __name__=='__main__':
  cmd,root=sys.argv[1],sys.argv[2]
  if cmd=='extract':
    rows=[]
    for d,_,fs in sorted(os.walk(root)):
      for f in sorted(fs):
        if not f.endswith('.xml'): continue
        p=os.path.join(d,f); rel=os.path.relpath(p,root); b,bom,raw=read(p)
        for a,e,t in scan(raw,rel):
          if t.strip(): rows.append({'dosya':rel.replace(os.sep,'/'),'en':t})
    json.dump(rows,open(sys.argv[3],'w'),ensure_ascii=False,indent=1); print(len(rows),'satır',len({r['en'] for r in rows}),'benzersiz')
  elif cmd=='apply':
    out=sys.argv[3]; T={}
    for j in sys.argv[4:]: T.update(json.load(open(j)))
    nf=nl=miss=0
    for d,_,fs in sorted(os.walk(root)):
      for f in sorted(fs):
        if not f.endswith('.xml'): continue
        p=os.path.join(d,f); rel=os.path.relpath(p,root); b,bom,raw=read(p)
        hits=scan(raw,rel); new=raw; ch=0
        for a,e,t in reversed(hits):
          if not t.strip(): continue
          if t in T:
            new=new[:a]+html.escape(T[t],quote=False)+new[e:]; ch+=1
          else:
            miss+=1; print('MISS',rel,repr(t[:80]))
        if ch:
          import xml.etree.ElementTree as ET; ET.fromstring(new.encode('utf-8'))
          o=os.path.join(out,rel); os.makedirs(os.path.dirname(o),exist_ok=True)
          open(o,'wb').write((b'\xef\xbb\xbf' if bom else b'')+new.encode('utf-8')); nf+=1; nl+=ch
    print('yazılan dosya',nf,'değişen alan',nl,'çevrilmemiş',miss)
