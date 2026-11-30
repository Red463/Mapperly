"""Build an offline spirit-healer catalogue; does not change the installed client."""
from collections import Counter, defaultdict
import hashlib
import json
import math

import build_services as services
from build_quest_locations import SQL_SHA256, integer

ROOT = services.ROOT
TABLES = {'creature_template', 'creature', 'world_safe_locs', 'graveyard_zone'}
SUPPLEMENTS = ROOT / 'tools/data/spirit-healer-observations.json'
COMMUNITY = ROOT / 'tools/data/spirit-healer-community.json'
COMMUNITY_PIN = '7ade9ee34008a898c5ae9eba388e0b2017b6fcf8'
LAUNCH_BUILD = (1, 60, 1, 70755)
MATCH_YARDS = 15


def extract(input_rows, observations):
    templates = {}
    spawns = []
    safe = {}
    links = defaultdict(list)
    for table, row in input_rows:
        if table == 'creature_template':
            templates[integer(row, 'entry')] = row
        elif table == 'creature':
            if integer(row, 'map') in services.MAPS:
                spawns.append(row)
        elif table == 'world_safe_locs':
            safe[integer(row, 'ID')] = row
        elif table == 'graveyard_zone':
            links[integer(row, 'ID')].append(integer(row, 'GhostZone'))
    result = []
    seen = set()
    stats = Counter()
    for row in spawns:
        template = templates.get(integer(row, 'id'), {})
        flags = integer(row, 'npcflag') if row.get('npcflag') is not None else integer(template, 'npcflag')
        if not flags & 0x4000:
            continue
        if (any(integer(row, key) for key in ('phaseUseFlags', 'PhaseId', 'PhaseGroup'))
                or integer(row, 'terrainSwapMap', -1) != -1
                or (row.get('spawnDifficulties') or '0') != '0'):
            stats['excludedConditionalSpawns'] += 1
            continue
        north, east, z = (float(row[k]) for k in ('position_x', 'position_y', 'position_z'))
        if not all(math.isfinite(v) for v in (north, east, z)):
            raise ValueError('Non-finite healer coordinate')
        instance = integer(row, 'map')
        key = (instance, round(east, 3), round(north, 3), round(z, 3))
        if key in seen:
            stats['duplicateSpawns'] += 1
            continue
        seen.add(key)
        result.append(dict(id='spawn:' + row['guid'], npcID=integer(row, 'id'),
                           name=template['name'], instance=instance,
                           worldX=round(east, 3), worldY=round(north, 3), z=round(z, 3),
                           source='snapshot-npc', factionStatus='unknown'))
    for observation in observations:
        row = dict(observation['location'])
        if not (0 <= row['x'] <= 1 and 0 <= row['y'] <= 1):
            raise ValueError('Invalid observed map coordinate')
        result.append(row)
    result.sort(key=lambda r: r['id'])
    graveyards = []
    for id in sorted(links):
        row = safe.get(id)
        if not row:
            stats['linksWithoutSafeLocation'] += 1
            continue
        if integer(row, 'MapID') not in services.MAPS:
            continue
        graveyards.append(dict(id=id, name=row['Comment'] or 'Graveyard',
                               instance=integer(row, 'MapID'), worldX=float(row['LocY']),
                               worldY=float(row['LocX']), z=float(row['LocZ']),
                               ghostAreas=sorted(set(links[id]))))
    stats.update({'snapshotHealers': sum(r['source'] == 'snapshot-npc' for r in result),
                  'observedHealers': len(observations), 'linkedGraveyards': len(graveyards)})
    return dict(schemaVersion=1, complete=False, locations=result,
                graveyardCandidates=graveyards, statistics=dict(sorted(stats.items())))


def lua(value):
    if isinstance(value, dict):
        return '{' + ','.join('[' + lua(k) + ']=' + lua(v) for k, v in value.items()) + '}'
    if isinstance(value, list):
        return '{' + ','.join(lua(v) for v in value) + '}'
    if isinstance(value, bool):
        return 'true' if value else 'false'
    return json.dumps(value, ensure_ascii=False)


def merge_community(data, fixture):
    """Keep precise snapshot/release positions; add distinct live interactions."""
    if (fixture['repository'] != 'JIVESCORP/eg-link-output-wowf'
            or fixture['commit'] != COMMUNITY_PIN):
        raise ValueError('Unexpected community provenance')
    maps = fixture['geometry']['maps']
    evidence = []
    stats = Counter()

    def world(row):
        if 'worldX' in row:
            return row['instance'], row['worldX'], row['worldY']
        native = maps.get(str(row.get('mapID')))
        if native:
            return (native['instance'], native['west'] - row['x'] * native['width'],
                    native['north'] - row['y'] * native['height'])
        return None

    # Newest build first; older observations only fill distinct locations.
    files = sorted(fixture['files'].items(),
                   key=lambda item: (tuple(map(int, item[0].split('/')[2].split('.'))), item[0]), reverse=True)
    for path, file in files:
        if file['meta']['license'] != 'CC BY 4.0':
            raise ValueError('Unexpected community licence')
        build = tuple(map(int, path.split('/')[2].split('.')))
        for npc_id, record in sorted(file['npcs'].items()):
            if 'SpiritHealer' not in record.get('interactions', []):
                continue
            for index, point in enumerate(record.get('positions', [])):
                proof = dict(path=path, npcID=int(npc_id), positionIndex=index, position=point,
                             sourceSha256=file['sha256'])
                evidence.append(proof)
                stats['inputPositions'] += 1
                if build < LAUNCH_BUILD:
                    proof['decision'] = 'excluded-prelaunch'
                    stats['excludedPrelaunchPositions'] += 1
                    continue
                native = maps.get(str(point['uiMap']))
                values = [point[k] for k in ('mapX', 'mapY', 'worldX', 'worldY')]
                if (not native or point['instance'] != native['instance']
                        or not all(isinstance(v, (float, int)) and math.isfinite(v) for v in values)
                        or not 0 <= point['mapX'] <= 1 or not 0 <= point['mapY'] <= 1):
                    raise ValueError('Invalid community coordinate')
                east = native['west'] - point['mapX'] * native['width']
                north = native['north'] - point['mapY'] * native['height']
                # EG worldX is SQL north, not Mapperly/HBD worldX (east).
                error = math.hypot(east - point['worldY'], north - point['worldX'])
                if error > 2:
                    raise ValueError('Community map/world coordinates disagree')
                proof['mapWorldErrorYards'] = round(error, 3)
                nearest = None
                for row in data['locations']:
                    position = world(row)
                    if position and position[0] == point['instance']:
                        distance = math.hypot(position[1] - point['worldY'], position[2] - point['worldX'])
                        if distance <= MATCH_YARDS and (nearest is None or distance < nearest[0]):
                            nearest = distance, row['id']
                if nearest:
                    proof.update(decision='corroborates-existing', locationID=nearest[1],
                                 distanceYards=round(nearest[0], 3))
                    stats['matchedPositions'] += 1
                    continue
                id = f'community:{point["uiMap"]}:{npc_id}:{point["worldX"]}:{point["worldY"]}'
                data['locations'].append(dict(id=id, npcID=int(npc_id), name=record['name'],
                                             mapID=point['uiMap'], x=point['mapX'], y=point['mapY'],
                                             instance=point['instance'], worldX=point['worldY'],
                                             worldY=point['worldX'], source='community-interaction',
                                             factionStatus='unknown', sourceBuild=path.split('/')[2]))
                proof.update(decision='added', locationID=id)
                stats['addedLocations'] += 1
    data['locations'].sort(key=lambda row: row['id'])
    data['statistics']['communityHealers'] = stats['addedLocations']
    data['communityAudit'] = dict(repository=fixture['repository'], commit=fixture['commit'],
                                  matchYards=MATCH_YARDS, statistics=dict(stats), evidence=evidence)
    return data


def build():
    sql = services.CACHE / services.WORLD
    with sql.open('rb') as source:
        if hashlib.file_digest(source, 'sha256').hexdigest() != SQL_SHA256:
            raise ValueError('Forever SQL snapshot hash mismatch')
    observations = json.loads(SUPPLEMENTS.read_text(encoding='utf-8'))
    data = extract(services.rows(sql, TABLES), observations)
    merge_community(data, json.loads(COMMUNITY.read_text(encoding='utf-8')))
    data['snapshot'] = 'Forever TDB 2026-10-14'
    # Graveyard records are audit evidence, not additional healer markers.
    runtime = {key: value for key, value in data.items() if key not in {'communityAudit', 'graveyardCandidates'}}
    (ROOT / 'Data/SpiritHealers.lua').write_text(
        '-- Generated by tools/build_spirit_healers.py. GPL-2.0 and CC BY 4.0 components; see SpiritHealers-SOURCES.md.\n'
        'local _,A=...\nA.SpiritHealerData=' + lua(runtime) + '\n', encoding='utf-8', newline='\n')
    (ROOT / 'Data/SpiritHealers-audit.json').write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')
    print(json.dumps(data['statistics'], sort_keys=True))


if __name__ == '__main__':
    build()
