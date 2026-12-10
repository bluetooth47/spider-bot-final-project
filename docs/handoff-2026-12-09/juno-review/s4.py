import FreeCAD, Part, Mesh, MeshPart, json, time
out=open('/tmp/juno-review/s4.txt','w')
def P(*a):
    out.write(' '.join(str(x) for x in a)+'\n'); out.flush()
def inv(s):
    so=s.Solids[0] if s.Solids else s
    try: m=sorted(so.PrincipalProperties['Moments'])
    except Exception as e: m=[-1,-1,-1]
    return dict(vol=round(s.Volume,3),area=round(s.Area,3),mom=[round(x,1) for x in m],faces=len(s.Faces),verts=len(s.Vertexes))
d=FreeCAD.openDocument('/tmp/juno-review/snap/spoide_legs.FCStd')
res={}
bodies=[o for o in d.Objects if o.TypeId=='PartDesign::Body']
allgrp=set()
for b in bodies:
    grp=[g.Name for g in b.Group]
    allgrp.update(grp)
    s=b.Shape
    P('BODY',b.Name,'group',len(grp),'tip',b.Tip.Name if b.Tip else None,'base',getattr(b.Tip,'BaseFeature',None) and b.Tip.BaseFeature.Name, 'groupnames',grp[:3],'...',grp[-2:])
    iv=inv(s); res[b.Name]=iv
    P('  INV',json.dumps(iv))
    holes=[]; planes=0
    for i,f in enumerate(s.Faces):
        su=f.Surface
        if su.__class__.__name__=='Cylinder':
            bb=f.BoundBox
            holes.append((round(su.Radius,3),round(bb.YMin,2),round(bb.YMax,2),round(f.Area,2)))
    import collections
    c=collections.Counter(h[0] for h in holes)
    P('  CYLRADII',dict(c))
    P('  R2.05',[h for h in holes if abs(h[0]-2.05)<1e-3])
    P('  R>2.05small',[h for h in holes if 2.06<h[0]<4.0])
    chk=''
    try:
        s.check(True); chk='BOPcheck ok'
    except Exception as e: chk='BOPcheck FAIL '+str(e)[:200].replace('\n',' ')
    P('  ',chk)
    t=time.time()
    m=MeshPart.meshFromShape(Shape=s,LinearDeflection=0.03,AngularDeflection=0.2,Relative=False)
    m.write('/tmp/juno-review/mesh/cad_%s.stl'%b.Name)
    bb=s.BoundBox
    P('  MESH facets',m.CountFacets,'meshvol %.2f'%m.Volume,'t=%.1f'%(time.time()-t),'bb=[%.2f %.2f %.2f|%.2f %.2f %.2f]'%(bb.XMin,bb.YMin,bb.ZMin,bb.XMax,bb.YMax,bb.ZMax))
fb=[o for o in d.Objects if o.TypeId=='PartDesign::FeatureBase']
orph=[o.Name for o in fb if o.Name not in allgrp]
P('FEATUREBASE total',len(fb),'in a body group',len(fb)-len(orph),'orphans',len(orph))
import collections
P('per-body group sizes',{b.Name:len(b.Group) for b in bodies})
sh=d.getObject('Params')
try:
    cells=[c for c in sh.PropertiesList if len(c)<=3 and c[0].isupper() and c[1:].isdigit()]
    for c in sorted(cells,key=lambda c:(int(c[1:]),c[0])): P('CELL',c,sh.getContents(c), getattr(sh,c,None))
except Exception as e: P('sheet err',e)
json.dump(res,open('/tmp/juno-review/legs_inv.json','w'))
P('DONE')
