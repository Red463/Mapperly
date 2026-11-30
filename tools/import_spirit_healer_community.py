"""Refresh the reduced, pinned EG fixture (explicit online maintainer step)."""
import hashlib
import json
from pathlib import Path
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

ROOT = Path(__file__).resolve().parents[1]
REPOSITORY = 'JIVESCORP/eg-link-output-wowf'
COMMIT = '7ade9ee34008a898c5ae9eba388e0b2017b6fcf8'


def fetch(path):
    url = f'https://raw.githubusercontent.com/{REPOSITORY}/{COMMIT}/{path}'
    with urllib.request.urlopen(url, timeout=30) as source:
        return source.read()


def main():
    with urllib.request.urlopen(
            f'https://api.github.com/repos/{REPOSITORY}/git/trees/{COMMIT}?recursive=1', timeout=30) as source:
        tree = json.load(source)
    if tree.get('truncated') or tree['sha'] != COMMIT:
        raise ValueError('Incomplete or unexpected source tree')
    paths = sorted(row['path'] for row in tree['tree']
                   if row['path'].startswith('data/wowf/') and row['path'].endswith('/npcs.json'))

    def reduce(path):
        raw = fetch(path)
        data = json.loads(raw)
        records = {key: value for key, value in data.get('npcs', {}).items()
                   if 'SpiritHealer' in value.get('interactions', []) or key == '6491'}
        return path, dict(sha256=hashlib.sha256(raw).hexdigest(), meta=data['meta'], npcs=records)

    with ThreadPoolExecutor(max_workers=4) as pool:
        files = dict(pool.map(reduce, paths))
    # Preserve native Forever map bounds so the offline builder can validate
    # world/map coordinate agreement without needing a Lua runtime.
    sys.path.insert(0, str(ROOT / '.test-deps'))
    from lupa.lua51 import LuaRuntime
    lua = LuaRuntime()
    raw = (ROOT / 'Data/Crossings.lua').read_bytes()
    lua.execute('A={};assert(loadstring(...))("Mapperly",A)', raw.decode('utf-8'))
    ids = {point['uiMap'] for file in files.values() for record in file['npcs'].values()
           for point in record.get('positions', [])}
    maps = {}
    for id in sorted(ids):
        native = lua.globals().A.CrossingData.maps[id]
        if native is not None:
            maps[str(id)] = dict(native.items())
    data = dict(repository=REPOSITORY, commit=COMMIT, files=files,
                geometry=dict(source='Data/Crossings.lua', sha256=hashlib.sha256(raw).hexdigest(), maps=maps))
    (ROOT / 'tools/data/spirit-healer-community.json').write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')
    (ROOT / 'Libs/SpiritHealers-Community-CC-BY-4.0.txt').write_bytes(fetch('LICENSE'))
    print('Imported', len(files), 'pinned EG NPC files; reduced to spirit healer records')


if __name__ == '__main__':
    main()
