"""Encode WoW textures; optional marker names rebuild only those assets."""
from pathlib import Path
import sys
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'.test-deps'))
from PIL import Image, ImageDraw

names=['Boat','Zeppelin','Airship','Portal','Dungeon','Mail','Note','ZoneExit']
standalone=['Hearthstone','FlightMaster','Quest','Destination','SpiritHealer']
selected=set(sys.argv[1:])
unknown=selected-set(names+standalone)
if unknown:
    raise SystemExit('Unknown marker: '+', '.join(sorted(unknown)))
source=Image.open(root/'assets/marker-atlas.png').convert('RGBA')
assert source.size==(1536,1024)
destination=root/'Media/Markers'
destination.mkdir(exist_ok=True)
def encode(name,tile):
    # Use solid artwork to find bounds, ignoring isolated near-transparent noise.
    bounds=tile.getchannel('A').point(lambda a:255 if a>=32 else 0).getbbox()
    assert bounds is not None
    cropped=tile.crop(bounds)
    for size,folder in [(128,''),(64,'Medium'),(32,'Small')]:
        icon=cropped.copy();icon.thumbnail((size*15//16,size*15//16),Image.Resampling.LANCZOS)
        result=Image.new('RGBA',(size,size))
        result.paste(icon,((size-icon.width)//2,(size-icon.height)//2))
        out=destination/folder;out.mkdir(exist_ok=True)
        result.save(out/(name+'.tga'),compression=None)
        assert result.getchannel('A').getextrema()[0]==0
        for point in [(0,0),(size-1,0),(0,size-1),(size-1,size-1)]: assert result.getpixel(point)[3]==0
    print(name,'128/64/32px RGBA; transparent corners')

def exit_glyph():
    # Broad strokes and a dark outside edge keep the gate legible at 12–18 px.
    unit=16
    im=Image.new('RGBA',(24*unit,24*unit))
    pen=ImageDraw.Draw(im)
    def polygon(points,color):
        pen.polygon([(round(x*unit),round(y*unit)) for x,y in points],fill=color)
    outline='#121820'
    polygon([(1,3),(4,0.6),(15.6,0.6),(18,3),(18,22.7),(1,22.7)],outline)
    polygon([(2.6,4),(5,2.2),(15,2.2),(16.4,3.8),(16.4,21),(12.7,21),
             (12.7,5.8),(6.3,5.8),(6.3,21),(2.6,21)],'#fff5dc')
    polygon([(8,9),(13.2,9),(13.2,4.3),(23.9,12.6),(13.2,21),(13.2,16.6),(8,16.6)],outline)
    polygon([(9.1,10.9),(15.1,10.9),(15.1,7.9),(21.4,12.6),(15.1,17.4),
             (15.1,14.7),(9.1,14.7)],'#ffc44d')
    return im

for i,name in enumerate(names):
    if selected and name not in selected: continue
    x,y=(i%4)*384,(i//4)*512
    tile=Image.open(root/'assets/Dungeon-balanced.png').convert('RGBA') if name=='Dungeon' else source.crop((x,y,x+384,y+512))
    encode(name,exit_glyph() if name=='ZoneExit' else tile)
for name in standalone:
    if selected and name not in selected: continue
    encode(name,Image.open(root/'assets'/f'{name}.png').convert('RGBA'))
