"""Render the real Modern shell dimensions around an illustrative map viewport."""
from pathlib import Path
import os
import sys

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root/'tests'))
from modern_map import map_session
from PIL import Image, ImageDraw, ImageFont

lua = map_session()
lua.execute("UIParent:SetSize(1180,800);A.ApplyLayout(true);A.zoneHeading:SetText('Duskwood (18–30)')")
a = lua.globals().A
w,h = round(a.layoutWidth),round(a.layoutHeight)
inset,header,footer,rail = a.mapInset,a.headerHeight,a.footerHeight,a.railWidth
def color(c): return tuple(round(255*c[i]) for i in (1,2,3))
out=Image.new('RGB',(w,h),color(a.mapThemeTrim.base.color))
draw=ImageDraw.Draw(out)
def surface(x,y,width,height,f):
    draw.rectangle((x,y,x+width-1,y+height-1),fill=color(f.fill),outline=color(f.border))
def label(x,y,caption,c,size,anchor='lm',outline=False):
    font=ImageFont.truetype(str(Path(os.getenv('WINDIR','C:/Windows'))/'Fonts/georgia.ttf'),size)
    draw.text((x,y),caption,font=font,fill=color(c),anchor=anchor,
              stroke_width=1 if outline else 0,stroke_fill='black')
def icon(path,x,y,width,height):
    im=Image.open(path).convert('RGBA').resize((width,height),Image.Resampling.LANCZOS)
    out.paste(im,(round(x),round(y)),im)

# Use only the cartography from Mapperly’s prior concept illustration.
view=(inset,header,w-rail-inset,h-footer-inset)
art=Image.open(root/'assets/theme-mockup/map.png').crop((175,185,1057,773))
out.paste(art.resize((view[2]-view[0],view[3]-view[1]),Image.Resampling.LANCZOS),view[:2])
label((view[0]+view[2])/2,header+10,a.zoneHeading.GetText(a.zoneHeading),
      a.zoneHeading.textColor,a.zoneHeading.fontSize,'mt',True)
surface(0,0,w,header,a.bar)
badge=a.bar.badge
icon(root/'Media/Icon32.tga',badge.point[4],(header-badge.height)/2,badge.width,badge.height)
label(w/2,header/2,a.brandText.GetText(a.brandText),a.brandText.textColor,11,'mm')
label(w-16,header/2,'×',a.coordinateText.textColor,17,'mm')
surface(w-inset-rail,header,rail,h-header-inset,a.actionRail)
surface(inset,h-inset-footer,w-rail-2*inset,footer,a.footer)
label(inset+10,h-inset-footer/2,'Player: 43.1, 26.8  |  Cursor: 52.3, 48.7',a.coordinateText.textColor,10)
def top(b):
    p=b.point
    if p[3]=='TOP': return header-p[5]
    return top(p[2])+p[2].height-p[5]
for key,b in a.controls.items():
    if not b.icon: continue
    x=w-inset-rail/2
    y=top(b)+b.height/2
    if b.active:
        draw.rectangle((x-b.width/2,y-b.height/2,x+b.width/2-1,y+b.height/2-1),fill=color(b.face.color))
    texture=b.icon.texture.split('Mapperly\\',1)[1].replace('\\','/')+'.tga'
    icon(root/texture,x-b.icon.width/2,y-b.icon.height/2,b.icon.width,b.icon.height)
    if b.arrow: label(x+10,y+9,b.arrow.GetText(b.arrow),a.brandText.textColor,9,'mm')
draw.rectangle((0,0,w-1,h-1),outline=color(a.mapThemeTrim.border))
dest=root/'assets/theme-mockup/modern-world-map.png'
out.save(dest)
print(dest)
