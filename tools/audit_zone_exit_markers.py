"""Audit compiled map pins; optionally verify coordinates against the Leatrix Forever ZIP."""
from collections import Counter
import csv
from pathlib import Path
import re
import sys
from zipfile import ZipFile

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / '.test-deps'))
from lupa.lua51 import LuaRuntime

lua = LuaRuntime(unpack_returned_tuples=True)
lua.execute("A={}; C_Map={}; LibStub=function() end; UnitFactionGroup=function() return 'Alliance' end")
for name in ('Store', 'Data/Crossings', 'Data/ZoneExits', 'ZoneExits', 'Services'):
    lua.execute('assert(loadstring(...))("Mapperly", A)', (root / (name + '.lua')).read_text(encoding='utf-8-sig'))
lua.execute("A.InitStore({}); A.PlacesForMap=function() return {} end")
addon = lua.globals().A
maps = dict(addon.CrossingData.maps.items())
assert set(addon.ZoneExitLocations.keys()) <= maps.keys()
rows = []
totals = []
for map_id, zone in sorted(maps.items()):
    pins = list(addon.PinsForMap(map_id).values())
    locations = addon.ZoneExitLocations[map_id]
    assert len(pins) == (len(locations) if locations else 0)
    for pin in pins:
        assert addon.ValidPin(pin) and pin.category == 'border' and pin.map == map_id
        assert pin.target in maps and pin.target != map_id
        rows.append((map_id, pin.target, round(pin.x * 100, 1), round(pin.y * 100, 1), pin.description or ''))
    totals.append((map_id, zone.name, len(pins)))
actual = Counter(row[:4] for row in rows)
assert all(n == 1 for n in actual.values())

if len(sys.argv) > 1:
    with ZipFile(sys.argv[1]) as archive:
        icons = archive.read('Leatrix_Maps/Leatrix_Maps_Icons.lua').decode('utf-8-sig')
    reference = Counter()
    for line in icons.splitlines():
        header = re.search(r'--\[\[.+?\]\]\s*\[(\d+)\]\s*=', line)
        if header:
            local_map = int(header[1])
        if not line.lstrip().startswith('{"Arrow"'):
            continue
        match = re.search(r'{"Arrow",\s*([\d.]+),\s*([\d.]+),.*?,\s*(\d+)\s*}', line)
        assert match, line
        target = int(match[3])
        if target != local_map and (local_map, target) != (1426, 1437):
            reference[local_map, target, float(match[1]), float(match[2])] += 1
    supplements = Counter([(2652, 1443, 21.2, 22.4), (1443, 2652, 58.8, 88.7),
                           (1452, 2482, 51.0, 83.9), (2482, 1452, 85.2, 73.6)])
    assert actual == reference + supplements, (actual - reference - supplements, reference - actual)
    print(f'{sum(reference.values())} published cross-zone markers and {sum(supplements.values())} supplemental approaches verified')

out = root / 'output/zone-exit-audit'
out.mkdir(parents=True, exist_ok=True)
for file, columns, records in [
    ('markers.csv', ['map_id', 'destination_id', 'x_percent', 'y_percent', 'passage'], rows),
    ('maps.csv', ['map_id', 'map', 'exit_markers'], totals),
]:
    with (out / file).open('w', encoding='utf-8-sig', newline='') as handle:
        writer = csv.writer(handle)
        writer.writerow(columns)
        writer.writerows(records)
print(f'{len(rows)} bundled exit pins across {sum(count > 0 for _, _, count in totals)} zone maps')
