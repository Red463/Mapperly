"""Build Mapperly and its separate optional artwork. Asset inputs are read-only."""
import argparse, hashlib, json, os, re, shutil, struct, subprocess, sys
from pathlib import Path, PurePosixPath
from zipfile import ZipFile, ZIP_DEFLATED
ROOT=Path(__file__).resolve().parents[1]
SOURCE=Path(os.environ.get('MAPPERLY_HD_SOURCE', Path.home()/'Documents/ChatGPT/Foreve Map Upscale/Forever-Zone-Maps-AI-2x-Surroundings'))
CORE=ROOT;PACK=ROOT/'Mapperly_HDMaps';OUT=ROOT/'dist'
def require(ok,why):
 if not ok:raise ValueError(why)
def version(folder):
 s=(folder/('Mapperly.toc' if folder==CORE else folder.name+'.toc')).read_text(encoding='utf-8-sig')
 return re.search(r'^## Version: ([0-9]+\.[0-9]+\.[0-9]+(?:-[A-Za-z0-9.]+)?)$',s,re.M)[1]
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def under(folder,relative):
 rel=PurePosixPath(relative);p=(folder/rel).resolve()
 require(not rel.is_absolute() and p.is_relative_to(folder.resolve()) and '..' not in rel.parts and '\\' not in relative,relative)
 return p
def inventory():
 idx=read(SOURCE/'index.json')
 require(idx['build']=='1.60.1.70959' and len(idx['maps'])==49,'Unexpected index')
 q=lambda v:json.dumps(v,ensure_ascii=False)
 lines=['local _,A=...','local D={list={},byID={}}; A.HDData=D','local m']
 files={};seen=set();totals=[0,0,0,0,0]
 for row in sorted(idx['maps'],key=lambda r:(r['continent'],r['name'])):
  mf=under(SOURCE,row['manifest']);m=read(mf);mid=m['uiMapID']
  require(mid not in seen and m['build']==idx['build'] and all(m[k]==row[k] for k in ('uiMapID','uiMapArtID','name','continent')),str(mid))
  require(m['logicalSize']==[1002,668] and m['rasterSize']==[2004,1336] and m['layerIndex']==m['phaseID']==0,str(mid))
  seen.add(mid);total=0
  lines.append(f'm={{id={mid},art={m["uiMapArtID"]},name={q(m["name"])},continent={q(m["continent"])},groups={{}},keys={{}},byFile={{}}}}; D.list[#D.list+1]=m;D.byID[m.id]=m')
  groups=[dict(worldMapOverlayID=0,tiles=m['baseTiles']),*sorted(m['patches'],key=lambda p:p['worldMapOverlayID'])]
  totals[3]+=len(groups)==1
  for g in groups:
   ident=g['worldMapOverlayID'];tiles=g['tiles'];name='Base';key=''
   if ident:
    name=next(x for x in g['areaNames'] if x);key=':'.join(map(str,g['size']+g['offset']))
    lines.append(f'm.keys[{q(key)}]={ident}')
    if tiles:
     lines.append(f'm.byFile[{tiles[0]["fileDataID"]}]={ident}');totals[2]+=1
    else:totals[4]+=1
   lines.append(f'm.groups[#m.groups+1]={{id={ident},name={q(name)},key={q(key)},tiles={{')
   for t in tiles:
    rel=t['path'];p=under(mf.parent,rel);require(p.suffix=='.tga' and rel.startswith('Patches/' if ident else 'Base/'),rel)
    arc=f'Media/HDMaps/{mid}/{rel}';require(arc not in files,arc)
    x,y=t['mapXY'];w,h=t['visible'];pw,ph=t['padded2x']
    require(t['mapXY2x']==[2*x,2*y] and t['visible2x']==[2*w,2*h] and t['uv']==[0,0,2*w/pw,2*h/ph],arc)
    files[arc]=(p,t['sha256'],pw,ph)
    vals=(q(arc[:-4].replace('/','\\')),x,y,w,h,2*w/pw,2*h/ph)
    lines.append('{'+','.join(map(str,vals))+'},');totals[bool(ident)]+=1;total+=1
   lines.append('}}')
  require(total==row['baseTiles']+row['patchTiles'],str(mid))
  lines.append('m.expected='+str(total))
 require(totals==[588,937,554,6,3],str(totals))
 return files,('\n'.join(lines)+'\n').encode('utf8')
def art(previous=None):
 global SOURCE
 if previous:SOURCE=PACK/'manifests'
 files,index=inventory()
 (PACK/'HDMapsData.lua').write_bytes(index)
 final=OUT/(PACK.name+'-'+version(PACK)+'.zip');tmp=final.with_suffix('.partial')
 from contextlib import nullcontext
 with (ZipFile(previous) if previous else nullcontext()) as old, ZipFile(tmp,'w',ZIP_DEFLATED) as z:
  for n in ('Mapperly_HDMaps.toc','Register.lua','HDMapsData.lua'):
   z.write(PACK/n,PACK.name+'/'+n)
  for arc,(path,sha,w,h) in files.items():
   b=old.read(PACK.name+'/'+arc) if old else path.read_bytes();require(hashlib.sha256(b).hexdigest()==sha,arc+' failed source hash')
   require(b[1:3]==b'\0\2' and b[16]==32 and b[17]&15==8 and struct.unpack_from('<HH',b,12)==(w,h),arc+' TGA header')
   z.writestr(PACK.name+'/'+arc,b)
 with ZipFile(tmp) as z:
  for n,(_,sha,_,_) in files.items():require(hashlib.sha256(z.read(PACK.name+'/'+n)).hexdigest()==sha,n+' failed ZIP hash')
 os.replace(tmp,final);print('Verified 1,525 approved textures in',final)
def core():
 require(not (CORE/'Media/HDMaps').exists() and not (CORE/'HDMapsData.lua').exists(),'HD media must stay in optional pack')
 subprocess.run([sys.executable,'-B',str(CORE/'tools/package.py')],check=True)
 p=CORE/'dist'/('Mapperly-'+version(CORE)+'.zip')
 with ZipFile(p) as z:
  require(all('/HDMaps/' not in n for n in z.namelist()) and z.testzip() is None,'Core media/CRC check')
 print('Core',p)
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('part',choices=('all','core','art'),nargs='?',default='all')
 ap.add_argument('--from-pack',type=Path,help='Rebuild using the approved textures from a previous standalone HD pack ZIP')
 args=ap.parse_args();part=args.part;OUT.mkdir(exist_ok=True)
 if part in ('art','all'):art(args.from_pack)
 if part in ('core','all'):core()
