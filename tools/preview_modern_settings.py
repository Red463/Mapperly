"""Render Display > General from the addon's Lua frames. Fonts approximate WoW."""
from pathlib import Path
import os
import sys

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'tests'))
from modern_theme import session
from PIL import Image, ImageDraw, ImageFont

lua = session("{theme='modern'}", show=False)
lua.execute("""
    local create=CreateFrame
    regions={}
    CreateFrame=function(kind,...)
        local f=create(kind,...)
        regions[#regions+1]=f
        local font=f.CreateFontString
        f.CreateFontString=function(self,n,layer,style)
            local t=font(self,n,layer,style);t.fontStyle=style;return t
        end
        return f
    end
    A.ShowSettings()
    function origin(f)
        if f==A.settingsWindow then return 0,0 end
        if f.all then return origin(f.all) end
        local p=f.point
        if not p then return origin(f.parent) end
        local parent=type(p[2])=='table' and p[2] or f.parent
        local x,y=origin(parent)
        local to=p[3] or p[1]
        local function offset(anchor,w,h)
            return anchor:find('LEFT') and 0 or anchor:find('RIGHT') and w or w/2,
                   anchor:find('TOP') and 0 or anchor:find('BOTTOM') and h or h/2
        end
        local dx,dy=offset(to,parent:GetWidth(),parent:GetHeight())
        local fx,fy=offset(p[1],f:GetWidth(),f:GetHeight())
        return x+dx-fx+(p[4] or 0), y+dy-fy-(p[5] or 0)
    end
""")

scale = 3
ui = lua.globals()
frame = ui.A.settingsWindow
canvas = Image.new('RGB', (int(frame.width*scale), int(frame.height*scale)))
draw = ImageDraw.Draw(canvas)
fonts = Path(os.getenv('WINDIR', 'C:/Windows')) / 'Fonts'
atlas = Image.open(root / 'Media/ModernSwitch.tga').getchannel('A')


def rgb(values):
    return tuple(round(255*values[i]) for i in (1, 2, 3))


def rect(x, y, w, h, color, edge=None):
    draw.rectangle((round(x*scale), round(y*scale), round((x+w)*scale)-1,
                    round((y+h)*scale)-1), fill=rgb(color),
                   outline=rgb(edge) if edge else None, width=scale)


def text(x, y, label, color, size, center=False):
    font = ImageFont.truetype(str(fonts/'georgia.ttf'), round(size*scale))
    draw.text((round(x*scale), round(y*scale)), label, font=font,
              fill=rgb(color), anchor='mm' if center else 'lt')


for index in range(1, len(ui.regions)+1):
    f = ui.regions[index]
    if not f.IsVisible(f):
        continue
    if f.fill and f.border:
        x, y = ui.origin(f)
        rect(x, y, f.width, f.height, f.fill, f.border)
    elif f.face and f.caption:
        x, y = ui.origin(f)
        rect(x, y, f.width, f.height, f.face.color, f.topBorder.color)
        if f.activeLine.IsShown(f.activeLine):
            rect(x+1, y+f.height-3, f.width-2, 2, f.activeLine.color)
        text(x+f.width/2, y+f.height/2, f.GetText(f), f.caption.textColor, 12, True)
    elif f.kind=='Texture' and f.texture:
        if f.texture.endswith('Portrait'):
            icon = Image.open(root/'Media/Portrait.tga')
        elif f.texture.endswith('ModernSwitch'):
            box = (0, 0, 64, 32) if f.coords[2]==1 else (0, 32, 32, 64)
            icon = Image.new('RGBA', (box[2], box[3]-box[1]), rgb(f.vertexColor))
            icon.putalpha(atlas.crop(box))
        else:
            continue
        x, y = ui.origin(f)
        icon = icon.resize((int(f.width*scale), int(f.height*scale)), Image.Resampling.LANCZOS)
        canvas.paste(icon, (round(x*scale), round(y*scale)), icon)
    elif f.kind=='FontString' and f.textColor and f.point and f.GetText(f):
        if f.parent.caption:
            continue
        if f.GetText(f)=='×':
            # The minimal Lua double does not size UIPanelCloseButton.
            heading = f.parent.parent
            x, y = ui.origin(heading)
            text(x+heading.width-16, y+16, '×', f.textColor, 17, True)
        else:
            x, y = ui.origin(f)
            style = f.fontStyle or ''
            size = 16 if 'Large' in style else 10 if 'Small' in style else 12
            text(x, y+1, f.GetText(f), f.textColor, size)

out = root/'assets/theme-mockup/modern-settings.png'
canvas.resize((frame.width*2,frame.height*2), Image.Resampling.LANCZOS).save(out)
print(out)
