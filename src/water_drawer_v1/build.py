"""Run from repository root with CadQuery 2.7.0. All dimensions in mm."""
import cadquery as c
from pathlib import Path
out=Path('stl/water_drawer_v1')
out.mkdir(exist_ok=True,parents=True)
W,D,H=140,350,93.8
wall,base,R=2.7,3,13
lid_t,cap_t=2.4,1.8
seat=H+lid_t
def rect(w,d,z,h,r,x=70,y=175):
    a=c.Workplane("XY",origin=(x,y,z)).box(w,d,h,centered=(True,True,False))
    return a.edges('|Z').fillet(r) if r else a

def profile(x,w,pts):
    return c.Workplane("YZ",origin=(x,0,0)).polyline(pts).close().extrude(w)

outer=rect(W,D,0,H,R)
cavity=rect(W-2*wall,D-2*wall,base,H,R-wall).edges('<Z').fillet(7)
# Internal solid behind the finger scoop. Both lower and upper ramps are 45 degrees.
boss=profile(25,90,[(-2,52),(3,52),(18,67),(18,76),(3,91),(-2,91)])
boss=boss.edges('|Z').fillet(5)
recess=profile(29,82,[(-3,58),(4,58),(14,68),(14,74),(0,88),(-3,88)])
recess=recess.edges('|Z').fillet(3)
tank=outer.cut(cavity.cut(boss)).cut(recess)

# Print the deck and covers upside down. No supports in the reservoir.
lid=rect(W,D,H,lid_t,R)
lid=lid.cut(rect(100,58,H-1,5,9,y=48))
ys=[92+18*i for i in range(13)]
for y in ys:
    lid=lid.cut(rect(100,8,H-1,5,3.8,y=y))
# Center the deck in the tank with short guides, leaving the grip clear.
for x in (4.7,135.3):
    for y in (46,175,304):
        lid=lid.union(rect(2.7,36,H-6,6.1,1.2,x,y))
for x in (19,121):
    lid=lid.union(rect(10,2.7,H-6,6.1,1.2,x,4.7))
lid=lid.union(rect(80,2.7,H-6,6.1,1.2,y=345.3))
for y in (119,245):
    lid=lid.union(rect(116,1.8,43,H-43+.1,.85,y=y))
    lid=lid.union(profile(12,116,[(y-3.3,H+.05),(y-.9,H-2.4),(y+.9,H-2.4),(y+3.3,H+.05)]))

# Lower edge of the removable gauge is 55 mm above the inner floor.
lid=lid.union(rect(22,2.7,58,H-58+.1,1.3,y=78.6))
cover=rect(116,70,seat,cap_t,11,y=48)
rim=rect(98.6,56.6,seat-4,4.1,8.3,y=48).cut(rect(95,53,seat-5,6,6.5,y=48))
cover=cover.union(rim)
# Lift this shutter and reposition it in the slotted deck. Two keys locate it.
mask=rect(112,108,seat,cap_t,6,y=263)
for y in (218,308):
    mask=mask.union(rect(98.6,6.6,seat-3.6,3.7,3.1,y=y).cut(rect(95,3,seat-4,5,1.4,y=y)))

def save(name,part,flip=False):
    if flip:
        part=part.rotate((0,0,0),(1,0,0),180)
    s=part.val()
    assert s.isValid() and len(s.Solids())==1
    b=s.BoundingBox()
    print(name,round(s.Volume()/1000,3),[round(i,3) for i in (b.xlen,b.ylen,b.zlen)])
    s.translate((-b.xmin,-b.ymin,-b.zmin)).exportStl(str(out/(name+'.stl')),tolerance=.045,angularTolerance=.16,relative=False)
save('01_tank',tank)
save('02_lid',lid,True)
save('03_fill_cap',cover,True)
save('04_vent_shutter',mask,True)
for level in [48,58,68]:
    print('water mm / litres',level,cavity.cut(boss).intersect(rect(W,D,0,level,0)).val().Volume()/1e6)
# Optional test cup uses the same base transition and corner radii.
cup=rect(70,80,0,66,R).cut(rect(70-2*wall,80-2*wall,base,68,R-wall).edges('<Z').fillet(7))
save('05_optional_leak_test',cup)
