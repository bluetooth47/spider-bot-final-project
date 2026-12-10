exec(open("/tmp/legfix/common.py").read())
import numpy as np
xf=json.load(open("/tmp/legfix/mirror_xf.json"))
for base in ["B_EndLegs","B_MidLegs"]:
    R=np.array(xf[base]["R"]); t=xf[base]["t"]
    P=np.diag([1,1,-1])@R
    s=Part.read("/tmp/legfix/out/%s_Shape.brep"%base)
    M=App.Matrix(*P[0],0,*P[1],0,*P[2],0,0,0,0,1)
    s1=s.copy(); s1.Placement=App.Placement(M)
    s2=s1.mirror(App.Vector(0,0,0),App.Vector(0,0,1))
    s2.translate(App.Vector(*t))
    s2=Part.Shape(s2.Solids[0]) if s2.Solids else s2
    src=Part.read("/tmp/legfix/src/%s_Mirror_Shape.brep"%base)
    pm=np.array([[v.X,v.Y,v.Z] for v in src.Vertexes]); q=np.array([[v.X,v.Y,v.Z] for v in s2.Vertexes])
    bb=max(abs(a-b) for a,b in zip((s2.BoundBox.XMin,s2.BoundBox.YMin,s2.BoundBox.ZMin,s2.BoundBox.XMax,s2.BoundBox.YMax,s2.BoundBox.ZMax),(src.BoundBox.XMin,src.BoundBox.YMin,src.BoundBox.ZMin,src.BoundBox.XMax,src.BoundBox.YMax,src.BoundBox.ZMax)))
    p0=s2.Placement; s2.Placement=App.Placement(); s2.transformShape(p0.toMatrix(),True); s2.Placement=App.Placement()
    s2.exportBrep("/tmp/legfix/out/%s_Mirror_Shape.brep"%base)
    print("   %s_Mirror"%base, stat(s2), "bbdiff %.5f"%bb, "src vol %.3f"%src.Volume, flush=True)
