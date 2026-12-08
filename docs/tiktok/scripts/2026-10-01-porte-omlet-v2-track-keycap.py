import sys, glob
import numpy as np
from PIL import Image
S=sys.argv[1]
key=Image.open(f"{S}/key3.png")
files=sorted(glob.glob(f"{S}/kf/*.png"))
det=[]
for f in files:
    a=np.asarray(Image.open(f).convert('RGB')).astype(int)[100:380,30:220]
    R,G,B=a[...,0],a[...,1],a[...,2]
    m=(B>140)&(B-R>70)&(B-G>25)&(R<130)
    ys,xs=np.nonzero(m); r=None
    if len(xs)>2500:
        x0,x1=np.percentile(xs,[1,99]).astype(int); y0,y1=np.percentile(ys,[1,99]).astype(int)
        if 70<x1-x0<130 and 70<y1-y0<130: r=(x0+30,y0+100,x1+30,y1+100)
    det.append(r)
t=lambda i:17.5+i/30
idx=[i for i,r in enumerate(det) if r]
first,last=idx[0],idx[-1]
start=int(round((17.78-17.5)*30))
for i in range(len(det)):
    out=Image.new('RGBA',(360,500),(0,0,0,0)); r=None
    if start<=i<=last:
        r=det[i] or det[min(idx,key=lambda j:abs(j-i))]
        x0,y0,x1,y1=r; s=max(x1-x0,y1-y0)+12
        k=key.resize((s,s),Image.LANCZOS)
        out.paste(k,(int((x0+x1)/2-s/2),int((y0+y1)/2-s/2)),k)
    out.save(f"{S}/ko/{i:04d}.png")
    if not det[i] or i>=last-6 or i<=first+2: print(f"{t(i):.3f}", det[i], "drawn" if r else "")
# fading last frame of the exit animation: keycap drops ~ to (67..157, 396..486), semi-transparent
i=last+1
out=Image.open(f"{S}/ko/{i:04d}.png").convert('RGBA')
k=key.resize((96,96),Image.LANCZOS); a=k.split()[3].point(lambda v:int(v*0.75)); k.putalpha(a)
out.paste(k,(64,393),k); out.save(f"{S}/ko/{i:04d}.png"); print("patched", i)
