exec(open('/tmp/legfix/cres/sweep2.py').read())
k,tag=K,TAG
parts={"D":(doc.getObject(f"D_{tag}_Shape").Shape,'6','7'),"G":(doc.getObject(f"G_{tag}_Shape").Shape,'8','9'),"B":(doc.getObject(f"B_{tag}_Shape").Shape,'6','8'),"F":(doc.getObject(f"F_{tag}_Shape").Shape,'7','9')}
pairs=[("D","B"),("D","F"),("G","B"),("G","F"),("B","F"),("D","G")]
for i in POSES:
    f=FR[k]['frames'][i]; S={}
    for nm,(sh,a,b) in parts.items():
        s=sh.copy(); s.Placement=pl(f[a],f[b],0).multiply(sh.Placement); S[nm]=s
    for p,q in pairs:
        v=S[p].common(S[q]).Volume
        d=0.0 if v>1e-4 else S[p].distToShape(S[q])[0]
        print("ROW %s %d %s-%s %.4f %.3f"%(tag,i,p,q,v,d),flush=True)
