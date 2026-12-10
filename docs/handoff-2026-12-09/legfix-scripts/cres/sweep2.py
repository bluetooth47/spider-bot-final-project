import FreeCAD, Part
d=FreeCAD.openDocument('/home/null/Projects/spider-bot/cad/spoide_legs.FCStd')
for p in ('B','F'):
    for tag in ('EndLegs','MidLegs'):
        o=d.getObject('%s_%s_Shape'%(p,tag)); pl=o.Shape.Placement
        s=Part.read('/tmp/legfix/cres/final_%s_%s_Shape.brep'%(p,tag)); s.Placement=pl; o.Shape=s
src=open('/home/null/Projects/spider-bot/docs/cad-scripts/assembly_check.py').read().replace('doc = FreeCAD.getDocument("spoide_legs")','doc = d')
exec(src)
