import FreeCAD, Part
d=FreeCAD.openDocument('/home/null/Projects/spider-bot/cad/spoide_legs.FCStd')
src=open('/home/null/Projects/spider-bot/docs/cad-scripts/assembly_check.py').read().replace('doc = FreeCAD.getDocument("spoide_legs")','doc = d')
exec(src)
