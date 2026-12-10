import FreeCAD, Part
out=open('/tmp/juno-review/s3.txt','w')
def P(*a):
    out.write(' '.join(str(x) for x in a)+'\n'); out.flush()
d=FreeCAD.openDocument('/tmp/juno-review/snap/spoide_center_body.FCStd')
for n in ['MG90S','ServoB1','ServoA1']:
    s=d.getObject(n).Shape
    P('##',n,'solids',len(s.Solids))
    for i,f in enumerate(s.Faces):
        su=f.Surface; bb=f.BoundBox
        extra=''
        if su.__class__.__name__=='Cylinder':
            extra='r=%.3f axis=(%.2f,%.2f,%.2f) c=(%.3f,%.3f,%.3f)'%(su.Radius,su.Axis.x,su.Axis.y,su.Axis.z,su.Center.x,su.Center.y,su.Center.z)
        P(' F%d'%(i+1),su.__class__.__name__,'area=%.2f'%f.Area,'bb=[%.3f %.3f %.3f|%.3f %.3f %.3f]'%(bb.XMin,bb.YMin,bb.ZMin,bb.XMax,bb.YMax,bb.ZMax),extra)
vs=d.getObject('VarSet')
for p in vs.PropertiesList:
    try: P('VAR',p,getattr(vs,p))
    except: pass
for n in ['ServoCavity1','FlangePocket1','CableExit1','CableChannel','ChannelArch','Block']:
    o=d.getObject(n)
    P(n,[ (p,str(getattr(o,p))) for p in ('Length','Width','Height','Radius','Angle') if hasattr(o,p)], o.Placement, o.ExpressionEngine)
sk=d.getObject('RailSketch'); P('RailSketch',sk.Placement,[ (g.__class__.__name__, str(g)) for g in sk.Geometry]); 
for c in sk.Constraints: P('  C',c)
for n in ['Rail','RailTopBevel','RailBottomBevel','RailCornerBevel']:
    o=d.getObject(n); P(n,[(p,str(getattr(o,p))) for p in ('Length','Type','Size','Midplane','Reversed','SideType') if hasattr(o,p)])
