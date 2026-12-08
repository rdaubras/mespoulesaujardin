import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
S=sys.argv[1]; C=f"{S}/cover"
FB=f"{S}/font/Montserrat-Black.ttf"; FX=f"{S}/font/Montserrat-ExtraBold.ttf"
W,H=1080,1920
bg=Image.open(f"{C}/src_0.png").convert('RGB').resize((W,H),Image.LANCZOS)
bg=ImageEnhance.Color(bg).enhance(1.25); bg=ImageEnhance.Contrast(bg).enhance(1.08)
bg=bg.filter(ImageFilter.UnsharpMask(radius=2,percent=60,threshold=2))
# gradients top/bottom for legibility
ov=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
for y in range(H):
    a=0
    if y<900: a=int(185*(1-y/900)**1.3)
    if y>1350: a=max(a,int(170*((y-1350)/570)**1.4))
    d.line([(0,y),(W,y)],fill=(0,0,0,a))
img=Image.alpha_composite(bg.convert('RGBA'),ov)
d=ImageDraw.Draw(img)

def ctext(y,txt,size,fill,stroke=10,font=FB):
    f=ImageFont.truetype(font,size)
    d.text((W//2,y),txt,font=f,fill=fill,anchor='mt',stroke_width=stroke,stroke_fill='black')
    return f.getbbox(txt)[3]

# small tag
tag="TUTO PORTE OMLET"; f=ImageFont.truetype(FX,44)
tw=d.textlength(tag,font=f); x0=(W-tw)/2-28
d.rounded_rectangle([x0,300,x0+tw+56,372],radius=36,fill=(255,230,0))
d.text((W//2,336),tag,font=f,fill='black',anchor='mm')
# title
ctext(405,"PORTE AUTO",134,'white',11)
ctext(555,"EN PANNE ?",134,(255,230,0),11)

# batteries inset
src=Image.open(f"{C}/src_1.4.png").convert('RGB').crop((200,270,576,760))
src=ImageEnhance.Color(src).enhance(1.2)
iw=340; ih=int(iw*src.height/src.width)
src=src.resize((iw,ih),Image.LANCZOS)
card=Image.new('RGBA',(iw+24,ih+24),(255,255,255,255))
m=Image.new('L',card.size,0); ImageDraw.Draw(m).rounded_rectangle([0,0,card.width-1,card.height-1],radius=34,fill=255)
mi=Image.new('L',(iw,ih),0); ImageDraw.Draw(mi).rounded_rectangle([0,0,iw-1,ih-1],radius=26,fill=255)
card.paste(src,(12,12),mi); card.putalpha(m)
sh=Image.new('RGBA',(card.width+60,card.height+60),(0,0,0,0))
ImageDraw.Draw(sh).rounded_rectangle([30,30,30+card.width,30+card.height],radius=34,fill=(0,0,0,150))
sh=sh.filter(ImageFilter.GaussianBlur(16))
card=card.rotate(-6,expand=True,resample=Image.BICUBIC); sh=sh.rotate(-6,expand=True,resample=Image.BICUBIC)
cx,cy=655,900
img.alpha_composite(sh,(cx-10,cy+10)); img.alpha_composite(card,(cx,cy))

# battery icon (drawn) + bottom line
d=ImageDraw.Draw(img)
def battery(x,y,w=70,h=120,level=0.85):
    d.rounded_rectangle([x,y+14,x+w,y+h],radius=12,fill='white',outline='black',width=6)
    d.rounded_rectangle([x+w*0.3,y,x+w*0.7,y+18],radius=4,fill='black')
    lh=(h-14-20)*level
    d.rounded_rectangle([x+10,y+h-10-lh,x+w-10,y+h-10],radius=6,fill=(46,204,64))
f2=ImageFont.truetype(FB,78)
line="JUSTE LES PILES !"; tw=d.textlength(line,font=f2)
x=(W-tw-90)/2
battery(int(x),1440,60,104)
d.text((x+90,1495),line,font=f2,fill='white',anchor='lm',stroke_width=9,stroke_fill='black')
f3=ImageFont.truetype(FX,58)
d.text((W//2,1592),"et c'est reparti !",font=f3,fill=(255,230,0),anchor='mm',stroke_width=8,stroke_fill='black')
img.convert('RGB').save(f"{S}/couverture-porte-omlet-v2.jpg",quality=95)
# preview: full + profile grid crop 3:4 centered
full=img.convert('RGB').resize((540,960))
grid=img.convert('RGB').crop((0,240,1080,1680)).resize((540,720))
pv=Image.new('RGB',(1110,960),'white'); pv.paste(full,(0,0)); pv.paste(grid,(570,120))
pv.save(f"{C}/preview.jpg",quality=85)
