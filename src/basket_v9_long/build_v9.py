"""From repo root: python src/basket_v9_long/build_v9.py
Requires numpy, scipy, networkx, trimesh 5.2.5 and manifold3d 4.0.0.
"""
from pathlib import Path
import numpy as np
import trimesh as tm

DIR = Path('stl/L_gridfinity_30mm_center_rib')
BASE = DIR / 'basket_140x376_v8_LONG_L.stl'
OUT = DIR / 'basket_140x376_v9_LONG_Balanced.stl'
rib_width, rib_pitch = 2.7, 30
label_w, label_h, skin = 75, 40, 1.8

def box(x,X,y,Y,z,Z):
    return tm.creation.box(bounds=[[x,y,z],[X,Y,Z]])

def boolean(op,*parts):
    return getattr(tm.boolean,op)(parts, engine='manifold')

def opening(x,X,y,Y):
    # Small solid webs in the XY plane at the junctions, no Z overhang.
    d = 1.5
    contour = [(x+d,y),(X-d,y),(X,y+d),(X,Y-d),
               (X-d,Y),(x+d,Y),(x,Y-d),(x,y+d)]
    return tm.convex.convex_hull(np.array([[a,b,z] for a,b in contour for z in (-1,4)]))

def grid():
    r = rib_width/2
    xs = [(11,37.5-r),(37.5+r,67),(73,102.5-r),(102.5+r,129)]
    centers = list(range(38,368,rib_pitch))
    ys = list(zip([8]+[y+r for y in centers],[y-r for y in centers]+[368]))
    holes = [opening(x,X,y,Y) for x,X in xs for y,Y in ys]
    return boolean('difference',box(11,129,8,368,0,3),*holes)

def pocket(cx):
    # Leave existing honeycomb webs behind the flat label surface.
    profile = [(0,36.5),(3,43),(3,57),(0,63.5),(-3,57),(-3,43)]
    return tm.convex.convex_hull(np.array([[cx+x,y,z] for x,z in profile for y in (skin,4)]))

def validate(m):
    assert m.is_volume and m.is_watertight and m.is_winding_consistent
    assert m.body_count == 1 and len(m.split(only_watertight=False)) == 1
    assert np.allclose(m.bounds,[[0,0,0],[140,376,98]],atol=.001,rtol=0)
    assert m.area_faces.min()>0

if __name__ == '__main__':
    base = tm.load_mesh(BASE)
    validate(base)
    window = box(11,129,8,368,-1,8.1)
    shell = boolean('difference',base,window)
    full = boolean('union',shell,grid(),box(67,73,8,368,0,8))
    pockets = [pocket(38.59815+7.85047*i) for i in range(9)]
    result = boolean('difference',full,*pockets)
    validate(result)
    result.export(OUT)
    m = tm.load_mesh(OUT)
    validate(m)
    print('v8, new floor, v9 (mm3)',base.volume,full.volume,m.volume)
    print('Reduction (%)',100*(1-m.volume/base.volume))
    label = box(70-label_w/2,70+label_w/2,0,skin,50-label_h/2,50+label_h/2)
    for part in (label,box(67,73,8,368,0,8),box(0,11,0,376,0,4.5),
                 box(129,140,0,376,0,4.5)):
        assert abs(boolean('intersection',m,part).volume-part.volume)<.01, part.bounds
    # Compare both directions outside the two design regions.
    for a,b in [(m,base),(base,m)]:
        diff = boolean('difference',a,b)
        outside = boolean('difference',diff,window,box(32,108,1.799,4.001,30,70))
        print('Change outside design regions (mm3)',outside.volume)
        assert abs(outside.volume)<.01
    # Actual junctions of the grid and both lower side ribs.
    sample = boolean('intersection',m,box(-1,141,166,210,-1,14))
    assert sample.is_volume and sample.body_count == 1
    sample.export(DIR/'basket_v9_LONG_floor_test.stl')
    print('Sample mm3',sample.volume)
