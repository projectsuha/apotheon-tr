import json,sys,os
from PIL import Image, ImageDraw
src,dst=sys.argv[1],sys.argv[2]; NAMES=sys.argv[3:]
NEW='ÇÖÜçöüĞğİıŞş'  # sırala
NEW=''.join(sorted(NEW))
for name in NAMES:
  J=json.load(open(f'{src}/{name}.json')); C=J['content']
  atlas=Image.open(f'{src}/{name}.png').convert('RGBA')
  cm=C['characterMap']
  def g(ch):
    i=cm.index(ch); r=C['glyphs'][i]
    return atlas.crop((r['x'],r['y'],r['x']+r['width'],r['y']+r['height'])), C['cropping'][i]['y'], i
  A=lambda im:[[im.getpixel((x,y))[3] for x in range(im.width)] for y in range(im.height)]
  def rows(im): return [any(v>20 for v in row) for row in A(im)]
  # nokta: i'nin üst parçası
  iim,iy,_=g('i'); rr=[any(v>=128 for v in row) for row in A(iim)]
  runs=[];y=0
  while y<len(rr):
    if rr[y]:
      a=y
      while y<len(rr) and rr[y]: y+=1
      runs.append((a,y))
    else: y+=1
  if len(runs)>=2 and runs[0][1]-runs[0][0] < (runs[1][1]-runs[1][0]):
    k=runs[0][1]; sstem=runs[1][0]; mid=k+(sstem-k)//2
    dot=iim.crop((0,0,iim.width,mid)); dotless=iim.crop((0,mid,iim.width,iim.height)); dotless_off=mid; dotgap=sstem-mid
  else:
    # noktasız i (büyük harf stili): nokta için '.' kullan
    pim,_,_=g('.'); dot=pim; dotless=iim; dotless_off=0; dotgap=max(1,round(iim.height*0.08))
  com,comy,_=g(',')
  lim,_,_=g('l'); stem=max(1,min(sum(1 for v in A(lim)[lim.height//2] if v>100),4))
  def breve(w):
    S=8; h=max(3,round(w*0.45)); im=Image.new('L',(w*S,h*S),0); d=ImageDraw.Draw(im)
    lw=stem*S; d.arc((lw//2,-h*S+lw//2,w*S-lw//2,h*S-lw//2),0,180,fill=255,width=lw)
    a=im.resize((w,h),Image.LANCZOS); out=Image.new('RGBA',(w,h),(255,255,255,0)); out.putalpha(a); return out
  def compose(base,by,parts):
    # parts: (img,dx,dy) dy relative to base top
    minx=min([0]+[dx for _,dx,_ in parts]); miny=min([0]+[dy for _,_,dy in parts])
    maxx=max([base.width]+[dx+p.width for p,dx,_ in parts]); maxy=max([base.height]+[dy+p.height for p,_,dy in parts])
    im=Image.new('RGBA',(maxx-minx,maxy-miny),(255,255,255,0))
    im.alpha_composite(base,(-minx,-miny))
    for p,dx,dy in parts:
      tmp=Image.new('RGBA',im.size,(255,255,255,0)); tmp.alpha_composite(p,(dx-minx,dy-miny)); im=Image.alpha_composite(im,tmp)
    return im,by+miny,minx
  def topweak(im): return 0 if any(v>=128 for v in A(im)[0]) else 1
  def above(base,mark,lower): # işareti üste ortala
    dx=(base.width-mark.width)//2; dy=-(mark.height+max(0,dotgap-topweak(base)))
    return [(mark,dx,dy)]
  def dieresis(base):
    w=base.width; sp=max(1,round(w*0.18)); tot=dot.width*2+sp
    m=Image.new('RGBA',(tot,dot.height),(255,255,255,0)); m.alpha_composite(dot,(0,0)); m.alpha_composite(dot,(dot.width+sp,0)); return m
  def cedilla(base):
    dx=(base.width-com.width)//2; ov=1 if base.height<20 else 2
    return [(com,dx,base.height-ov)]
  recipes={}
  for ch,b in [('ç','c'),('Ç','C'),('ş','s'),('Ş','S')]: recipes[ch]=(b,lambda bi:cedilla(bi))
  for ch,b in [('ö','o'),('Ö','O'),('ü','u'),('Ü','U')]: recipes[ch]=(b,lambda bi:above(bi,dieresis(bi),True))
  for ch,b in [('ğ','g'),('Ğ','G')]: recipes[ch]=(b,lambda bi:above(bi,breve(max(4,round(bi.width*0.6))),True))
  recipes['İ']=('I',lambda bi:above(bi,dot,False))
  newimgs=[]
  for ch in NEW:
    if ch=='ı':
      _,_,i=g('i'); newimgs.append((ch,dotless,iy+dotless_off,0,i)); continue
    b,fn=recipes[ch]; bi,by,i=g(b)
    if ch in 'ÇŞçş' : pass
    im,ny,dx=compose(bi,by,fn(bi))
    # büyük harfte yukarı taşmayı sınırla: hücre dışına çıkarsa boşluğu azalt
    newimgs.append((ch,im,ny,dx,i))
  # atlası genişlet
  pad=1; W=atlas.width; x=pad; y=atlas.height+pad; rowh=0; place=[]
  for ch,im,ny,dx,i in newimgs:
    if x+im.width+pad>W: x=pad; y+=rowh+pad; rowh=0
    place.append((x,y)); x+=im.width+pad; rowh=max(rowh,im.height)
  H=y+rowh+pad; H=(H+3)//4*4
  na=Image.new('RGBA',(W,H),(255,255,255,0)); na.paste(atlas,(0,0))
  for (ch,im,ny,dx,i),(px,py) in zip(newimgs,place):
    na.alpha_composite(im,(px,py))
    cr=dict(C['cropping'][i]); cr['y']=ny; cr['x']=cr['x']+dx
    kr=dict(C['kerning'][i])
    C['characterMap'].append(ch); C['glyphs'].append({'x':px,'y':py,'width':im.width,'height':im.height})
    C['cropping'].append(cr); C['kerning'].append(kr)
  # karakter haritası sıralı olsun
  order=sorted(range(len(C['characterMap'])),key=lambda j:ord(C['characterMap'][j]))
  for key in ['characterMap','glyphs','cropping','kerning']: C[key]=[C[key][j] for j in order]
  C['texture']={'format':0,'export':f'{name}.png'}
  J['header']['compressed']=0
  na.save(f'{dst}/{name}.png'); json.dump(J,open(f'{dst}/{name}.json','w'),ensure_ascii=False)
  print(name,'atlas',atlas.size,'->',na.size,'chars',len(C['characterMap']),'stem',stem,'dot',dot.size,'gap',dotgap)
