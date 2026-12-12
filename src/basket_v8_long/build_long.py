"""Run from repo root with Python, trimesh, numpy, networkx, scipy, manifold3d."""
from pathlib import Path
import numpy as np
import trimesh as tm

DIR = Path('stl/L_gridfinity_30mm_center_rib')
BASE = DIR / 'basket_140x350_v7_rectangular_ribs.stl'
OLD = DIR / 'basket_140x376_v6_LONG_L.stl'
OUT = DIR / 'basket_140x376_v8_LONG_L.stl'

def box(x,X,y,Y,z,Z):
    return tm.creation.box(bounds=[[x,y,z],[X,Y,Z]])

def boolean(op,*parts):
    return getattr(tm.boolean,op)(parts, engine='manifold')

def extend(base, seam, side, floor):
    # Duplicate 26 mm of the original cell pattern, no scaling.
    front = boolean('intersection',base,box(-1,141,-1,seam,-1,99))
    rear = boolean('intersection',base,box(-1,141,seam-26,351,-1,99))
    rear.apply_translation([0,26,0])
    return boolean('union',front,rear,
        box(0,140,seam-floor/2,seam+floor/2,0,4.5),
        *[box(x,x+2.4,seam-side/2,seam+side/2,3,98) for x in (0,137.6)])

def letter():
    # Three attachment lines on the honeycomb. Chamfer the leading edge
    # so the first short spans start between existing ribs at y >= 2.67.
    foot = tm.convex.convex_hull(np.array([[x,y,z] for x in (111.5,130.5)
            for y,z in [(2.8,42.9),(4.5,42.9),(4.5,46.6),(1.2,46.6),(1.2,44.5)]]))
    return boolean('union',foot,box(111.5,114.9,1.2,4.5,45,63))

def validate(m):
    assert m.is_volume and m.is_watertight and m.is_winding_consistent
    assert m.body_count == 1 and len(m.split(only_watertight=False)) == 1
    assert np.allclose(m.bounds,[[0,0,0],[140,376,98]],atol=.001)
    assert m.area_faces.min()>0

if __name__ == '__main__':
    base, old = map(tm.load_mesh,[BASE,OLD])
    assert base.is_volume and np.allclose(base.extents,[140,350,98])
    plain = extend(base,188,4,3)
    result = boolean('union',plain,letter())
    validate(result)
    result.export(OUT)
    reloaded = tm.load_mesh(OUT)
    validate(reloaded)
    print('v6, v8, delta mm3:',old.volume,reloaded.volume,reloaded.volume-old.volume)
    print('L contribution mm3:',result.volume-plain.volume)
    print('splice saving mm3:',extend(base,216,7,7).volume-plain.volume)
    # Test the actual label and bridges before committing to a full print.
    sample = boolean('intersection',reloaded,box(103,141,-1,14,-1,99))
    assert sample.is_volume and sample.body_count == 1
    sample.export(DIR/'basket_v8_LONG_front_test.stl')
    print('Sample:',sample.volume)
