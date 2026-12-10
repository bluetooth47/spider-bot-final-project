import FreeCAD, Part, math
exec(open('/tmp/legfix/cres/sweep.py').read())
k,tag=1,'MidLegs'
parts={"D":(doc.getObject(f"D_{tag}_Shape").Shape,'6','7'),"F":(doc.getObject(f"F_{tag}_Shape").Shape,'7','9')}
for i in (0,40,80):
    f=FR[k]['frames'][i]; S={}
    for nm,(sh,a,b) in parts.items():
        s=sh.copy(); s.Placement=pl(f[a],f[b],0).multiply(sh.Placement); S[nm]=s
    c=S['D'].common(S['F'])
    for so in c.Solids:
        cm=so.CenterOfMass
        print("   pose %d piece vol %.5f at y %.2f, %.2f from joint 7, %.2f from 6; bbox %.2fx%.2fx%.2f"%(i,so.Volume,cm.y,math.hypot(cm.x-f['7'][0],cm.z-f['7'][1]),math.hypot(cm.x-f['6'][0],cm.z-f['6'][1]),so.BoundBox.XLength,so.BoundBox.YLength,so.BoundBox.ZLength))
