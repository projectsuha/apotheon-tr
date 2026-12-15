import json,sys
from PIL import Image
D,out,names=sys.argv[1],sys.argv[2],sys.argv[3:]
def render(name,text):
  C=json.load(open(f'{D}/{name}.json'))['content']; a=Image.open(f'{D}/{name}.png')
  cm=C['characterMap']; lh=C['verticalLineSpacing']; hs=C['horizontalSpacing']
  W=sum(C['kerning'][cm.index(c)]['x']+C['kerning'][cm.index(c)]['y']+C['kerning'][cm.index(c)]['z']+hs for c in text)+20
  im=Image.new('RGBA',(int(W),lh+16),(25,25,25,255)); x=10
  for c in text:
    i=cm.index(c); g=C['glyphs'][i]; cr=C['cropping'][i]; k=C['kerning'][i]
    x+=k['x']; im.alpha_composite(a.crop((g['x'],g['y'],g['x']+g['width'],g['y']+g['height'])),(int(x+cr['x']),8+cr['y']))
    x+=k['y']+k['z']+hs
  return im
t=sys.argv.pop() if False else 'Seçenekler Bölüm İçin Iı iİ Çıkış Genel Harita'
imgs=[render(n,t) for n in names]
W=max(i.width for i in imgs); H=sum(i.height for i in imgs)
o=Image.new('RGBA',(W,H),(25,25,25,255)); y=0
for i in imgs: o.paste(i,(0,y)); y+=i.height
o.save(out); print(o.size)
