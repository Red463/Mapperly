"""Build a separate Elwynn test ZIP using the stable tree and normal packager."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from zipfile import ZipFile

here=Path(__file__).resolve().parent
root=here.parents[1]
sys.path.insert(0,str(root/'.test-deps'))
from PIL import Image

source=Path(sys.argv[1]).resolve()
manifest=json.loads((source/'manifest.json').read_text(encoding='utf8'))
version='1.2.14-elwynnhd.1'
stable=root/'dist/Mapperly-1.2.14.zip'
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
assert digest(stable)=='454b9631842d96263188facde0a7fa79cc5e98580e788525a9af225d5fe711dc'
assert (manifest['build'],manifest['uiMapID'],manifest['uiMapArtID'],manifest['phaseID'],manifest['layerIndex'])==('1.60.1.70959',1429,2153,0,0)
assert manifest['logicalSize']==[1002,668] and manifest['rasterSize']==[2004,1336]
base,patches=manifest['baseTiles'],manifest['patches']
assert len(base)==12 and len(patches)==12 and sum(len(p['tiles']) for p in patches)==18
assert len({p['worldMapOverlayID'] for p in patches})==12
assert len({tuple(p['size']+p['offset']) for p in patches})==12
stage=Path(tempfile.mkdtemp(prefix='elwynn-hd-',dir=root/'output'))/'Mapperly'
with ZipFile(stable) as z:
    assert z.testzip() is None
    for n in z.namelist(): assert Path(n).parts[0]=='Mapperly' and '..' not in Path(n).parts
    z.extractall(stage.parent)
shutil.copy2(root/'tools/package.py',stage/'tools')
assert digest(stage/'tools/build_release_notes.py')==digest(root/'tools/build_release_notes.py')

def edit(name,old,new):
    p=stage/name;text=p.read_text(encoding='utf8')
    assert text.count(old)==1,(name,old)
    p.write_text(text.replace(old,new),encoding='utf8')

edit('Mapperly.toc','## Version: 1.2.14','## Version: '+version)
edit('Mapperly.toc','\nCore.lua','\nElwynnArt.lua\nElwynnPreview.lua\nCore.lua')
edit('Reveal.lua','    if not A.db.reveal','    if A.ElwynnPreview.Render() then return end\n    if not A.db.reveal')
edit('Map.lua','    A.UpdateOpacity(true);A.ApplyLayout();A.Refresh()\nend','    A.ElwynnPreview.Attach(f)\n    A.UpdateOpacity(true);A.ApplyLayout();A.Refresh()\nend')
edit('docs/release-highlights.md','## 1.2.14\n','## '+version+'\n\n- Elwynn art comparison only. Left-click the map footer art button for stock or HD. Right-click to compare Tower of Azora reveal states.\n\n## 1.2.14\n')
shutil.copy2(here/'ElwynnPreview.lua',stage)
shutil.copy2(here/'TESTING.md',stage/'docs/Elwynn-HD-preview.md')

lines=['-- Generated from the supplied Elwynn native-reveal manifest.',
       'local _,A=...','local D={map=1429,art=2153,w=1002,h=668,keys={},groups={}};A.ElwynnArt=D']
used=set()
for group in [dict(worldMapOverlayID=0,tiles=base),*patches]:
    ident=group['worldMapOverlayID']
    if ident:
        key=':'.join(map(str,group['size']+group['offset']))
        lines.append(f'D.keys["{key}"]={ident}')
    lines.append(f'D.groups[#D.groups+1]={{id={ident},tiles={{')
    for t in group['tiles']:
        rel=Path(t['path'])
        assert not rel.is_absolute() and '..' not in rel.parts and rel.parts[0]==('Patches' if ident else 'Base')
        assert rel.suffix=='.tga' and rel not in used
        used.add(rel)
        src=source/rel
        assert digest(src)==t['sha256'] and src.read_bytes()[2]==2
        x,y=t['mapXY'];w,h=t['visible'];pw,ph=t['padded2x']
        assert t['mapXY2x']==[2*x,2*y] and t['visible2x']==[2*w,2*h] and t['uv']==[0,0,2*w/pw,2*h/ph]
        assert 0<=x<x+w<=1002 and 0<=y<y+h<=668
        with Image.open(src) as im: assert im.mode=='RGBA' and im.size==(pw,ph)
        target=stage/'Media/ElwynnHD'/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,target)
        path=json.dumps(str(rel.with_suffix('')).replace('/','\\'))
        lines.append('    {'+','.join(map(str,[path,x,y,w,h,2*w/pw,2*h/ph]))+'},')
    lines.append('}}')
(stage/'ElwynnArt.lua').write_text('\n'.join(lines)+'\n',encoding='utf8')
subprocess.run([sys.executable,str(stage/'tools/package.py')],check=True)
artifact=stage/'dist'/('Mapperly-'+version+'.zip')
subprocess.run([sys.executable,str(here/'verify.py'),str(artifact),str(source)],check=True)
out=root/'dist'/artifact.name
shutil.copy2(artifact,out)
print(f'Verified preview: {out}\nSHA-256: {digest(out)}')
