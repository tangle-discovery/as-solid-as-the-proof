"""Turn cad/out/model.glb into vehicles/starship.meshes.json: packed triangles, plus the lines a draughtsman would draw.
Lines = edges where two faces meet at more than 25 degrees, plus a few straight generators on round shapes so they read as round."""
import json,base64,pathlib,numpy as np,trimesh
M=pathlib.Path(__file__).resolve().parent.parent
MAXL={'power_sl':110,'power_vac':130,'bell_sl':64,'bell_vac':72,'manifold':160,'copv':40,'strB':110,'strP':110,'nstr':160,'ribF':110,'ribC':70,'ribA':110,'ribB':70,'xband':56,'xfer':60,'baf':60,'hatch':40,'port':48,'towerbay':96,'hlox':70,'hch4':60,'hcone':70,'sqd':400,'shield_b':200}
def lines(m,name):
    m=trimesh.Trimesh(m.vertices,m.faces,process=False); m.merge_vertices(merge_tex=True,merge_norm=True,digits_vertex=4)
    a=m.face_adjacency_angles; e=m.face_adjacency_edges; v=m.vertices; keep=e[a>np.radians(25)]
    es=m.edges_sorted; u,c=np.unique(es,axis=0,return_counts=True); keep=np.vstack([keep,u[c==1]]) if (c==1).any() else keep
    seg=v[keep]; L=np.linalg.norm(seg[:,0]-seg[:,1],axis=1); seg=seg[L>.03]; L=L[L>.03]
    ctr=(m.bounds[0]+m.bounds[1])/2; ctr[:2]=np.where(np.abs(ctr[:2])<.35*np.maximum(m.extents[:2],1e-6),0,ctr[:2])
    s=v[e[a<=np.radians(25)]]; p=s-ctr
    if len(p):
        r=np.hypot(p[...,0],p[...,1]); th=np.arctan2(p[...,1],p[...,0]); R=r.max(); step=np.pi/4
        dev=np.abs((th+step/2)%step-step/2); ok=((dev<.09)|(r<.02*R)).all(1)&(np.abs(np.linalg.norm(s[:,0]-s[:,1],axis=1))>.06)&(np.abs(((th[:,0]-th[:,1]+np.pi)%(2*np.pi))-np.pi)<.12)
        gen=s[ok]; seg=np.vstack([seg,gen[:120]]) if len(gen) else seg
        # one hoop halfway for domes and bells
    cap=MAXL.get(name,900)
    if len(seg)>cap:
        L=np.linalg.norm(seg[:,0]-seg[:,1],axis=1).round(1); seg=seg[np.lexsort((np.random.default_rng(1).random(len(L)),-L))[:cap]]   # equal lengths are thinned evenly, not in one patch
    return seg
def pack(v,f):
    lo,hi=v.min(0),v.max(0); s=np.maximum(hi-lo,1e-6); q=np.round((v-lo)/s*65535).astype('<u2'); return [lo.round(5).tolist(),s.round(5).tolist(),q,f]
def main():
    sc=trimesh.load(M/'cad/out/model.glb',process=False); buf=bytearray(); out={}
    def add(b):
        while len(buf)%4: buf.append(0)
        o=len(buf); buf.extend(b); return o
    T=Ln=0
    for n,m in sc.geometry.items():
        v=np.asarray(m.vertices,float); f=np.asarray(m.faces); lo,s,q,f=pack(v,f); g=lines(m,n); gq=np.clip(np.round((g.reshape(-1,3)-lo)/s*65535),0,65535).astype('<u2')
        out[n]=dict(lo=lo,s=s,v=[add(q.tobytes()),len(v)],i=[add(f.astype('<u2').tobytes()),f.size],l=[add(gq.tobytes()),len(g)*2]); T+=len(f); Ln+=len(g)
        if len(v)>65535: raise SystemExit(n+' has too many points for the page')
    (M/'vehicles/starship.meshes.json').write_text(json.dumps(dict(format='u16 scaled by lo+s*q/65535; offsets in bytes into data',meshes=out,data=base64.b64encode(bytes(buf)).decode())))
    print(len(out),'meshes',T,'triangles',Ln,'lines',round(len(buf)/1e6,2),'MB raw'); return out
if __name__=='__main__': main()
