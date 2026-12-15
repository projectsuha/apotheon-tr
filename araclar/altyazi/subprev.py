import json,sys
from PIL import Image, ImageFilter
D='fonts2new'; N='CapitalisTypOasis_32'
C=json.load(open(f'{D}/{N}.json'))['content']; A=Image.open(f'{D}/{N}.png').convert('RGBA')
cm=C['characterMap']; lh=C['verticalLineSpacing']; hs=C['horizontalSpacing']
def measure(t): return sum(C['kerning'][cm.index(c)]['x']+C['kerning'][cm.index(c)]['y']+C['kerning'][cm.index(c)]['z']+hs for c in t)
def textimg(t):
    W=int(measure(t))+4; TOP=12; im=Image.new('RGBA',(W,lh+TOP),(0,0,0,0)); x=0
    for c in t:
        i=cm.index(c); g=C['glyphs'][i]; cr=C['cropping'][i]; k=C['kerning'][i]
        x+=k['x']; im.alpha_composite(A.crop((g['x'],g['y'],g['x']+g['width'],g['y']+g['height'])),(int(x+cr['x']),cr['y']+TOP)); x+=k['y']+k['z']+hs
    return im
P=json.load(open('subparams.json'))
def comp(frame, text, ta=1.0, ca=1.0):
    im=frame.convert('RGBA'); W,H=im.size
    sy0,sy1=P['src']; dy0,dy1=P['dst']
    strip=im.crop((0,sy0,W,sy1)).resize((W,dy1-dy0),Image.BILINEAR)
    strip.putalpha(int(255*ca)); im.alpha_composite(strip,(0,dy0))
    ti=textimg(text); s=P['scale']; ti=ti.resize((int(ti.width*s),int(ti.height*s)),Image.LANCZOS)
    col=P['color']; r,g,b=col
    px=ti.load()
    for yy in range(ti.height):
        for xx in range(ti.width):
            a=px[xx,yy][3]; px[xx,yy]=(r,g,b,int(a*ta))
    x=(W-ti.width)//2; y=int(P['texty']-(ti.height+12*s)/2)
    sh=ti.copy(); sp=sh.load()
    for yy in range(sh.height):
        for xx in range(sh.width):
            sp[xx,yy]=(0,0,0,int(sp[xx,yy][3]*P['shadow']))
    sh=sh.filter(ImageFilter.GaussianBlur(1.2))
    im.alpha_composite(sh,(x+2,y+2)); im.alpha_composite(ti,(x,y)); return im
if __name__=='__main__':
    out=[]
    for f,t in json.load(open('subprev/list.json')):
        out.append(comp(Image.open(f),t).crop((0,560,1280,720)))
    o=Image.new('RGB',(1280,160*len(out)))
    for i,im in enumerate(out): o.paste(im,(0,160*i))
    o.resize((960,120*len(out))).save('subprev/prev.png')
