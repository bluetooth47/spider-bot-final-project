import FreeCAD, Part, Mesh, MeshPart, time, math, random, collections, glob, os
from FreeCAD import Vector as V
out=open('/tmp/juno-review/s7.txt','w')
def P(*a):
    out.write(' '.join(str(x) for x in a)+'\n'); out.flush()
random.seed(7)
bx=Mesh.createBox(10,10,10)
P('foraminate test',bx.foraminate((0,0,0),(1,0,0)))
def sub(a,b): return (a[0]-b[0],a[1]-b[1],a[2]-b[2])
def dot(a,b): return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
def cross(a,b): return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def thick(path,limit=1.2):
    name=os.path.basename(path); m=Mesh.Mesh(path); t0=time.time()
    pts,fac=m.Topology; pts=[(p.x,p.y,p.z) for p in pts]
    N=[];A=[]
    for a,b,c in fac:
        pa,pb,pc=pts[a],pts[b],pts[c]
        n=cross(sub(pb,pa),sub(pc,pa)); l=math.sqrt(dot(n,n))
        if l<1e-12: N.append((0,0,0)); A.append(0); continue
        N.append((n[0]/l,n[1]/l,n[2]/l)); A.append(l/2)
    tot=sum(A); dens=max(0.25,tot/9000.0)
    samples=[]
    for i,(a,b,c) in enumerate(fac):
        if A[i]<=0: continue
        k=A[i]/dens; nk=int(k)+(1 if random.random()<k-int(k) else 0)
        pa,pb,pc=pts[a],pts[b],pts[c]
        for _ in range(nk):
            u=random.random(); v=random.random()
            if u+v>1: u,v=1-u,1-v
            w=1-u-v
            samples.append((i,(pa[0]*w+pb[0]*u+pc[0]*v,pa[1]*w+pb[1]*u+pc[1]*v,pa[2]*w+pb[2]*u+pc[2]*v)))
    thin=[]; nohit=0; hist=collections.Counter()
    for i,p in samples:
        n=N[i]; d=(-n[0],-n[1],-n[2])
        r=m.foraminate(p,d)
        best=None
        for j,h in r.items():
            if j==i: continue
            t=dot(sub(h,p),d)
            if t>0.02 and (best is None or t<best[0]): best=(t,j)
        if best is None: nohit+=1; continue
        t,j=best; opp=dot(N[j],n)
        hist[min(int(t/0.4),10)]+=1
        if t<limit and opp<-0.5: thin.append((t,p,opp))
    P('THICK',name,'samples',len(samples),'nohit',nohit,'thin<%.1f opposed'%limit,len(thin),'(%.2f%% of area ~ %.0f mm2)'%(100.0*len(thin)/max(1,len(samples)),len(thin)*dens),'hist0.4',[hist[k] for k in range(11)],'t=%.0fs'%(time.time()-t0))
    cl=collections.defaultdict(list)
    for t,p,o in thin: cl[(round(p[0]/6),round(p[1]/6),round(p[2]/6))].append((t,p))
    for k,v in sorted(cl.items(),key=lambda kv:-len(kv[1]))[:12]:
        ts=sorted(q[0] for q in v); xs=[q[1][0] for q in v]; ys=[q[1][1] for q in v]; zs=[q[1][2] for q in v]
        P('   CL n=%d (~%.0f mm2) tmin=%.2f tmed=%.2f at x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f'%(len(v),len(v)*dens,ts[0],ts[len(ts)//2],min(xs),max(xs),min(ys),max(ys),min(zs),max(zs)))
S='/tmp/juno-review/snap/'; M='/tmp/juno-review/mesh/'
for f in [S+'abdomen3_bowl.stl',S+'abdomen3_lid.stl',S+'abdomen3_hourglass.stl',S+'body_halfB_rail.stl',M+'cad_ServoBar_B.stl',M+'cad_Dome.stl',
          S+'leg_B_EndLegs.stl',S+'leg_B_MidLegs.stl',S+'leg_F_EndLegs.stl',S+'leg_F_MidLegs.stl',M+'cad_D_EndLegs.stl',M+'cad_D_MidLegs.stl',M+'cad_G_EndLegs.stl',M+'cad_G_MidLegs.stl']:
    try: thick(f)
    except Exception as e: P('ERR',f,e)
# --- B-rep checks
d=FreeCAD.openDocument('/tmp/juno-review/snap/spoide_assembly.FCStd')
B=d.getObject('Abdomen_Bowl').Shape; H=d.getObject('Abdomen_Hourglass').Shape; Lid=d.getObject('Abdomen_Lid').Shape
P('## hourglass seat')
for f in H.Faces:
    if f.Area>400:
        c=f.CenterOfMass; n=f.normalAt(*f.Surface.parameter(c))
        P('  big face n=(%.3f,%.3f,%.3f) c=(%.2f,%.2f,%.2f)'%(n.x,n.y,n.z,c.x,c.y,c.z))
        for off in (-0.6,-0.1,0.1,0.6):
            q=c+n*off
            P('     point %.1f along normal: in bowl=%s in hourglass=%s'%(off,B.isInside(q,1e-4,True),H.isInside(q,1e-4,True)))
P('## side clearances (vertex at face centre -> other part)')
for lab,sh,other in (('hourglass',H,B),('lid',Lid,B)):
    for i,f in enumerate(sh.Faces):
        c=f.CenterOfMass
        dd=Part.Vertex(c).distToShape(other)[0]; bb=f.BoundBox
        P('  %s F%d area=%.1f centre->bowl %.3f bb=[%.2f %.2f %.2f|%.2f %.2f %.2f]'%(lab,i+1,f.Area,dd,bb.XMin,bb.YMin,bb.ZMin,bb.XMax,bb.YMax,bb.ZMax))
P('## bowl wall under/around: bowl bbox z at hourglass, top surface');
for (x,y) in ((-36,22.75),(-50,15),(-20,30),(-36,5),(-70,22.75),(-10,22.75)):
    ln=Part.makeLine(V(x,y,-5),V(x,y,60)); cm=B.common(ln)
    P('  column x=%.0f y=%.2f bowl material z spans'%(x,y),[(round(e.BoundBox.ZMin,2),round(e.BoundBox.ZMax,2)) for e in cm.Edges])
d2=FreeCAD.openDocument('/tmp/juno-review/snap/spoide_legs.FCStd')
P('## per-face area: B-rep vs tessellation')
for bn in ('F_MidLegs','F_EndLegs','G_EndLegs','G_MidLegs','B_EndLegs','B_MidLegs','D_MidLegs'):
    s=d2.getObject(bn).Shape; tv=0
    for i,f in enumerate(s.Faces):
        try:
            vs,ts=f.tessellate(0.02)
            ta=0
            for a,b,c in ts:
                ta+=((vs[b]-vs[a]).cross(vs[c]-vs[a])).Length/2
        except Exception as e: ta=-1
        if abs(ta-f.Area)>max(0.3,0.02*f.Area):
            bb=f.BoundBox
            P('  ',bn,'F%d'%(i+1),f.Surface.__class__.__name__,'brepArea=%.2f tessArea=%.2f'%(f.Area,ta),'wires',len(f.Wires),'valid',f.isValid(),'bb=[%.2f %.2f %.2f|%.2f %.2f %.2f]'%(bb.XMin,bb.YMin,bb.ZMin,bb.XMax,bb.YMax,bb.ZMax))
    sh=s.Shells[0]
    P(' ',bn,'vol %.2f'%s.Volume,'shell closed',sh.isClosed(),'solids',len(s.Solids),'free edges?',len([e for e in s.Edges if len(s.ancestorsOfType(e,Part.Face))<2]))
P('DONE')
