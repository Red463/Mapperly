"""Exercise the packaged tile loaders and actual Lua 5.1 walking engine."""
import base64
import json
import sys
import zlib
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from benchmark_route_matrix import ROOT, runtime


def world_runtime(**options):
    lua = runtime(**options)

    def files(name):
        folder = ROOT / name
        toc = (folder / (name+'.toc')).read_text()
        return lua.table_from([(folder/line).read_bytes() for line in toc.splitlines() if line.endswith('.lua')])

    lua.globals().packFiles = files
    lua.globals().inflate = lambda data: zlib.decompress(base64.b64decode(data, validate=True))
    lua.execute("""
        Enum=Enum or {}
        Enum.CompressionMethod={Zlib=0}
        C_EncodingUtil={DecodeBase64=function(data) return data end,
            DecompressString=function(data,method) assert(method==0);return inflate(data) end}
        loaded={}
        C_AddOns={LoadAddOn=function(name)
            assert(not loaded[name])
            local pack={}
            for _,s in ipairs(packFiles(name)) do assert(loadstring(s))(name,pack) end
            loaded[name]=true
            return true
        end}
        InCombatLockdown=function()return false end
    """)
    return lua

# Fixed pairs in hundredths of a percent. Exercise every map, including
# overlapping artwork, the battlegrounds and the 2521/2665 alias.
PAIRS = {
    1411: (2493, 5423, 2682, 5508),
    1412: (7575, 4697, 7737, 4782),
    1413: (5680, 1647, 5779, 1732),
    1416: (5371, 7053, 5728, 7138),
    1417: (7043, 5884, 7321, 5969),
    1418: (4456, 7066, 4858, 7151),
    1419: (3324, 3571, 3623, 3656),
    1420: (5487, 4249, 5708, 4334),
    1421: (4800, 7222, 5038, 7307),
    1422: (3562, 7881, 3795, 7966),
    1423: (4787, 3626, 5019, 3711),
    1424: (6376, 1620, 6689, 1705),
    1425: (4585, 5745, 4845, 5830),
    1426: (5599, 5948, 5802, 6033),
    1427: (2433, 3804, 2881, 3889),
    1428: (4262, 5281, 4603, 5366),
    1429: (1798, 1987, 2086, 2072),
    1430: (1906, 4398, 2306, 4483),
    1431: (2299, 7213, 2669, 7298),
    1432: (6944, 4302, 7307, 4387),
    1433: (3306, 3485, 3767, 3570),
    1434: (5870, 3314, 6027, 3399),
    1435: (8121, 1907, 8557, 1992),
    1436: (4043, 7892, 4329, 7977),
    1437: (3282, 2313, 3524, 2398),
    1438: (3551, 3018, 3747, 3103),
    1439: (5508, 1873, 5661, 1958),
    1440: (3215, 4578, 3388, 4663),
    1441: (7540, 7781, 7767, 7866),
    1442: (3276, 6977, 3481, 7062),
    1443: (5974, 7257, 6196, 7342),
    1444: (2833, 4380, 2977, 4465),
    1445: (3264, 8107, 3454, 8192),
    1446: (2014, 4144, 2159, 4229),
    1447: (4468, 5026, 4665, 5111),
    1448: (2599, 5652, 2773, 5737),
    1449: (3716, 4812, 3986, 4897),
    1450: (3706, 6785, 4139, 6870),
    1451: (3692, 8010, 3979, 8095),
    1452: (3531, 3523, 3672, 3608),
    1453: (4882, 4811, 5458, 4896),
    1454: (3539, 3250, 4252, 3335),
    1455: (5726, 1606, 6991, 1691),
    1456: (7428, 7105, 8386, 7190),
    1457: (4741, 6981, 5686, 7066),
    1458: (3444, 5780, 4486, 5865),
    1459: (2114, 5797, 2350, 5882),
    1460: (5301, 6989, 6174, 7074),
    1461: (5744, 7096, 6313, 7181),
    2482: (7238, 4371, 7526, 4456),
    2521: (6537, 4918, 6717, 5003),
    2524: (4870, 3030, 5389, 3115),
    2548: (2223, 1873, 2429, 1958),
    2652: (2976, 7670, 3464, 7755),
    2665: (4347, 2414, 4527, 2499),
}

def main():
    from itertools import permutations
    from audit_city_navigation import POINTS
    zones = json.loads((ROOT/'tools/roads/zones.json').read_bytes())['zones']
    assert set(PAIRS) == {z['id'] for z in zones if z['type'] >= 3}
    fallback = world_runtime()
    fallback.execute("""
        local attempts=0
        C_AddOns.LoadAddOn=function() attempts=attempts+1;return false,'DISABLED' end
        local a,b={mapID=1429,x=.423,y=.666},{mapID=1429,x=.837,y=.694}
        local plan=assert(A.Journey.Plan(a,b,{walkingOnly=true}))
        assert(not plan.cityMesh and A.Terrain.Validate(plan.legs[1]))
        assert(not A.WorldMesh.Get(a.mapID) and attempts==1)
    """)
    del fallback
    lua = world_runtime()
    lua.execute("""
    local W=A.WorldMesh
    InCombatLockdown=function()return true end
    assert(not W.Get(1429) and not next(loaded))
    InCombatLockdown=function()return false end
    local api=C_EncodingUtil
    C_EncodingUtil=nil
    assert(not W.Get(1429) and not next(loaded))
    C_EncodingUtil=api
    assert(W.Get(1429) and loaded.Mapperly_Mesh_East and not loaded.Mapperly_Mesh_West)
    assert(W.Get(1436).pack==W.Get(1429).pack)
    """)
    verify = lua.eval("""function(m,x,y,n,u,v,mixed)
        local J,M=A.Journey,A.CityMesh
        local a,b={mapID=m,x=x/100,y=y/100},{mapID=n,x=u/100,y=v/100}
        local plan,why=J.Plan(a,b,{walkingOnly=not mixed,allowSwimming=false,faction='Alliance'})
        assert(plan,why)
        assert(plan.cityMesh or plan.hasMesh,'terrain fallback')
        if mixed=='tram' then
            assert(plan.hasTransports and plan.legs[2].transport.kind=='tram')
        elseif m~=n then assert(#plan.legs==2) end
        local tiles={}
        for _,leg in ipairs(plan.legs) do
            if leg.kind=='walk' then
                assert(leg.cityMesh,'missing mesh on leg '..leg.mapID)
                for i,p in ipairs(leg.points) do
                    assert(M.Segment(leg.points[i-1] or p,p),'invalid segment '..i)
                    tiles[math.floor(p.poly/65536)]=true
                end
            end
        end
        if mixed~='tram' then
            J.Install(plan)
            for i,q in ipairs(plan.points) do
                local p={mapID=q.mapID,x=q.x,y=q.y}
                if not q.mapID then p=assert(A.TravelNetwork.Transform(q,J.MapID())) end
                local bend,reason=J.Update(p,true)
                if i==#plan.points then assert(reason=='arrived',reason or 'failed arrival')
                elseif not J.crossing and bend then
                    assert(J.index>i,'stalled at '..i..'/'..#plan.points..' '..tostring(reason))
                end
            end
            J.Clear()
        end
        local count=0
        for _ in pairs(tiles) do count=count+1 end
        return count
    end""")
    def check(*args):
        try:
            return verify(*args)
        except Exception as err:
            raise AssertionError(args) from err

    for m, (x,y,u,v) in PAIRS.items():
        check(m,x/100,y/100,m,u/100,v/100)
    print('Routes on all', len(PAIRS), 'local maps')
    for m, sites in POINTS.items():
        for a,b in permutations(sites,2):
            check(m,*a,m,*b)
    print('36 directed capital routes')
    goldshire = (1429,42.3,66.6)
    stormwind = (1453,60.4,75.3)
    assert check(*goldshire,1429,83.7,69.4) >= 3
    for a,b in [(goldshire,stormwind),(goldshire,(1436,56,47)),((1411,52,43.5),(1454,54.1,68.4))]:
        check(*a,*b)
        check(*b,*a)
    check(*stormwind,*goldshire,True)
    check(*goldshire,*stormwind,True)
    check(*stormwind,1455,33.2,65.3,'tram')
    print('Tile seams, zone handoffs and tram approaches passed')


if __name__ == '__main__':
    main()
