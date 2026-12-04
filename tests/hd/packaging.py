"""Offline archive contracts, exact approved artwork and WoW addon load order."""
from pathlib import Path
from zipfile import ZipFile
import hashlib, json, sys
home=Path(__file__).resolve().parents[2]
repo=home
import os
src=Path(os.environ['MAPPERLY_HD_SOURCE'])
sys.path.insert(0,str(repo/'.test-deps'))
from lupa.lua51 import LuaRuntime
core='Mapperly'; hd='Mapperly_HDMaps'
def archive(name):
 toc=home/('Mapperly.toc' if name=='Mapperly' else 'Mapperly_HDMaps/Mapperly_HDMaps.toc')
 version=next(x.split(':',1)[1].strip() for x in toc.read_text().splitlines() if x.startswith('## Version:'))
 return home/'dist'/(name+'-'+version+'.zip')
def toc(root,files,source):
 text=source.decode('utf-8-sig');meta={};scripts=[]
 for l in text.splitlines():
  if l.startswith('## '):
   k,v=l[3:].split(':',1);meta[k.strip()]=v.strip()
  elif l.strip() and not l.startswith('#'):scripts.append(l.strip());assert root+'/'+l.strip() in files,l
 assert meta['Interface']=='16001'
 return meta,scripts
def contract():
 names=(home/'Mapperly.toc').read_text(encoding='utf-8-sig')
 assert 'Mapperly_HDMaps' not in names and 'HDMapsData.lua' not in names,'core must not depend on the pack'
def check():
 contract()
 cz=archive('Mapperly');pz=archive('Mapperly_HDMaps')
 with ZipFile(cz) as c,ZipFile(pz) as p,ZipFile(src.parent/'Mapperly-1.2.14-hdmaps.3.zip') as approved:
  cn=set(c.namelist());pn=set(p.namelist());assert len(cn)==len(c.namelist()) and len(pn)==len(p.namelist())
  assert c.testzip() is p.testzip() is None
  assert all(n.startswith(core+'/') and '/HDMaps/' not in n and not n.endswith('/HDMapsData.lua') for n in cn)
  for n in cn:
   assert c.read(n)==(home/Path(n).relative_to(core)).read_bytes(), 'Core ZIP predates staged file '+n
  cm,cl=toc(core,cn,c.read(core+'/Mapperly.toc'))
  assert hd not in cm['OptionalDeps'].split(', ') and hd not in cm.get('Dependencies','')
  assert cm['SavedVariables']=='MapperlyDB'
  pm,pl=toc(hd,pn,p.read(hd+'/'+hd+'.toc'));assert pm['Dependencies']==core and not any(k in pm for k in ('OptionalDeps','SavedVariables'))
  l=LuaRuntime(unpack_returned_tuples=True);run=l.eval('function(s,n,a) assert(loadstring(s))(n,a) end')
  for n in cn:
   if n.endswith('.lua'):l.execute('assert(loadstring(...))',c.read(n).decode('utf-8-sig'))
  l.execute("function Mapperly_RegisterHDMapPack(pack) captured=pack end")
  a=l.table()
  for name in pl:run(p.read(hd+'/'+name).decode('utf-8-sig'),hd,a)
  pack=l.globals().captured;assert pack.api==1 and pack.build=='1.60.1.70959'
  allowed={hd+'/'+s for s in [hd+'.toc',*pl]};total=[0,0,0,0,0];idx=json.loads((src/'index.json').read_text(encoding='utf8'))
  assert len(pack.data.list)==len(idx['maps'])==49
  for r in idx['maps']:
   m=json.loads((src/r['manifest']).read_text(encoding='utf8')); d=pack.data.byID[r['uiMapID']]
   assert (d.name,d.art,d.continent)==(r['name'],r['uiMapArtID'],r['continent'])
   groups=[{'worldMapOverlayID':0,'tiles':m['baseTiles']},*sorted(m['patches'],key=lambda p:p['worldMapOverlayID'])]
   assert len(d.groups)==len(groups);total[3]+=len(groups)==1
   for j,g in enumerate(groups,1):
    grp=d.groups[j];assert grp.id==g['worldMapOverlayID'] and len(grp.tiles)==len(g['tiles'])
    if j>1:
     if g['tiles']:total[2]+=1
     else:total[4]+=1
    for i,t in enumerate(g['tiles'],1):
     v=grp.tiles[i];q='Media/HDMaps/'+str(d.id)+'/'+t['path'];assert q==v[1].replace('\\','/')+'.tga'
     assert list(t['mapXY']+t['visible']+t['uv'][2:])==[v[k] for k in range(2,8)]
     arc=hd+'/'+q;assert arc not in allowed;allowed.add(arc)
     b=p.read(arc);assert hashlib.sha256(b).hexdigest()==t['sha256'] and b==approved.read('Mapperly/'+q)
     total[j>1]+=1
  assert pn==allowed and total==[588,937,554,6,3],total
  stock=repo/'dist/Mapperly-1.2.14.zip'
  with ZipFile(stock) as s:assert set(s.namelist())<=cn
  for k in ['HDIntegration.lua','HDMaps.lua','HDTest.lua','HDControls.lua']:assert cl.index(k)<cl.index('Core.lua')
  assert cz.stat().st_size<20*1024*1024
  print('PASS core is standalone; pack requires Mapperly, core loads first without a dependency cycle. Both TOCs, all ZIP entries, CRCs and Lua 5.1 syntax passed.')
  print('PASS 49 map/art pairs, 588 base and 937 exploration TGAs identical to the Surroundings manifests and the approved hdmaps.3 ZIP. 554 drawable patches, 6 cities, 3 expected gaps.')
  print('PASS inventory paths and geometry match; no HD media or inventory in core, no masks, full-map PNGs or duplicate runtime in pack.')
if __name__=='__main__':check()
