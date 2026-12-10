import time, resource
exec(open('/tmp/legfix/cres/sweep2.py').read())
k,tag=K,TAG
parts={"D":(doc.getObject(f"D_{tag}_Shape").Shape,'6','7'),"G":(doc.getObject(f"G_{tag}_Shape").Shape,'8','9'),"B":(doc.getObject(f"B_{tag}_Shape").Shape,'6','8'),"F":(doc.getObject(f"F_{tag}_Shape").Shape,'7','9')}
f=FR[k]['frames'][0]; S={}
for nm,(sh,a,b) in parts.items():
    s=sh.copy(); s.Placement=pl(f[a],f[b],0).multiply(sh.Placement); S[nm]=s
for p,q in [("D","B"),("D","F"),("G","B"),("G","F"),("B","F")]:
    t=time.time(); v=S[p].common(S[q]).Volume
    print("   %s %s-%s common %.4f in %.1fs, peak RSS %.0f MB"%(tag,p,q,v,time.time()-t,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024),flush=True)
    t=time.time(); d=S[p].distToShape(S[q])[0]
    print("   %s %s-%s dist %.3f in %.1fs, peak RSS %.0f MB"%(tag,p,q,d,time.time()-t,resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024),flush=True)
