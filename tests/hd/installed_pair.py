"""Exercise control callbacks from the two real ZIPs with the project's frame mock."""
from pathlib import Path
from zipfile import ZipFile
import sys
home=Path(__file__).resolve().parents[2]
repo=home
sys.path.insert(0,str(repo/'.test-deps'))
runner=home/'tests/run.py'
setup=runner.read_text().partition('module_names = ')[0]
def archive(name):
 toc=home/('Mapperly.toc' if name=='Mapperly' else 'Mapperly_HDMaps/Mapperly_HDMaps.toc')
 version=next(x.split(':',1)[1].strip() for x in toc.read_text().splitlines() if x.startswith('## Version:'))
 return home/'dist'/(name+'-'+version+'.zip')
def addon(l,z,name,a):
 toc=z.read(f'{name}/{name}.toc').decode('utf-8-sig')
 for entry in toc.splitlines():
  if entry.endswith('.lua') and not entry.startswith(('#','Libs/')):
   l.execute('assert(loadstring(...))("'+name+'",'+a+')',z.read(f'{name}/{entry}').decode('utf-8-sig'))
def login(core,pack,installed,saved):
 ctx={'__file__':str(runner)}
 exec(compile(setup,str(runner),'exec'),ctx)
 l=ctx['lua'];l.execute('packSpace={}; function hooksecurefunc() end')
 addon(l,core,'Mapperly','A')
 l.execute('A.db.useHDMaps=...; A.AttachMap(); A.CreateSettings()',saved)
 l.execute('assert(not A.HDOptions.Available() and not A.hdFooterButton:IsEnabled())')
 if installed:addon(l,pack,'Mapperly_HDMaps','packSpace')
 return l
with ZipFile(archive('Mapperly')) as core,ZipFile(archive('Mapperly_HDMaps')) as pack:
 for installed,saved in [(False,None),(True,None),(True,False),(False,False),(True,False)]:
  l=login(core,pack,installed,saved)
  l.execute("""local installed,saved=...
   local b,c=A.hdFooterButton,A.hdSettingCheck
   assert(b and c and b:IsEnabled()==installed and c:IsEnabled()==installed)
   assert((not not c:GetChecked())==(installed and saved~=false))
   if not installed then
     local h=b.disabledHover;h:GetScript('OnEnter')(h);assert(GameTooltip:GetText()=='Install and enable Mapperly HD Maps to use HD maps.')
     b:GetScript('OnClick')(b);assert(A.db.useHDMaps==saved)
   else
     local initial=A.HDOptions.Enabled();b:GetScript('OnClick')(b);assert(A.db.useHDMaps==not initial and (not not c:GetChecked())==not initial)
     c:SetChecked(initial);c:GetScript('OnClick')(c);assert(A.db.useHDMaps==initial and b:GetText()==(initial and 'HD maps' or 'Standard maps'))
   end
  """,installed,saved)
print('PASS real ZIP load order, core alone, first HD install, remembered Standard after removal/reinstall, disabled hover, and both controls linked to the same saved setting.')
