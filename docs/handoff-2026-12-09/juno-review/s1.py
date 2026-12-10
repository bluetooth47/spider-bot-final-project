import FreeCAD, sys, json
out=open('/tmp/juno-review/s1.txt','w')
def P(*a):
    out.write(' '.join(str(x) for x in a)+'\n'); out.flush()
for f in ['spoide_center_body','spoide_assembly','spoide_legs']:
    d=FreeCAD.openDocument('/tmp/juno-review/snap/%s.FCStd'%f)
    P('=====',f,len(d.Objects))
    for o in d.Objects:
        line=[o.Name,'|',o.Label,'|',o.TypeId]
        try:
            par=[p.Name for p in o.InList]
            line+=['in:',','.join(par[:4])]
        except Exception as e: pass
        if hasattr(o,'Shape') and o.TypeId not in('Sketcher::SketchObject',) :
            try:
                s=o.Shape
                if not s.isNull():
                    b=s.BoundBox
                    line+=['%s solids=%d shells=%d vol=%.1f valid=%s bb=[%.2f %.2f %.2f | %.2f %.2f %.2f]'%(s.ShapeType,len(s.Solids),len(s.Shells),s.Volume,s.isValid(),b.XMin,b.YMin,b.ZMin,b.XMax,b.YMax,b.ZMax)]
                    pl=o.Placement
                    line+=['pl=(%.2f,%.2f,%.2f) rot=%.1f@(%.2f,%.2f,%.2f)'%(pl.Base.x,pl.Base.y,pl.Base.z,pl.Rotation.Angle*57.29578,pl.Rotation.Axis.x,pl.Rotation.Axis.y,pl.Rotation.Axis.z)]
                else: line+=['NULLSHAPE']
            except Exception as e: line+=['ERR',e]
        st=getattr(o,'State',[])
        if st and st!=['Up-to-date']: line+=['state',st]
        P(*line)
    FreeCAD.closeDocument(d.Name)
out.close()
