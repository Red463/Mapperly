"""Build matched startup-layout diagnostics from a normal Mapperly ZIP."""
import argparse
from copy import copy
from pathlib import Path
import re
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
TOC = 'Mapperly/Mapperly.toc'
MAP = 'Mapperly/Map.lua'
LAYOUT_START = '    A.layoutPending=nil\n    local f=A.map\n'
DEFER_HIDDEN_LAYOUT = '''    if not A.layoutReady and not f:IsShown() then
        A.taintTestDeferredLayout=true
        return
    end
'''


def build(base, output):
    collector = (ROOT / 'tools/diagnostics/TaintDiagnostics.lua').read_bytes()
    with ZipFile(base) as source:
        names = source.namelist()
        if len(names) != len(set(names)) or any(not n.startswith('Mapperly/') for n in names):
            raise ValueError('Expected a standard Mapperly release ZIP')
        toc = source.read(TOC).decode('utf-8')
        match = re.search(r'^## Version: (\d+\.\d+\.\d+)\s*$', toc, re.M)
        if not match or 'TaintDiagnostics' in toc or 'Mapperly/TaintDiagnostics.lua' in names:
            raise ValueError('Use a public release ZIP without diagnostics')
        base_version = match.group(1)
        original_map = source.read(MAP).decode('utf-8')
        if original_map.count(LAYOUT_START) != 1:
            raise ValueError('Expected one initial Layout guard location in Map.lua')
        probe_map = original_map.replace(LAYOUT_START, LAYOUT_START + DEFER_HIDDEN_LAYOUT, 1)
        output.mkdir(parents=True, exist_ok=True)
        for profile, map_data in [('control', original_map), ('defer-layout', probe_map)]:
            version = f'{base_version}-taintdiagnostic.3-{profile}'
            diagnostic_toc = re.sub(r'^## Version:.*$', f'## Version: {version}', toc, flags=re.M)
            diagnostic_toc = re.sub(r'^## SavedVariables:.*$',
                                    '## SavedVariables: MapperlyDB, MapperlyTaintDiagnosticsDB',
                                    diagnostic_toc, flags=re.M)
            path = output / f'Mapperly-{version}.zip'
            with ZipFile(path, 'w', ZIP_DEFLATED) as target:
                for item in source.infolist():
                    if item.filename == TOC:
                        data = (diagnostic_toc.rstrip() + '\nTaintDiagnostics.lua\n').encode('utf-8')
                    elif item.filename == MAP:
                        data = map_data.encode('utf-8')
                    else:
                        data = source.read(item.filename)
                    target.writestr(copy(item), data)
                target.writestr('Mapperly/TaintDiagnostics.lua', collector)
            print(path)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path, help='Normal release ZIP to test')
    parser.add_argument('--output', type=Path, default=ROOT / 'dist')
    args = parser.parse_args()
    build(args.base, args.output)
