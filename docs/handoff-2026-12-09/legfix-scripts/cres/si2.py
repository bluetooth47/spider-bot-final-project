import Part,MeshPart,math
for n in ["B_EndLegs","B_MidLegs","F_EndLegs","F_MidLegs"]:
    s=Part.read("/tmp/legfix/cres/final_%s_Shape.brep"%n)
    m=MeshPart.meshFromShape(Shape=s,LinearDeflection=0.03,AngularDeflection=0.2,Relative=False)
    si=m.getSelfIntersections(); pts=[p[2] for p in si]
    seen=[]
    for p in pts:
        if not any((p-q).Length<1 for q in seen): seen.append(p)
    near=[]
    for p in seen[:4]:
        fs=sorted(((f.distToShape(Part.Vertex(p))[0],i,round(f.Area,2),f.Surface.__class__.__name__) for i,f in enumerate(s.Faces)))[:2]
        near.append((tuple(round(c,1) for c in p),[(round(a,4),b,c,d) for a,b,c,d in fs]))
    print("   %s pairs %d"%(n,len(si)),near,flush=True)
