"""Run from the root after build.py. Requires trimesh, manifold3d, scipy, networkx."""
import trimesh as t
import numpy as np
from pathlib import Path
p=Path("stl/water_drawer_v1")
parts=[]
for n,offset in enumerate([[0,0,0],[0,350,96.2],[12,83,98],[14,317,98]],1):
    m=t.load(next(p.glob('0%d_*.stl'%n)))
    print(n,m.is_volume,m.body_count,m.area_faces.min(),len(m.split(only_watertight=False)))
    assert m.is_volume and m.body_count==1 and m.area_faces.min()>0 and len(m.split(only_watertight=False))==1
    if n>1: m.vertices*=np.array([1,-1,-1])
    m.apply_translation(offset)
    m.vertices=np.round(m.vertices,5)
    parts.append(m)
def clear(a,b):
    v=t.boolean.intersection([a,b],engine='manifold').volume
    print(round(v,6),end=' ')
    assert abs(v)<.001
for i,a in enumerate(parts):
    for b in parts[:i]: clear(a,b)
assembly=t.util.concatenate(parts)
print('bounds',assembly.bounds)
assert np.allclose(assembly.bounds,[[0,0,0],[140,350,98]])
for i in range(8):
    shutter=parts[-1].copy().apply_translation([0,-18*i,0])
    for b in parts[:-1]:clear(shutter,b)
print('shutter OK')
m=t.load('stl/box_triple_v1_PRINT_45DEG_400p22x400p22x350.stl')
m.apply_transform(t.transformations.rotation_matrix(-np.pi/4,[0,0,1]))
m.apply_translation(-m.bounds[0])
assert np.allclose(m.extents,[446,120,350],atol=.001)
# Check full swept envelope of straight withdrawal. Rear stop is at the Z=0 end.
for x in (5,153,301):
    clear(m,t.creation.box(bounds=[[x,10.01,4],[x+140,108.01,704]]))
print('swept volumes OK')
cup=t.load(p/'05_optional_leak_test.stl')
assert cup.is_volume and cup.body_count==1 and cup.area_faces.min()>0
