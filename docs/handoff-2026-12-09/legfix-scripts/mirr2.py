import Part, FreeCAD as App
V=App.Vector
for base in ["B_EndLegs","B_MidLegs","F_EndLegs","F_MidLegs","G_EndLegs","G_MidLegs"]:
    o=Part.read("/tmp/legfix/src/%s_Shape.brep"%base); m=Part.read("/tmp/legfix/src/%s_Mirror_Shape.brep"%base)
    co,cm=o.Solids[0].CenterOfMass,m.Solids[0].CenterOfMass
    d=cm-co
    cands=[]
    if d.Length>0.5: cands.append(("cm",(co+cm)*0.5,V(d).normalize()))
    for i,ax in enumerate(o.Solids[0].PrincipalProperties["FirstAxisOfInertia"],):
        pass
    pp=o.Solids[0].PrincipalProperties
    for k in ("FirstAxisOfInertia","SecondAxisOfInertia","ThirdAxisOfInertia"):
        cands.append((k[:5],(co+cm)*0.5,pp[k]))
    for nm,p,n in cands:
        s=o.mirror(p,n)
        try: c=s.common(m).Volume
        except Exception: c=-1
        print("  MIR %s %s d=%.3f n=(%.4f,%.4f,%.4f) p=(%.3f,%.3f,%.3f) common %.3f / %.3f"%(base,nm,d.Length,n.x,n.y,n.z,p.x,p.y,p.z,c,o.Volume))
