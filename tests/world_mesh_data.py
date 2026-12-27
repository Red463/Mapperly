"""Check every shipped tile, including reciprocal joins across ADT borders."""
import base64
import re
import struct
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIRECTIONS = [0, 1, -1, 64, -64]


def verify(folder):
    files = (folder/(folder.name+'.toc')).read_text().splitlines()
    assert '## LoadOnDemand: 1' in files and files[-1]=='Register.lua'
    assert {line for line in files if line.endswith('.lua')} == {path.name for path in folder.glob('*.lua')}
    counts, levels, joins = {}, {}, {}
    for name in files:
        if not name.startswith('Tiles'):
            continue
        for line in (folder/name).read_bytes().splitlines()[1:]:
            key, encoded = re.fullmatch(rb'pack\[(-?\d+)\]="([A-Za-z0-9+/=]+)"', line).groups()
            key = int(key)
            if key < 0:
                levels[-1-key] = len(encoded)
                continue
            assert key not in counts
            data = zlib.decompress(base64.b64decode(encoded, validate=True))
            count = int.from_bytes(data[:2], 'little')
            counts[key] = count
            offsets = [int.from_bytes(data[i:i+3], 'little') for i in range(2,2+3*(258+count),3)]
            assert offsets[0]==2+3*len(offsets) and offsets[-1]==len(data) and offsets==sorted(offsets)
            cells = memoryview(data)[offsets[0]:offsets[256]].cast('H')
            assert set(cells)==set(range(1,count+1))
            for index in range(1,count+1):
                start,end = offsets[256+index:258+index]
                assert end-start>=35 and (end-start-8)%9==0
                region = struct.unpack_from('<H',data,start+6)[0]
                assert 1<=region<=levels[key//4096]
                for x,y,z,neighbor,direction in struct.iter_unpack('<HHHHB',memoryview(data)[start+8:end]):
                    assert x<=2048 and y<=2048
                    if not direction:
                        assert neighbor<=count
                    elif neighbor:
                        dest = key+DIRECTIONS[direction]
                        assert key//4096==dest//4096
                        joins[key,index,dest,neighbor] = region
    for (a,i,b,j),region in joins.items():
        assert joins[b,j,a,i]==region
    print(folder.name, len(counts),'populated tiles,',sum(counts.values()),'polygons,',len(joins)//2,'seams')


if __name__ == '__main__':
    for label in ['Islands','East','West']:
        verify(ROOT/('Mapperly_Mesh_'+label))
