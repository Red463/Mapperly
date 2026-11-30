"""Check source selection, coordinate conventions, evidence and generated Lua."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / '.test-deps')]
from build_spirit_healers import extract, merge_community, SUPPLEMENTS, COMMUNITY
from lupa.lua51 import LuaRuntime


def spawn(guid, **changes):
    row = dict(guid=str(guid), id='6491', map='0', position_x='123', position_y='-456',
               position_z='20', npcflag=None)
    row.update(changes)
    return 'creature', row


fixtures = [('creature_template', dict(entry='6491', name='Spirit Healer', npcflag='16385')),
            spawn(1), spawn(2), spawn(3, PhaseId='1'), spawn(4, npcflag='1'),
            spawn(5, terrainSwapMap='2'), spawn(6, spawnDifficulties='1'),
            ('graveyard_zone', dict(ID='10', GhostZone='40')),
            ('world_safe_locs', dict(ID='10', MapID='0', Comment='Test graveyard',
                                    LocX='120', LocY='-450', LocZ='20'))]
data = extract(fixtures, [])
assert len(data['locations']) == 1
assert data['locations'][0]['worldX'] == -456
assert data['locations'][0]['worldY'] == 123
assert data['statistics']['duplicateSpawns'] == 1
assert data['statistics']['excludedConditionalSpawns'] == 3
assert data['graveyardCandidates'][0]['worldX'] == -450
assert 'access' not in data['locations'][0], 'do not infer release faction from NPC faction'

audit = json.loads((ROOT / 'Data/SpiritHealers-audit.json').read_text(encoding='utf-8'))
assert audit['complete'] is False
assert audit['statistics']['snapshotHealers'] == 81
assert audit['statistics']['linkedGraveyards'] == 163
assert len({r['id'] for r in audit['locations']}) == len(audit['locations']) == 83
observations = json.loads(SUPPLEMENTS.read_text(encoding='utf-8'))
river = next(r for r in audit['locations'] if r['source'] == 'player-confirmed-release')
assert river == observations[0]['location']
assert river['mapID'] == 2548 and round(river['x'] * 100, 1) == 76.0
assert round(river['y'] * 100, 1) == 54.5

fixture = json.loads(COMMUNITY.read_text(encoding='utf-8'))
merged = merge_community(extract(fixtures, observations), fixture)
new_river = [r for r in merged['locations']
             if r['source'] == 'community-interaction' and r.get('mapID') == 2548]
assert len(new_river) == 1, 'the confirmed Riverglades release and nearby interaction must deduplicate'
assert new_river[0]['x'] == .6203 and new_river[0]['y'] == .8362
assert new_river[0]['worldX'] == -4900.3 and new_river[0]['worldY'] == -9170.3
assert audit['communityAudit']['statistics'] == {
    'inputPositions': 35, 'matchedPositions': 29, 'addedLocations': 1, 'excludedPrelaunchPositions': 5}
assert any(e['locationID'] == river['id'] and e['decision'] == 'corroborates-existing'
           for e in audit['communityAudit']['evidence'] if 'locationID' in e)
assert not any(r.get('sourceBuild', '1.60.1.70755') < '1.60.1.70755'
               for r in audit['locations'])
# Native geometry must agree with the frozen community map check.
native = LuaRuntime()
native.execute('A={};assert(loadstring(...))("Mapperly",A)',
               (ROOT / 'Data/Crossings.lua').read_text(encoding='utf-8'))
for id, geometry in fixture['geometry']['maps'].items():
    assert dict(native.globals().A.CrossingData.maps[int(id)].items()) == geometry
bad = json.loads(COMMUNITY.read_text(encoding='utf-8'))
bad['files']['data/wowf/1.60.1.71139/npcs.json']['npcs']['6491']['positions'][0]['worldX'] += 100
try:
    merge_community(extract(fixtures, observations), bad)
except ValueError as error:
    assert 'disagree' in str(error)
else:
    raise AssertionError('contradictory map/world coordinates accepted')

lua = LuaRuntime()
lua.execute('A={};assert(loadstring(...))("Mapperly",A)',
            (ROOT / 'Data/SpiritHealers.lua').read_text(encoding='utf-8'))
assert len(lua.globals().A.SpiritHealerData.locations) == 83
assert lua.globals().A.SpiritHealerData.graveyardCandidates is None, 'audit candidates must stay out of runtime data'
assert lua.globals().A.SpiritHealerData.complete is False
print('Spirit healer catalogue: selection, coordinates, observation and Lua checks passed')
