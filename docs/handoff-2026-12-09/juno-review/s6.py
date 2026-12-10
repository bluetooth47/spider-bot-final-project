import FreeCAD, Mesh, time, math, random, collections, glob, os, sys
out=open('/tmp/juno-review/s6.txt','w')
def P(*a):
    out.write(' '.join(str(x) for x in a)+'\n'); out.flush()
random.seed(7)
# sanity of ray API
bx=Mesh.createBox(10,10,10)
P('raytest',bx.nearestFacetOnRay((0,0,0),(1,0,0)), bx.nearestFacetOnRay((0,0,0),(-1,0,0)), bx.nearestFacetOnRay((20,0,0),(1,0,0)))
def sub(a,b): return (a[0]-b[0],a[1]-b[1],a[2]-b[2])
def dot(a,b): return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
def cross(a,b): return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def analyse(path,thick=True):
    name=os.path.basename(path)
    m=Mesh.Mesh(path)
    t0=time.time()
    pts,fac=m.Topology
    pts=[(p.x,p.y,p.z) for p in pts]
    bb=m.BoundBox
    # edges
    ec=collections.Counter()
    for a,b,c in fac:
        for e in ((a,b),(b,c),(c,a)): ec[(min(e),max(e))]+=1
    openE=sum(1 for v in ec.values() if v==1); nm=sum(1 for v in ec.values() if v>2)
    N=[];A=[];C=[]
    deg=0
    for a,b,c in fac:
        pa,pb,pc=pts[a],pts[b],pts[c]
        n=cross(sub(pb,pa),sub(pc,pa)); l=math.sqrt(dot(n,n))
        if l<1e-12: deg+=1; N.append((0,0,0)); A.append(0); C.append(pa); continue
        N.append((n[0]/l,n[1]/l,n[2]/l)); A.append(l/2); C.append(((pa[0]+pb[0]+pc[0])/3,(pa[1]+pb[1]+pc[1])/3,(pa[2]+pb[2]+pc[2])/3))
    info=dict(facets=len(fac),vol=round(m.Volume,2),area=round(m.Area,1),open_edges=openE,nonmanifold_edges=nm,degenerate=deg,components=m.countComponents(),solid=m.isSolid())
    for fn in ('hasNonManifolds','hasSelfIntersections','hasNonUniformOrientedFacets','hasInvalidPoints','hasCorruptedFacets','hasInvalidNeighbourhood'):
        try: info[fn]=getattr(m,fn)()
        except Exception as e: info[fn]='n/a'
    P('STL',name,'bb=[%.2f %.2f %.2f|%.2f %.2f %.2f]'%(bb.XMin,bb.YMin,bb.ZMin,bb.XMax,bb.YMax,bb.ZMax),info)
    # printability: 6 orientations
    tot=sum(A)
    for lab,d in (('-Z',(0,0,-1)),('+Z',(0,0,1)),('-Y',(0,-1,0)),('+Y',(0,1,0)),('-X',(-1,0,0)),('+X',(1,0,0))):
        ext=max(dot(p,d) for p in pts); lo=min(dot(p,d) for p in pts)
        bed=0; over=0
        for n,a,c in zip(N,A,C):
            nd=dot(n,d)
            if nd>0.999 and ext-dot(c,d)<0.06: bed+=a
            elif nd>0.7072: over+=a
        P('   ORIENT down=%s bed=%.0f mm2 overhang>45deg=%.0f mm2 (%.0f%% of area) height=%.1f'%(lab,bed,over,100*over/tot,ext-lo))
    if not thick: return
    # thickness sampling
    dens=1.0 if tot<6000 else tot/9000.0   # mm2 per sample
    samples=[]
    for i,(a,b,c) in enumerate(fac):
        if A[i]<=0: continue
        k=A[i]/dens; nk=int(k)+(1 if random.random()<k-int(k) else 0)
        if nk==0 and A[i]>0.02 and random.random()<0.15: nk=1
        pa,pb,pc=pts[a],pts[b],pts[c]
        for _ in range(nk):
            u=random.random(); v=random.random()
            if u+v>1: u,v=1-u,1-v
            w=1-u-v
            # keep away from facet edges a bit
            samples.append((i,(pa[0]*w+pb[0]*u+pc[0]*v,pa[1]*w+pb[1]*u+pc[1]*v,pa[2]*w+pb[2]*u+pc[2]*v)))
    thin=[]; nohit=0; hist=collections.Counter()
    for i,p in samples:
        n=N[i]; o=(p[0]-n[0]*0.005,p[1]-n[1]*0.005,p[2]-n[2]*0.005)
        r=m.nearestFacetOnRay(o,(-n[0],-n[1],-n[2]))
        if not r: nohit+=1; continue
        j,h=list(r.items())[0]
        t=math.sqrt((h[0]-p[0])**2+(h[1]-p[1])**2+(h[2]-p[2])**2)
        opp=dot(N[j],n)
        hist[min(int(t/0.4),10)]+=1
        if t<1.2 and opp<-0.5: thin.append((t,p,opp))
    P('   THICK samples',len(samples),'nohit',nohit,'thin<1.2 opposed',len(thin),'(%.2f%%)'%(100.0*len(thin)/max(1,len(samples))),'hist(0.4mm bins)',[hist[k] for k in range(11)],'t=%.0fs'%(time.time()-t0))
    cl=collections.defaultdict(list)
    for t,p,o in thin: cl[(round(p[0]/5),round(p[1]/5),round(p[2]/5))].append((t,p))
    for k,v in sorted(cl.items(),key=lambda kv:-len(kv[1]))[:14]:
        tm=min(v)[0]; xs=[q[1][0] for q in v]; ys=[q[1][1] for q in v]; zs=[q[1][2] for q in v]
        P('     CL n=%d tmin=%.2f tmed=%.2f at x %.1f..%.1f y %.1f..%.1f z %.1f..%.1f'%(len(v),tm,sorted(q[0] for q in v)[len(v)//2],min(xs),max(xs),min(ys),max(ys),min(zs),max(zs)))
files=sorted(glob.glob('/tmp/juno-review/snap/*.stl'))+sorted(glob.glob('/tmp/juno-review/mesh/cad_*.stl'))
for f in files:
    b=os.path.basename(f)
    th = not ('Mirror' in b or b.startswith('spoide_center') or b in('cad_ServoBar_A.stl','cad_HalfA_placed.stl'))
    try: analyse(f,th)
    except Exception as e: P('ERR',b,e)
P('DONE')
