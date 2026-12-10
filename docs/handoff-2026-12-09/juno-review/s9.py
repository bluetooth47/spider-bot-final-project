import FreeCAD, Part, json, math, time
from FreeCAD import Vector as V, Placement, Matrix
out=open('/tmp/juno-review/s9.txt','w')
def P(*a):
    out.write(' '.join(str(x) for x in a)+'\n'); out.flush()
# joints read from the saved assembly (hole axes), absolute x,z
ASM={'EndLegs':{'1':(7.375,13.5),'2':(7.375,38.5),'4':(13.875,13.5),'6':(-23.129,28.829),'7':(-7.693,9.163),'8':(-36.939,2.197),'9':(-28.740,-22.476)},
     'MidLegs':{'1':(32.375,13.5),'2':(32.375,38.5),'4':(25.875,13.5),'6':(4.691,34.303),'7':(10.085,10.917),'8':(-9.544,14.980),'9':(-6.258,-11.819)}}
def sub(a,b): return (a[0]-b[0],a[1]-b[1])
def nrm(a): return math.hypot(a[0],a[1])
def ang(a): return math.atan2(a[1],a[0])
def solve(J,N=120,dirn=-1):
    p1,p2=J['1'],J['2']; E=nrm(sub(J['4'],p1))
    B26=nrm(sub(J['6'],p2)); B68=nrm(sub(J['8'],J['6'])); aB=ang(sub(J['8'],J['6']))-ang(sub(J['6'],p2))
    F47=nrm(sub(J['7'],J['4'])); F79=nrm(sub(J['9'],J['7'])); aF=ang(sub(J['9'],J['7']))-ang(sub(J['7'],J['4']))
    D=nrm(sub(J['7'],J['6'])); G=nrm(sub(J['9'],J['8']))
    P('  lengths E %.3f B26 %.3f B68 %.3f F47 %.3f F79 %.3f D %.3f G %.3f bendB %.2f bendF %.2f'%(E,B26,B68,F47,F79,D,G,math.degrees(aB),math.degrees(aF)))
    def pts(phi,tb,tf):
        p4=(p1[0]+E*math.cos(phi),p1[1]+E*math.sin(phi))
        p6=(p2[0]+B26*math.cos(tb),p2[1]+B26*math.sin(tb)); p8=(p6[0]+B68*math.cos(tb+aB),p6[1]+B68*math.sin(tb+aB))
        p7=(p4[0]+F47*math.cos(tf),p4[1]+F47*math.sin(tf)); p9=(p7[0]+F79*math.cos(tf+aF),p7[1]+F79*math.sin(tf+aF))
        return p4,p6,p7,p8,p9
    def res(phi,tb,tf):
        p4,p6,p7,p8,p9=pts(phi,tb,tf); return (nrm(sub(p6,p7))-D, nrm(sub(p8,p9))-G)
    phi0=ang(sub(J['4'],p1)); tb=ang(sub(J['6'],p2)); tf=ang(sub(J['7'],J['4']))
    frames=[]; worst=0
    for i in range(N):
        phi=phi0+dirn*i*2*math.pi/N
        # sub-step continuation
        if i>0:
            for s in range(1,7):
                ph=phi0+dirn*(i-1+s/6.0)*2*math.pi/N
                for it in range(40):
                    r=res(ph,tb,tf)
                    if abs(r[0])+abs(r[1])<1e-11: break
                    h=1e-7; ra=res(ph,tb+h,tf); rb=res(ph,tb,tf+h)
                    a11=(ra[0]-r[0])/h;a21=(ra[1]-r[1])/h;a12=(rb[0]-r[0])/h;a22=(rb[1]-r[1])/h
                    det=a11*a22-a12*a21
                    dtb=(-r[0]*a22+r[1]*a12)/det; dtf=(-a11*r[1]+a21*r[0])/det
                    m=max(abs(dtb),abs(dtf)); sc=1 if m<0.2 else 0.2/m
                    tb+=dtb*sc; tf+=dtf*sc
        r=res(phi,tb,tf); worst=max(worst,abs(r[0])+abs(r[1]))
        p4,p6,p7,p8,p9=pts(phi,tb,tf)
        frames.append({'1':list(p1),'2':list(p2),'4':list(p4),'6':list(p6),'7':list(p7),'8':list(p8),'9':list(p9)})
    # closure after a full turn
    P('  residual worst %.2e ; closure: frame N-1 -> one more step returns to start within'%worst)
    return frames
def pl(p0,p1,ydep=0):
    ux,uy=p1[0]-p0[0],p1[1]-p0[1]; n=math.hypot(ux,uy); ux,uy=ux/n,uy/n
    return Placement(Matrix(ux,0,-uy,p0[0],0,1,0,ydep,uy,0,ux,p0[1],0,0,0,1))
def seg(p,a,b):
    ax,ay=a;bx,by=b;px,py=p;vx,vy=bx-ax,by-ay;t=max(0,min(1,((px-ax)*vx+(py-ay)*vy)/(vx*vx+vy*vy)));return math.hypot(px-ax-t*vx,py-ay-t*vy)
da=FreeCAD.openDocument('/tmp/juno-review/snap/spoide_assembly.FCStd')
asm={n:da.getObject(n).Shape.copy() for n in ('Leg1_B_B','Leg1_B_F','Leg1_B_D','Leg1_B_G','Leg2_B_B','Leg2_B_F','Leg2_B_D','Leg2_B_G')}
FreeCAD.closeDocument(da.Name)
doc=FreeCAD.openDocument('/tmp/juno-review/snap/spoide_legs.FCStd')
ALL={}
for tag,legn in (('EndLegs',1),('MidLegs',2)):
    P('==',tag)
    fr=solve(ASM[tag]); ALL[tag]=fr
    zs=[f['9'][1] for f in fr]; P('  joint 9 z range %.1f..%.1f (shaft z 13.5), joint 6 z %.1f..%.1f'%(min(zs),max(zs),min(f['6'][1] for f in fr),max(f['6'][1] for f in fr)))
    for lab,(p,a,b) in {'8~seg79':('8','7','9'),'9~seg68':('9','6','8'),'7~seg68':('7','6','8'),'6~seg79':('6','7','9'),'6~seg47':('6','4','7'),'7~seg26':('7','2','6'),'2~seg47':('2','4','7'),'4~seg26':('4','2','6'),'1~seg47':('1','4','7')}.items():
        ds=[seg(f[p],f[a],f[b]) for f in fr]; P('  centreline %s min %.2f @%d'%(lab,min(ds),ds.index(min(ds))))
    sh={k:doc.getObject('%s_%s_Shape'%(k,tag)).Shape for k in 'DGBF'}
    jn={'D':('6','7'),'G':('8','9'),'B':('6','8'),'F':('7','9')}
    def place(f):
        S={}
        for k,(a,b) in jn.items():
            s=sh[k].copy(); s.Placement=pl(f[a],f[b]).multiply(sh[k].Placement); S[k]=s
        return S
    # does pose 0 reproduce the saved assembly copy? (assembly y = 55 + depth)
    S0=place(fr[0])
    for k in 'DGBF':
        a=asm['Leg%d_B_%s'%(legn,k)]; va=[(v.X,v.Y-55.0,v.Z) for v in a.Vertexes]; vb=[(v.X,v.Y,v.Z) for v in S0[k].Vertexes]
        w=max(min((x-p)**2+(y-q)**2+(z-r)**2 for p,q,r in vb) for x,y,z in va)
        P('  pose0 vs assembly copy %s: worst vertex mismatch %.4f mm (%d/%d verts)'%(k,math.sqrt(w),len(va),len(vb)))
    # fork depths for fastener dummies
    cyl=sorted(set((round(f.BoundBox.YMin,2),round(f.BoundBox.YMax,2)) for f in sh['B'].Faces if f.Surface.__class__.__name__=='Cylinder' and abs(f.Surface.Radius-2.05)<1e-3))
    P('  B hole depth spans',cyl)
    fin=cyl[1][0]; fout=cyl[2][1]
    pairs=[('B','F'),('D','B'),('D','F'),('G','B'),('G','F'),('D','G')]
    worst={p:(1e9,None) for p in pairs}; hits={p:[] for p in pairs}
    dum={}; hub=[]
    t0=time.time()
    for i,f in enumerate(fr):
        S=place(f)
        for p in pairs:
            d=S[p[0]].distToShape(S[p[1]])[0]
            if d<1e-6:
                try:
                    c=S[p[0]].common(S[p[1]]); v=c.Volume
                    if v>1e-4:
                        bb=c.BoundBox; hits[p].append((i,round(v,2),'y %.1f..%.1f'%(bb.YMin,bb.YMax)))
                except Exception as e: hits[p].append((i,'ERR'))
            elif d<worst[p][0]: worst[p]=(d,i)
        # fastener dummies r 2.9: head+washer inside (1.9), nut+washer outside (2.7)
        for j,other in (('6','F'),('7','B')):
            x,z=f[j]
            for lab,y0,h in (('in',fin-1.9,1.9),('out',fout,2.7)):
                c=Part.makeCylinder(2.9,h,V(x,y0,z),V(0,1,0))
                for o in (other,'G'):
                    d=c.distToShape(S[o])[0]; key=(j,lab,o)
                    if key not in dum or d<dum[key][0]: dum[key]=(d,i)
        # screw head zone on the hub: r 2.0, depth 3.0..5.6 (y 58.0..60.6)
        x,z=f['1']; c=Part.makeCylinder(2.0,2.6,V(x,3.0,z),V(0,1,0))
        dF=c.distToShape(S['F'])[0]; hub.append(dF)
        if i%20==0: P('   ..pose',i,'t=%.0fs'%(time.time()-t0))
    for p in pairs:
        h=hits[p]
        P('  PAIR %s-%s:'%p, ('OVERLAP in %d poses %s'%(len(h),h[:6])) if h else 'no overlap', 'closest gap %.2f at pose %s'%worst[p] if worst[p][1] is not None else '')
    for key in sorted(dum): P('  FASTENER joint %s %s side vs %s: closest %.2f at pose %d'%(key[0],key[1],key[2],dum[key][0],dum[key][1]))
    P('  HUB screw-head zone vs F: touching/overlapping in %d of %d poses; min %.2f max %.2f'%(sum(1 for d in hub if d<1e-6),len(hub),min(hub),max(hub)))
out2=[]
for tag in ('EndLegs','MidLegs'):
    out2.append({'tag':tag,'source':'solved from hole axes in spoide_assembly.FCStd (legs 1 and 2, side B), absolute assembly x,z; crank steps 3 deg','frames':ALL[tag]})
json.dump(out2,open('/tmp/juno-review/frames-from-cad.json','w'))
P('DONE')
