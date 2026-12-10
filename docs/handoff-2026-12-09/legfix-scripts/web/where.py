import FreeCAD, Part, math
d=FreeCAD.openDocument('/home/null/Projects/spider-bot/cad/spoide_legs.FCStd')
src=open('/home/null/Projects/spider-bot/docs/cad-scripts/assembly_check.py').read().replace('doc = FreeCAD.getDocument("spoide_legs")','doc = d')
exec(src)
for k,tag,cases in ((0,'EndLegs',[('D','F',72),('B','F',28),('D','B',64)]),(1,'MidLegs',[('D','F',88),('B','F',88)])):
    parts={"D":(doc.getObject(f"D_{tag}_Shape").Shape,'6','7'),"G":(doc.getObject(f"G_{tag}_Shape").Shape,'8','9'),"B":(doc.getObject(f"B_{tag}_Shape").Shape,'6','8'),"F":(doc.getObject(f"F_{tag}_Shape").Shape,'7','9')}
    for p,q,i in cases:
        f=FR[k]['frames'][i]; S={}
        for nm,(sh,a,b) in parts.items():
            s=sh.copy(); s.Placement=pl(f[a],f[b],0).multiply(sh.Placement); S[nm]=s
        c=S[p].common(S[q])
        if c.Volume<1e-4: print("  ",tag,p,q,i,"no overlap"); continue
        cm=max(c.Solids,key=lambda x:x.Volume).CenterOfMass if c.Solids else c.BoundBox.Center
        out=[]
        for j in ('6','7','8','9'):
            out.append("%s %.1f"%(j,math.hypot(cm.x-f[j][0],cm.z-f[j][1])))
        print("   %s %s-%s pose %d vol %.2f at y %.2f; dist to joints: %s; bbox %.1fx%.1fx%.1f"%(tag,p,q,i,c.Volume,cm.y,", ".join(out),c.BoundBox.XLength,c.BoundBox.YLength,c.BoundBox.ZLength),flush=True)
