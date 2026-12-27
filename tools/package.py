"""Build an installable ZIP from the TOC version, excluding development files."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import re
import argparse
from build_release_notes import build as build_release_notes

root=Path(__file__).resolve().parents[1]
build_release_notes(root)
version=re.search(r"^## Version:\s*(\S+)", (root/'Mapperly.toc').read_text(encoding='utf-8'), re.M).group(1)
if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+(?:-[A-Za-z0-9.]+)?",version):
    raise ValueError('Invalid addon version')
diagnostic=False
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--taint-diagnostic',action='store_true',help='Include automatic level-up and blocked-action capture')
    diagnostic=parser.parse_args().taint_diagnostic
if diagnostic:
    version+='-capture.3'
out=root/'dist'/('Mapperly-'+version+'.zip')
out.parent.mkdir(exist_ok=True)
source_files={'tools/build_services.py','tools/build_quest_locations.py','tools/build_quest_catalog.py','tools/data/factiontemplate-70959.csv','tests/quest_catalog_builder.py','tests/quest_locations_builder.py'}
source_files.update({'tools/build_walking_paths.py','tools/data/walking-paths-manifest.json'})
source_files.update({'tools/build_walking_portals.py','tests/walking_portals_builder.py'})
source_files.update({'tools/build_water.py','tools/data/water-manifest.json','tools/audit_tram_portals.py','tools/data/native-tram-portals-70959.json'})
source_files.update({'tools/build_trams.py','tools/data/native-tram-service-70959.json','tools/data/native-tram-exits-70959.json'})
source_files.update({'tools/build_release_notes.py'})
source_files.update({'tools/build_service_directory.py','tools/build_vendor_goods.py'})
source_files.update({'tools/build_spirit_healers.py','tools/data/spirit-healer-observations.json','tests/spirit_healers_builder.py'})
source_files.update({'tools/import_spirit_healer_community.py','tools/data/spirit-healer-community.json'})
root_docs={'LICENSE','README.md','NOTICE.md','CHANGELOG.md','Mapperly.toc'}
with ZipFile(out,'w',ZIP_DEFLATED) as archive:
    for path in sorted(root.rglob('*')):
        if not path.is_file():
            continue
        relative=path.relative_to(root)
        if any(part.startswith('.') or part=='__pycache__' for part in relative.parts):
            continue
        if len(relative.parts)==2 and relative.parts[0] in {'Mapperly_Mesh_East','Mapperly_Mesh_West','Mapperly_Mesh_Islands'} and path.suffix in {'.lua','.toc'}:
            archive.write(path,relative.as_posix())
            continue
        include=(len(relative.parts)==1 and (relative.name in root_docs or path.suffix in {'.lua','.xml'}))
        include=include or relative.parts[0] in {'Data','Libs','Media'}
        include=include or (relative.parts[0]=='docs' and 'superpowers' not in relative.parts)
        include=include or relative.as_posix() in source_files
        if include:
            name='Mapperly/'+relative.as_posix()
            if diagnostic and relative.as_posix()=='Mapperly.toc':
                toc=path.read_text(encoding='utf-8')
                toc=re.sub(r'^## Version:.*$', '## Version: '+version, toc, flags=re.M)
                toc=re.sub(r'^(## SavedVariables:[^\n]*)$', r'\1, MapperlyTaintDiagnosticsDB', toc, flags=re.M)
                archive.writestr(name,toc.rstrip()+'\nTaintDiagnostics.lua\n')
            else:
                archive.write(path,name)
    if diagnostic:
        archive.write(root/'tools/diagnostics/TaintDiagnostics.lua','Mapperly/TaintDiagnostics.lua')
print(out)
