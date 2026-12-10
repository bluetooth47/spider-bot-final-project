import FreeCAD, Part, math
from FreeCAD import Vector as V
out=open('/tmp/juno-review/s8.txt','w')
def P(*a):
    out.write(' '.join(str(x) for x in a)+'\n'); out.flush()
def holes(s):
    hs=[]
    for f in s.Faces:
        su=f.Surface
        if su.__class__.__name__=='Cylinder' and abs(su.Radius-2.05)<1e-3:
            bb=f.BoundBox; m=V((bb.XMin+bb.XMax)/2,(bb.YMin+bb.YMax)/2,(bb.ZMin+bb.ZMax)/2)
            a=su.Axis; c=su.Center; hs.append(c+a*((m-c).dot(a)))
    return hs
def chir(s):
    C=(s.Solids[0] if s.Solids else s).CenterOfMass; hs=sorted(holes(s),key=lambda h:-(h-C).Length)
    if len(hs)>=3:
        a,b,c=[h-C for h in hs[:3]]; ds=[round((h-C).Length,2) for h in hs]
    else:
        tip=max((v.Point for v in s.Vertexes),key=lambda p:(p-C).Length)
        hs=sorted(hs,key=lambda h:(h-tip).Length); a,b,c=hs[0]-C,hs[1]-C,tip-C; ds=[round((h-C).Length,2) for h in hs]+[round((tip-C).Length,2)]
    return round(a.cross(b).dot(c),1), ds
d2=FreeCAD.openDocument('/tmp/juno-review/snap/spoide_legs.FCStd')
P('## handedness (signed volume; sign flips for a mirror image)')
src={}
for part in 'BFG':
    for kind in ('EndLegs','MidLegs'):
        for suf in ('','_Mirror'):
            n='%s_%s%s'%(part,kind,suf); src[n]=chir(d2.getObject(n).Shape); P('  SRC',n,src[n])
# slice volume
def slicevol(s,n=240):
    bb=s.BoundBox; y0=bb.YMin; y1=bb.YMax; h=(y1-y0)/n; tot=0; bad=0
    for i in range(n):
        y=y0+(i+0.5)*h
        try:
            ws=s.slice(V(0,1,0),y)
            if not ws: continue
            f=Part.makeFace(ws,'Part::FaceMakerBullseye'); tot+=f.Area*h
        except Exception as e: bad+=1
    return tot,bad
for n in ('D_EndLegs','F_MidLegs','G_MidLegs','G_EndLegs','B_EndLegs'):
    s=d2.getObject(n).Shape; v,bad=slicevol(s)
    P('SLICEVOL',n,'slices %.1f (bad %d)  brep.Volume %.1f'%(v,bad,s.Volume))
FreeCAD.closeDocument(d2.Name)
d=FreeCAD.openDocument('/tmp/juno-review/snap/spoide_assembly.FCStd')
for k in (1,2,3,4):
    for side in 'BA':
        for part in 'BFG':
            n='Leg%d_%s_%s'%(k,side,part); c=chir(d.getObject(n).Shape)
            kind='EndLegs' if k in (1,4) else 'MidLegs'
            o=src['%s_%s'%(part,kind)]; mi=src['%s_%s_Mirror'%(part,kind)]
            m='original' if abs(c[0]-o[0])<abs(c[0]-mi[0]) else 'MIRROR'
            P('  ASM',n,c[0],'-> matches',m)
B=d.getObject('Abdomen_Bowl').Shape; HB=d.getObject('HalfB').Shape
P('## bowl: material spans along x at slot/lid-recess corner (B-side slot y 31.6..42.4)')
for y in (33.0,37.0,41.0,42.2,43.2,45.0,20.0):
    for z in (0.3,0.8,1.4,1.9,2.5):
        ln=Part.makeLine(V(-9,y,z),V(0.5,y,z)); cm=B.common(ln)
        P('  y=%.1f z=%.1f solid x-spans'%(y,z),[(round(e.BoundBox.XMin,2),round(e.BoundBox.XMax,2)) for e in cm.Edges])
P('## bowl: material spans along y at bottom rim, x=-40'); 
for z in (0.3,1.0,1.9,2.5,10):
    ln=Part.makeLine(V(-40,-11,z),V(-40,0,z)); cm=B.common(ln)
    P('  z=%.1f y-spans'%z,[(round(e.BoundBox.YMin,2),round(e.BoundBox.YMax,2)) for e in cm.Edges])
P('## body: tab screw line into the wall (x=21.125 z=27), y 45.5 -> 30'); 
ln=Part.makeLine(V(21.125,45.5,27),V(21.125,23,27)); cm=HB.common(ln)
P('  solid y-spans',[(round(e.BoundBox.YMin,2),round(e.BoundBox.YMax,2)) for e in cm.Edges])
P('## body: front/rear face openings: is material present along x at y=22.75+5, z=38-32.5 (old box channel position)')
for (y,z) in ((27.75,5.5),(27.0,6.5),(26.0,4.0)):
    ln=Part.makeLine(V(-1,y,z),V(93,y,z)); cm=HB.common(ln)
    P('  y=%.2f z=%.2f solid x-spans'%(y,z),[(round(e.BoundBox.XMin,2),round(e.BoundBox.XMax,2)) for e in cm.Edges])
SB=d.getObject('ServoBar_B').Shape
P('## servo bar: wall under insert pocket at x=7.375, column z')
for y in (53.5,55.0,56.3):
    ln=Part.makeLine(V(7.375,y,34),V(7.375,y,44)); cm=SB.common(ln)
    P('  y=%.1f z-spans'%y,[(round(e.BoundBox.ZMin,2),round(e.BoundBox.ZMax,2)) for e in cm.Edges])
d3=FreeCAD.openDocument('/tmp/juno-review/snap/spoide_center_body.FCStd')
o=d3.getObject('CableChannel'); P('CableChannel props',[(p,str(getattr(o,p))) for p in o.PropertiesList if p in('Suppressed','Refine','Placement','Length','Width','Height','AttachmentOffset','MapMode','State')], 'state',o.State)
cb=d3.getObject('CenterBody'); P('body feature order',[g.Name for g in cb.Group if g.TypeId!='App::Origin'])
P('tip',cb.Tip.Name)
P('DONE')
