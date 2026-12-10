import FreeCAD, Part, Mesh, MeshPart, json, time, math
from FreeCAD import Vector as V
out=open('/tmp/juno-review/s5.txt','w')
def P(*a):
    out.write(' '.join(str(x) for x in a)+'\n'); out.flush()
def inv(s):
    so=s.Solids[0] if s.Solids else s
    try: m=sorted(so.PrincipalProperties['Moments'])
    except Exception as e: m=[-1,-1,-1]
    return dict(vol=round(s.Volume,3),area=round(s.Area,3),mom=[round(x,1) for x in m],faces=len(s.Faces),verts=len(s.Vertexes))
L=json.load(open('/tmp/juno-review/legs_inv.json'))
d=FreeCAD.openDocument('/tmp/juno-review/snap/spoide_assembly.FCStd')
S={o.Name:o.Shape for o in d.Objects if hasattr(o,'Shape') and not o.Shape.isNull()}
P('## copies vs legs file')
for n,s in S.items():
    if n.startswith('Leg') and n[-1] in 'DBFG':
        leg=int(n[3]); part=n[-1]
        src='%s_%s'%(part,'EndLegs' if leg in(1,4) else 'MidLegs')
        a=inv(s); b=L[src]
        ok = abs(a['vol']-b['vol'])<0.01 and abs(a['area']-b['area'])<0.01 and all(abs(x-y)<max(1.0,1e-4*y) for x,y in zip(a['mom'],b['mom'])) and a['faces']==b['faces']
        P('COPY',n,src,'OK' if ok else 'MISMATCH',a if not ok else '', b if not ok else '')
P('## A/B mirror (y -> 45.5 - y)')
def vset(s): return [(v.X,v.Y,v.Z) for v in s.Vertexes]
for n,s in S.items():
    if '_B_' in n and n.startswith('Leg'):
        a=S[n.replace('_B_','_A_')]
        vb=vset(s); va=vset(a); worst=0
        for (x,y,z) in va:
            y2=45.5-y
            m=min((x-p)**2+(y2-q)**2+(z-r)**2 for p,q,r in vb)
            worst=max(worst,m)
        P('MIRROR',n,'nverts',len(va),len(vb),'worst %.5f'%math.sqrt(worst))
for a,b in (('ServoBar_A','ServoBar_B'),('HalfA_placed','HalfB'),('ServoA1','ServoB1')):
    vb=vset(S[b]); worst=0
    for (x,y,z) in vset(S[a]):
        worst=max(worst,min((x-p)**2+(45.5-y-q)**2+(z-r)**2 for p,q,r in vb))
    P('MIRROR',a,b,'worst %.5f'%math.sqrt(worst))
P('## front/back mirror legs 1<->4, 2<->3 about x=46.125 (hole axes only, pose differs)')
P('## horn E')
for n in ('Leg1_B_E','Leg3_B_E'):
    for i,f in enumerate(S[n].Faces):
        su=f.Surface; bb=f.BoundBox; ex=''
        if su.__class__.__name__=='Cylinder': ex='r=%.3f c=(%.3f,%.3f,%.3f)'%(su.Radius,su.Center.x,su.Center.y,su.Center.z)
        P(' ',n,'F%d'%(i+1),su.__class__.__name__,'area=%.2f'%f.Area,'bb=[%.3f %.3f %.3f|%.3f %.3f %.3f]'%(bb.XMin,bb.YMin,bb.ZMin,bb.XMax,bb.YMax,bb.ZMax),ex)
P('## F over the shaft end: common of F with r=2.5 cyl on real shaft axis and r=2.5 on modelled hub axis, y 57.5..61')
for k,(xs,xh) in enumerate(((8.625,7.375),(33.625,32.375),(58.625,57.375),(83.625,82.375)),1):
    F=S['Leg%d_B_F'%k]
    for lab,x in (('realshaft',xs),('hub',xh)):
        c=Part.makeCylinder(2.5,3.5,V(x,57.5,13.5),V(0,1,0))
        cm=F.common(c)
        if cm.Volume>1e-6:
            bb=cm.BoundBox; P('  leg',k,lab,'F material over it: vol %.2f ymin %.2f'%(cm.Volume,bb.YMin))
        else: P('  leg',k,lab,'none; dist %.3f'%F.distToShape(c)[0])
P('## hourglass in bowl')
H=S['Abdomen_Hourglass']; B=S['Abdomen_Bowl']
for i,f in enumerate(H.Faces):
    dd=f.distToShape(B)[0]; bb=f.BoundBox
    n=f.normalAt(*f.Surface.parameter(f.CenterOfMass)) if hasattr(f.Surface,'parameter') else None
    P('  HF%d'%(i+1),f.Surface.__class__.__name__,'area=%.2f'%f.Area,'dist2bowl=%.4f'%dd,'n=(%.2f,%.2f,%.2f)'%(n.x,n.y,n.z) if n else '','bb=[%.2f %.2f %.2f|%.2f %.2f %.2f]'%(bb.XMin,bb.YMin,bb.ZMin,bb.XMax,bb.YMax,bb.ZMax))
P('## lid in bowl'); Lid=S['Abdomen_Lid']
for i,f in enumerate(Lid.Faces):
    dd=f.distToShape(B)[0]; bb=f.BoundBox
    P('  LF%d'%(i+1),f.Surface.__class__.__name__,'area=%.2f'%f.Area,'dist2bowl=%.4f'%dd,'bb=[%.2f %.2f %.2f|%.2f %.2f %.2f]'%(bb.XMin,bb.YMin,bb.ZMin,bb.XMax,bb.YMax,bb.ZMax))
P('## rail/slot play: bowl vs each half, per bowl face with dist<0.6')
for hn in ('HalfB',):
    Hh=S[hn]
    for i,f in enumerate(B.Faces):
        bb=f.BoundBox
        if bb.XMax<-6: continue
        dd=f.distToShape(Hh)[0]
        if dd<0.8: P('  BF%d'%(i+1),f.Surface.__class__.__name__,'area=%.2f'%f.Area,'dist=%.4f'%dd,'bb=[%.2f %.2f %.2f|%.2f %.2f %.2f]'%(bb.XMin,bb.YMin,bb.ZMin,bb.XMax,bb.YMax,bb.ZMax))
P('## meshes')
for n in ('Dome','ServoBar_B','ServoBar_A','HalfB','HalfA_placed','Abdomen_Bowl','Abdomen_Lid','Abdomen_Hourglass'):
    s=S[n]; m=MeshPart.meshFromShape(Shape=s,LinearDeflection=0.03,AngularDeflection=0.2,Relative=False)
    m.write('/tmp/juno-review/mesh/cad_%s.stl'%n); bb=s.BoundBox
    P('MESH',n,'facets',m.CountFacets,'meshvol %.2f cadvol %.2f'%(m.Volume,s.Volume),'bb=[%.2f %.2f %.2f|%.2f %.2f %.2f]'%(bb.XMin,bb.YMin,bb.ZMin,bb.XMax,bb.YMax,bb.ZMax))
    try: s.check(True); P('  BOP ok')
    except Exception as e: P('  BOP FAIL',str(e)[:200].replace('\n',' '))
P('DONE')
