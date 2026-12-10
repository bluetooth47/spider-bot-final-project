import FreeCAD, Part, time, itertools, math
out=open('/tmp/juno-review/s2.txt','w')
def P(*a):
    out.write(' '.join(str(x) for x in a)+'\n'); out.flush()
d=FreeCAD.openDocument('/tmp/juno-review/snap/spoide_assembly.FCStd')
objs=[o for o in d.Objects if hasattr(o,'Shape') and not o.Shape.isNull()]
S={o.Name:o.Shape for o in objs}
P('## faces / cylinders')
for n,s in S.items():
    P('OBJ',n,'faces',len(s.Faces),'edges',len(s.Edges))
    for i,f in enumerate(s.Faces):
        su=f.Surface
        if su.__class__.__name__=='Cylinder' and su.Radius<3.2:
            c=su.Center; a=su.Axis; bb=f.BoundBox
            # project bbox centre on axis
            m=FreeCAD.Vector((bb.XMin+bb.XMax)/2,(bb.YMin+bb.YMax)/2,(bb.ZMin+bb.ZMax)/2)
            t=(m-c).dot(a); p=c+a*t
            P('  CYL',n,'F%d'%(i+1),'r=%.3f'%su.Radius,'axis=(%.3f,%.3f,%.3f)'%(a.x,a.y,a.z),'at=(%.3f,%.3f,%.3f)'%(p.x,p.y,p.z),'area=%.2f'%f.Area,'bb=[%.2f %.2f %.2f|%.2f %.2f %.2f]'%(bb.XMin,bb.YMin,bb.ZMin,bb.XMax,bb.YMax,bb.ZMax))
P('## pairs')
names=list(S)
def near(a,b,m=0.6):
    A=S[a].BoundBox;B=S[b].BoundBox
    return not (A.XMin>B.XMax+m or B.XMin>A.XMax+m or A.YMin>B.YMax+m or B.YMin>A.YMax+m or A.ZMin>B.ZMax+m or B.ZMin>A.ZMax+m)
pairs=[(a,b) for a,b in itertools.combinations(names,2) if near(a,b)]
P('npairs',len(pairs))
for a,b in pairs:
    t=time.time()
    try:
        dist=S[a].distToShape(S[b])[0]
    except Exception as e:
        dist='ERR %s'%e
    vol=''
    if not isinstance(dist,str) and dist<1e-6:
        try:
            c=S[a].common(S[b]); vol='common=%.3f'%c.Volume
            if c.Volume>1e-4:
                bb=c.BoundBox; vol+=' cbb=[%.2f %.2f %.2f|%.2f %.2f %.2f]'%(bb.XMin,bb.YMin,bb.ZMin,bb.XMax,bb.YMax,bb.ZMax)
        except Exception as e: vol='commonERR %s'%e
    P('PAIR',a,b,'dist=%s'%(dist if isinstance(dist,str) else '%.4f'%dist),vol,'t=%.1f'%(time.time()-t))
P('DONE')
