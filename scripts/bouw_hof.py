"""Markiezenhof, Bergen op Zoom (1485-1514, tuingevel 1709, gerestaureerd 1963-87) - FreeCAD-model van de buitenkant.
Draaien: scripts/bouw.sh. Document in mm; hieronder maten in meters. x = oost (langs de grote zaal), y = noord, z = 0 = NAP + 6,4 m.
Oorsprong = ZW-hoek grote zaal (RD 78449,0 / 390203,0), 22,5 graden gedraaid t.o.v. RD.
[L] laserhoogte AHN + BAG-omtrek, [G] opmetingstekeningen Genie (19e eeuw, 1:200, RCE), [P] foto's, [A] aangenomen."""
import os
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); NAAM='Markiezenhof'
exec(compile(open(ROOT+'/scripts/gereedschap.py').read(),'gereedschap.py','exec'))
mm=lambda p:tuple(round(c*1000,1) for c in p)
# ================================================================ bekleding: steen, baksteen, leien, pannen (vectorieel)
BUF={}; rng=np.random.default_rng(1485)
TINT={'wit':['steen0','steen1','steen2'],'bak':['kbak0','kbak1','kbak2'],'lei':['lei0','lei1','lei2'],'pan':['pan0','pan1','pan2']}
STEEN={'wit':(290,470,9,16),'bak':(222,222,8,9),'lei':(280,280,4,22),'pan':(240,240,6,48)}      # lengte min/max, voeg, dikte
def naar_buf(sleutel,tris): BUF.setdefault(sleutel,[]).append(tris.astype(np.float32))
VLK=[]
def invlak(a_,b_,r_):
    """veelhoek r_ uit vlak b_ omgerekend naar vlak a_; None als de vlakken niet samenvallen"""
    o1,u1,v1,n1=[np.array(tuple(q),float) for q in a_]; o2,u2,v2,n2=[np.array(tuple(q),float) for q in b_]
    if n1@n2<.9999 or abs((o2-o1)@n1)>6: return None
    return shapely.affinity.affine_transform(r_,[u2@u1,v2@u1,u2@v1,v2@v1,(o2-o1)@u1,(o2-o1)@v1])
def bekleed(as_,P,rijen,groep):
    """vult veelhoek P (mm, in vlakcoordinaten u,v) met rijen (v0,v1,soort); as_ = (oorsprong, u, v, normaal)"""
    if P.is_empty or P.area<2e4: return
    for b_,r_ in VLK if groep!='x' else ():   # 'x' = los getekend onderdeel, nog niet op zijn plaats
        # deel dat in hetzelfde vlak al bekleed is overslaan
        t_=invlak(as_,b_,r_)
        if t_ is not None and P.intersection(t_).area>5e4: P=P.difference(t_.buffer(1))
    if P.is_empty or P.area<2e4: return
    if groep!='x': VLK.append((as_,P))
    O_,U,V_,N=[np.array(tuple(a),float) for a in as_]; x0,y0,x1,y1=P.bounds; shapely.prepare(P); per={}
    for a,b,s in rijen:
        if b<=y0 or a>=y1: continue
        lo,hi,vg,d=STEEN[s]; n=int((x1-x0)/lo)+3; L=rng.uniform(lo,hi,n) if hi>lo else np.full(n,lo+vg*1.0); e=x0-rng.uniform(0,hi)+np.concatenate([[0],np.cumsum(L)])
        per.setdefault(s,[]).append(np.c_[e[:-1]+vg/2,np.full(n,a+vg/2),e[1:]-vg/2,np.full(n,b-vg/2)])
    for s,l in per.items():
        q=np.concatenate(l); d=STEEN[s][3]; b=shapely.box(q[:,0],q[:,1],q[:,2],q[:,3]); vol=shapely.covers(P,b); half=shapely.intersects(P,b)&~vol
        t=rng.integers(0,3,len(q)); dak=s in('lei','pan')
        def punt(u,v,v0=None,h=None): z=d if not dak else d-(d-3)*(v-v0)/h; return O_+np.multiply.outer(u,U)+np.multiply.outer(v,V_)+np.multiply.outer(z*np.ones_like(u),N)
        Q=q[vol]; c=[punt(Q[:,i],Q[:,j],Q[:,1],Q[:,3]-Q[:,1]) for i,j in((0,1),(2,1),(2,3),(0,3))]; tr=np.stack([np.stack([c[0],c[1],c[2]],1),np.stack([c[0],c[2],c[3]],1)],1)
        if dak:                                  # voorkant van lei/pan
            z0=[O_+np.multiply.outer(Q[:,i],U)+np.multiply.outer(Q[:,1],V_) for i in(0,2)]; tr=np.concatenate([tr,np.stack([np.stack([z0[0],z0[1],c[1]],1),np.stack([z0[0],c[1],c[0]],1)],1)],1)
        for k in range(3): naar_buf((groep,TINT[s][k]),tr[t[vol]==k].reshape(-1,3,3))
        ih=np.flatnonzero(half)
        if len(ih):
            g=shapely.get_parts(shapely.intersection(b[ih],P),return_index=True); per_t=[[],[],[]]
            for gg,ii in zip(*g):
                if gg.geom_type!='Polygon' or gg.area<900: continue
                for dd in shapely.constrained_delaunay_triangles(gg).geoms:
                    co=np.array(shapely.geometry.polygon.orient(dd).exterior.coords)[:3]; j=ih[ii]; per_t[t[j]].append(punt(co[:,0],co[:,1],q[j,1],q[j,3]-q[j,1]))
            for k in range(3):
                if per_t[k]: naar_buf((groep,TINT[s][k]),np.array(per_t[k]))
_L=[0.]
while _L[-1]<60000: _L.append(_L[-1]+float(rng.integers(135,175)))
_S=[int(k) for k in rng.choice([4,5,5,6,7],400)]
def rijen(zw,spek=True,per=(4,1),top=40000):
    """wit = blokken Ledesteen tot hoogte zw; daarboven 4-7 lagen baksteen tussen de speklagen"""
    r=[(a,b,'wit') for a,b in zip(_L,_L[1:]) if a<zw]; z=r[-1][1] if r else 0.; i=int(z//500); n=0
    while z<top:
        if spek and n==_S[i%400]: r.append((z,z+135,'wit')); z+=135; n=0; i+=1
        else: r.append((z,z+68,'bak')); z+=68; n+=1
    return r
DAKRIJ={'lei':[(i*175.,(i+1)*175.,'lei') for i in range(150)],'pan':[(i*290.,(i+1)*290.,'pan') for i in range(90)]}
def pp(P,y0,y1):
    """shapely-vlak(ken) in x,z als prisma van y0 tot y1"""
    r=[]
    for g in getattr(P,'geoms',[P]):
        if g.geom_type!='Polygon' or g.area<50: continue
        w=[Part.makePolygon([V(x,y0,z) for x,z in q.coords]) for q in[g.exterior]+list(g.interiors)]; r.append(Part.Face(w).extrude(V(0,y1-y0,0)))
    return comp(r)
def bpv(w,ztop,h,zb,rond=False): return Polygon([(p.x,p.z) for p in boog(w,ztop,h,zb,rond=rond).discretize(90)])
def ringen(P,maten):
    """geleed profiel rond opening P: maten = [(van, tot, y voor, y achter)]"""
    return [pp(P.buffer(b).difference(P.buffer(a) if a else P.buffer(-4)).intersection(sbox(-9e4,0,9e4,9e4)),y0,y1) for a,b,y0,y1 in maten]
def bloem(x,y,z,r): return [Part.makeSphere(r*.55,V(x,y,z+r*.5))]+[Part.makeSphere(r*.42,V(x+r*.62*math.cos(t),y+r*.62*math.sin(t),z)) for t in[i*math.pi/2+.4 for i in range(4)]]
def pinakel(x,y,z0,z1,z2,r=130):
    """achtkante schacht z0-z1 met kapiteel en spits met hogels tot z2"""
    q=[octp(r,r*.414,z0,z1),octp(r*1.05,r*.435,z1-60,z1+90,r*1.6,r*.66),octp(r*1.6,r*.66,z1+90,z1+150),octp(r*.95,r*.39,z1+150,z2-160,r*.2,r*.08)]
    for k in range(1,5):
        z=z1+150+(z2-z1-310)*k/5; e=r*(.95-.75*k/5)+r*.12; q+=[Part.makeSphere(r*.25,V(e*math.cos(t),e*math.sin(t),z)) for t in[i*math.pi/2+math.pi/4 for i in range(4)]]
    q+=bloem(0,0,z2-140,r*.75); c=comp(q); c.translate(V(x,y,0)); return c
# ================================================================ gevelfunctie
DOOR=[]; MAS={}; GAT={}                                   # massa's en hun openingen
TINT['tuin']=['tuin0','tuin1','tuin2']; STEEN['tuin']=(222,222,8,9)
UN={}                                            # venstertypen: sleutel -> (delen, plaatsingen)
def massa(nm,poly,h,groep,z0=0.): MAS.setdefault(nm,[groep,[]])[1].append(prisma([mm(p) for p in poly],z0*1000,h*1000))
def vlak(A,B):
    """plaatsing met X van A (links) naar B (rechts), gezien van buiten"""
    dx,dy=B[0]-A[0],B[1]-A[1]; L=math.hypot(dx,dy); n=(dy/L,-dx/L,0); return plaats(n,A[0]*1000,A[1]*1000),L*1000,n
def assen(M): return (V(M.A14,M.A24,M.A34),V(M.A11,M.A21,M.A31),V(0,0,1),V(-M.A12,-M.A22,-M.A32))
BG=lambda w,zt,h,zb,y=0,u=0:boog(w,zt,h,zb,y,u,rond=True)      # korfboog
bp=lambda w,h,rond=False,ht=0:Polygon([(p.x,p.z) for p in boog(w,h,ht,0,rond=rond).discretize(60)])
def trapkap(uc,b,z0,t,z1,n):
    """silhouet trapgevel (m): half breed b op z0 naar half breed t op z1 in n treden; geeft (rechterhelft-punten, treden)"""
    p=[]; T=[]
    for i in range(n+1): w=b+(t-b)*i/n; z=z0+(z1-z0)*(i+1)/(n+1); T.append((w,z)); p+=[(w,z0+(z1-z0)*i/(n+1)),(w,z)]
    return [(uc+w,z) for w,z in p]+[(uc-w,z) for w,z in p[::-1]],T
def dekstenen(uc,T,d,uitst=60):
    q=[]
    for (w,z),nx in zip(T,T[1:]+[(0,0)]):
        for e in(-1,1):
            a,b=sorted((uc+e*w,uc+e*nx[0])); a-=.04*(e<0); b+=.04*(e>0); q.append(box(a*1000,b*1000,-uitst,d+uitst,z*1000-10,z*1000+75))
    return comp(q)
def gevel(nm,A,B,h,ops,groep,doel=None,zw=1.,spek=True,sil=None,plint=1.,lijst=(),anker=(),dik=None,klad=True,per=(4,1)):
    """ops: (u hart, z onder, breedte, hoogte, type) in m. sil: silhouet boven h. lijst: waterlijsten. anker: (u,z)."""
    M,L,n=vlak(A,B); pts=[(0,0),(L,0)]+([(L,h*1000)] if h else [])+([mm(p) for p in sil] if sil else [])+([(0,h*1000)] if h else [])
    P=Polygon(pts).buffer(0) if len(pts)>2 else Polygon(); g=[]
    for u,z,w,hh,ty in ops:
        u,z,w,hh=u*1000,z*1000,w*1000,hh*1000
        if ty[0]=='A': f=shapely.affinity.translate(bp(w/2,hh,True,w*.36),u,z); s=pr(BG(w/2,hh,w*.36,0),-900,14000 if ty=='AA' else 700)       # A = boogdeur, AA = doorgang
        elif ty[0]=='S': f=shapely.affinity.translate(bp(w/2,hh,False,w*.55),u,z); s=pr(boog(w/2,hh,w*.55,0),-60,430)
        else: f=sbox(u-w/2,z,u+w/2,z+hh); s=box(-w/2,w/2,-900,380,0,hh)
        g.append(f); s.translate(V(u,0,z)); GAT.setdefault(doel or nm,[]).append(_tr(s,M)); (DOOR if not h else []).append((doel or nm,_tr(s,M)))
        if ty in VENSTER: k=(ty,round(w),round(hh)); UN.setdefault(k,[]).append((M*schuif(u,0,z),groep))
    if klad: bekleed(assen(M),P.difference(shapely.union_all(g)) if g else P,rijen(zw*1000,spek,per),groep)
    pl_=[]
    if plint:
        q=P.intersection(sbox(0,0,L,plint*1000)).difference(shapely.union_all([sbox(x.bounds[0]-30,-1,x.bounds[2]+30,1e4) for x in g if x.bounds[1]<plint*1000]) if g else Polygon())
        for x in getattr(q,'geoms',[q]):
            if x.area>1e4: a=x.bounds; pl_.append(box(a[0],a[2],-42,10,0,a[3]-60)); bekleed(assen(M*schuif(0,-42,0)),sbox(a[0],0,a[2],a[3]-60),rijen(9e3),groep); pl_.append(profiel([(-75,a[3]-60),(10,a[3]-60),(10,a[3]+40),(-20,a[3]+40)],a[0],a[2]))
    for z in lijst:
        z*=1000; e=[0]+sorted(sum([[x.bounds[0]-150,x.bounds[2]+150] for x in g if x.bounds[1]-40<z<x.bounds[3]+40],[]))+[L]
        c=P.intersection(shapely.LineString([(-1,z),(L+1,z)])); lo,hi=(c.bounds[0],c.bounds[2]) if not c.is_empty else (0,L)
        for a,b in zip(e[::2],e[1::2]):
            a,b=max(a,lo),min(b,hi)
            if b-a>100: pl_.append(profiel([(-95,z-20),(-95,z+30),(10,z+95),(10,z-95),(-40,z-95)],a,b))
        for x in g:                              # lijst zakt onder het venster door
            if x.bounds[1]-40<z<x.bounds[3]+40 and x.bounds[1]>1500: pl_.append(profiel([(-95,x.bounds[1]-110),(-95,x.bounds[1]-60),(10,x.bounds[1]),(10,x.bounds[1]-170)],x.bounds[0]-150,x.bounds[2]+150)); pl_+=[box(c-45,c+45,-60,10,x.bounds[1]-110,z+30) for c in(x.bounds[0]-120,x.bounds[2]+120)]
    if pl_: zet(nm+' - plint en waterlijsten',_tr(comp(pl_),M),groep,'lijst')
    for u,z in anker: ANK.append(M*schuif(u*1000,0,z*1000))
    return M
ANK=[]
# ================================================================ venstertypen (1x getekend); oorsprong = midden onder, y=0 muurvlak
VENSTER=('K','R','H','L','G','T','P','Z','A','Ar','X','V')
def ruitjes(x0,x1,z0,z1,y,st=230):               # glas-in-lood, ruitpatroon
    q=[]; w,h=x1-x0,z1-z0; k=int((w+h*.62)/st)+1; R=sbox(x0,z0,x1,z1)
    for e in(-1,1):
        for i in range(-k,k+1):
            l=shapely.LineString([(x0+i*st,z0),(x0+i*st+e*h*.62,z1)]).intersection(R)
            if l.length>120: (a,b),(c,d)=l.coords[0],l.coords[-1]; q.append((a,b,c,d))
    r=[]
    for a,b,c,d in q: L=math.hypot(c-a,d-b); nx,nz=-(d-b)/L*5,(c-a)/L*5; r.append(Part.Face(Part.makePolygon([V(a-nx,y,b-nz),V(c-nx,y,d-nz),V(c+nx,y,d+nz),V(a+nx,y,b+nz),V(a-nx,y,b-nz)])))
    return r
def ontlast(w,h):                                # ontlastingsboog: om en om baksteen en natuursteen
    s,b=[],[]; n=9 if w>1000 else 5
    for i in range(n):
        a=(i+.5)/n*2-1; q=box(-w*1.12/n/2+5,w*1.12/n/2-5,-19,8,0,235); q.rotate(V(0,0,0),V(0,1,0),a*17); q.translate(V(a*w*.53,0,h+95+45*(1-a*a))); (s if i%2==0 else b).append(q)
    return s,b
def venster(ty,w,h):
    """delen: [(naam, vorm, kleur)]"""
    st,hout,gl,ex=[],[],[],[]; f=95 if w>700 else 65; y0,y1=85,240
    if ty=='G':                                  # schuifraam tuingevel 1709
        st=[box(-w/2-110,w/2+110,-25,60,0,h+110).cut(box(-w/2,w/2,-60,80,0,h))]; q=[box(-w/2,w/2,110,190,0,h).cut(box(-w/2+65,w/2-65,100,200,65,h-65)),box(-55,55,105,185,0,h),box(-w/2,w/2,105,185,h*.74-45,h*.74+45)]
        q+=[box(-w/2,w/2,125,180,h*i/8-13,h*i/8+13) for i in range(1,8) if i!=6]+[box(e*w/4-13,e*w/4+13,125,180,0,h) for e in(-1,1)]
        return [('omlijsting',comp(st),'tuinsteen'),('raam',comp(q),'wit'),('glas',box(-w/2,w/2,160,166,0,h),'glaslicht')]
    if ty[0]=='A':                               # boogdeur met natuurstenen omlijsting
        o_=pr(BG(w/2+190,h+190,w*.36+80,0),-30,60).cut(pr(BG(w/2,h,w*.36,-20),-90,120)); d_=pr(BG(w/2,h,w*.36,0),260,320)
        return [('omlijsting',o_,'zandsteen'),('deur',d_.cut([box(x-6,x+6,240,270,0,h) for x in np.arange(-w/2+w/8,w/2,w/8)]),'luikrood' if ty=='Ar' else 'deurgroen')]
    if ty=='V':
        k,m_=round(w/290),round(h/330); return [('omlijsting',box(-w/2-90,w/2+90,-14,30,-90,h+90).cut(box(-w/2,w/2,-30,50,0,h)),'zandsteen'),('kozijn',comp([box(-w/2,w/2,90,170,0,h).cut(box(-w/2+60,w/2-60,80,180,60,h-60))]+[box(-w/2+w*i/k-13,-w/2+w*i/k+13,105,160,0,h) for i in range(1,k)]+[box(-w/2,w/2,105,160,h*i/m_-13,h*i/m_+13) for i in range(1,m_)]),'roede'),('glas',box(-w/2,w/2,140,146,0,h),'glas')]
    if ty=='P': return [('kozijn',box(-w/2,w/2,110,190,0,h).cut(box(-w/2+60,w/2-60,100,200,60,h-60)).fuse([box(-w/2+w*i/3-13,-w/2+w*i/3+13,125,180,0,h) for i in(1,2)]+[box(-w/2,w/2,125,180,h*i/3-13,h*i/3+13) for i in(1,2)]),'wit'),('glas',box(-w/2,w/2,160,166,0,h),'glas')]
    if ty=='Z': return [('luik',box(-w/2,w/2,60,110,0,h),'luikrood'),('omlijsting',box(-w/2-90,w/2+90,-14,30,-90,h+90).cut(box(-w/2,w/2,-30,50,0,h)),'zandsteen')]
    zt=h*.60 if h>1100 else None; st.append(box(-w/2,w/2,y0,y1,0,h).cut(box(-w/2+f,w/2-f,y0-9,y1+9,f*.7,h-f)))
    if zt and ty!='L': st.append(box(-w/2,w/2,y0+5,y1,zt-50,zt+50))
    if ty in'KRT' and w>900: st.append(box(-50,50,y0+2,y1-3,0,h))
    # blokken langs de dagkanten en dorpel
    z=0.; k=0
    while z<h-60:
        a=250 if k%2 else 120; zz=min(z+300,h)
        if ty!='T': st+=[box(e*(w/2+a) if e<0 else w/2,-w/2 if e<0 else w/2+a,-17,30,z+4,zz-4) for e in(-1,1)]
        z=zz; k+=1
    st+=[box(-w/2-120,w/2+120,-75,240,-115,0),box(-w/2-60,w/2+60,-17,30,h,h+95)]
    vak=[(-w/2+f,-50,), (50,w/2-f)] if ty in'KRT' and w>900 else [(-w/2+f,w/2-f)]
    for a,b in vak:
        gl+=ruitjes(a,b,f if not zt else zt+50,h-f,170)
        if zt: ex.append(box(a,b,150,185,f*.7,zt-50)); ex+=[box(a+12,b-12,143,150,z_,z_+16) for z_ in(f+90,zt*.5,zt-170)]; gl+=ruitjes(a+30,b-30,f+60,zt-110,141)
    r=[('natuurstenen kruis en omlijsting',comp(st),'zandsteen'),('glas',box(-w/2+20,w/2-20,190,196,20,h-20),'glas'),('glas-in-lood',comp(gl),'ijzer')]
    if ty=='T': r=[r[0],r[1],r[2]]
    if ty=='X':
        a,b=vak[0]; zz=[Part.Face(Part.makePolygon([V(x,68,z) for x,z in((a,i*230),(0,i*230+w*.42),(b,i*230),(b,i*230+115),(0,i*230+w*.42+115),(a,i*230+115),(a,i*230))])).extrude(V(0,10,0)) for i in range(-2,int(zt/230)+1)]
        r+=[('luik wit',box(a,b,74,110,40,zt-50),'wit'),('luik zigzag',comp(zz).common(box(a,b,0,200,40,zt-50)),'zwart')]
    if ex and ty in'KRH': r.append(('luiken binnen',comp(ex),'luikbinnen'))
    if ty!='T' and w>450: s,b=ontlast(w,h); r+=[('ontlastingsboog steen',comp(s),'steen0'),('ontlastingsboog baksteen',comp(b),'kbak0')]
    if ty=='R':                                  # roodgeverfde vensterkorf
        W,H0,H1=w/2+130,-130,h+110; q=[box(-W+2*W*i/10-11,-W+2*W*i/10+11,-215,-193,H0,H1) for i in range(11)]; nz=max(6,int((H1-H0)/230))
        for i in range(nz+1): z=H0+(H1-H0)*i/nz; q+=[box(-W,W,-222,-200,z-11,z+11)]+[box(min(e*W,e*(W-22)),max(e*W,e*(W-22)),-222,0,z-11,z+11) for e in(-1,1)]
        q+=[box(min(e*W,e*(W-22)),max(e*W,e*(W-22)),-110,-88,H0,H1) for e in(-1,1)]; r.append(('vensterkorf',comp(q),'luikrood'))
    return r
# ================================================================ daken
def dakvlak(pts,soort,groep):
    """plat dakvlak (m) met leien of pannen; pts tegen de klok in van buiten gezien"""
    p=[V(*mm(q)) for q in pts]; n=V(0,0,0)
    for i in range(len(p)): n=n+(p[i]-p[0]).cross(p[(i+1)%len(p)]-p[0])
    n.normalize(); 
    if n.z<0: n=n*-1; p=p[::-1]
    u=V(0,0,1).cross(n); u.normalize(); v=n.cross(u); o=min(p,key=lambda q:q.z); bekleed((o,u,v,n),Polygon([((q-o).dot(u),(q-o).dot(v)) for q in p]).buffer(0),DAKRIJ[soort],groep)
NOK=[]
def zadel(nm,e0,e1,k0,k1,ne0,ne1,soort,groep,plafond=None):
    """dak uit twee gootlijnen e0-e1 (links) en k0-k1 (rechts) en nok ne0-ne1, punten (x,y,z) m; schilden ontstaan als de nok korter is"""
    f=[[e0,e1,ne1,ne0],[k0,k1,ne1,ne0],[e0,k0,ne0],[e1,k1,ne1]]; kl='leidonker' if soort=='lei' else 'pan'
    s=[]
    for q in f+[[e0,e1,k1,k0]]:
        w=[V(*mm(p)) for p in q]
        if len(q)==4:
            s+=[Part.Face(Part.makePolygon([w[0],w[1],w[2],w[0]])),Part.Face(Part.makePolygon([w[0],w[2],w[3],w[0]]))] if (w[3]-w[2]).Length>1 else [Part.Face(Part.makePolygon([w[0],w[1],w[2],w[0]]))]
        else: s.append(Part.Face(Part.makePolygon(w+w[:1])))
    sh=Part.Shell(s); so=Part.Solid(sh); so=so if so.Volume>0 else so.reversed(); zet(nm,so,groep,kl)
    for q in f:
        n=[V(*p) for p in q]; vert=abs((n[1]-n[0]).cross(n[2]-n[0]).normalize().z)
        if vert>.08: dakvlak(q,soort,groep)
    NOK.append((ne0,ne1,groep))
    for a,b in((e0,ne0),(e1,ne1),(k0,ne0),(k1,ne1)):
        if math.dist(a[:2],b[:2])>.3 and any(math.dist(ne0[:2],((e0[0]+k0[0])/2,(e0[1]+k0[1])/2))>.5 and q is ne0 or math.dist(ne1[:2],((e1[0]+k1[0])/2,(e1[1]+k1[1])/2))>.5 and q is ne1 for q in(b,)): NOK.append((a,b,groep))
def vrijgevel(nm,A,B,b,z0,t,z1,n,groep,dak,ops=(),d=.55,h=0,lijst=(),uc=None,zw=0,top=True,anker=(),doel=None,achter=True,plint=0):
    """trapgevel op lijn A-B met dekstenen; achterkant alleen bekleed boven het dak (dak = [(u,z)] profiel)"""
    M,L,_=vlak(A,B); uc=L/2000 if uc is None else uc; r,T=trapkap(uc,b,z0,t,z1,n); d*=1000; full=[(uc-b,0),(uc+b,0)]+r
    s=Part.Face(Part.makePolygon([V(x*1000,0,z*1000) for x,z in full+full[:1]])).extrude(V(0,d,0)); nm2=doel or nm; MAS.setdefault(nm2,[groep,[]])[1].append(_tr(s,M))
    gevel(nm,A,B,0,ops,groep,doel=nm2,sil=None,zw=zw,plint=0,lijst=(),klad=False)
    g=[sbox((u-w/2)*1000,z*1000,(u+w/2)*1000,(z+hh)*1000) if ty[0] not in'AS' else shapely.affinity.translate(bp(w*500,hh*1000,ty[0]=='A',w*(360 if ty[0]=='A' else 550)),u*1000,z*1000) for u,z,w,hh,ty in ops]
    P=Polygon([mm(p) for p in full]).buffer(0); bekleed(assen(M),P.difference(shapely.union_all(g)) if g else P,rijen(zw*1000),groep)
    if achter:
        P2=shapely.affinity.scale(P,-1,1,origin=(0,0)).difference(Polygon([(-u*1000,z*1000) for u,z in dak])); o,u_,v_,n_=assen(M); bekleed((o-n_*d,u_*-1,v_,n_*-1),P2,rijen(0),groep)
    o,u_,v_,n_=assen(M); zk=T[0][1]*1000; bekleed((o+u_*((uc+b)*1000)-n_*0.,n_*-1,v_,u_),sbox(0,0,d,zk),rijen(zw*1000),groep); bekleed((o+u_*((uc-b)*1000)-n_*d,n_,v_,u_*-1),sbox(0,0,d,zk),rijen(zw*1000),groep)
    zet(nm+' - dekstenen',_tr(dekstenen(uc,T,d),M),groep,'lijst'); q=[]
    for z in lijst:
        w=[ww for ww,zz in T if zz>z] or [b]; w=max(w) if z>z0 else b; q.append(profiel([(-95,z*1000-20),(-95,z*1000+30),(10,z*1000+95),(10,z*1000-95),(-40,z*1000-95)],(uc-w)*1000,(uc+w)*1000))
    nis_=[box((u-w/2-.27)*1000,(u+w/2+.27)*1000,-300,300,z*1000,(z+hh+.3)*1000) for u,z,w,hh,ty in ops if ty[0]=='S']      # lijst stopt bij een nis
    if q: zet(nm+' - waterlijsten',_tr(comp(q).cut(nis_) if nis_ else comp(q),M),groep,'lijst')
    for u,z in anker: ANK.append(M*schuif(u*1000,0,z*1000))
    return M
SCH=[]
def schoorsteen(x,y,a,b,z0,z1,vaan=False): SCH.append((x,y,a,b,z0,z1,vaan))
# ================================================================ trapdakkapel en luikdakkapel (1x getekend)
KAP={}                                           # sleutel -> plaatsingen
def kap(sl,M,u,z): KAP.setdefault(sl,[]).append(M*schuif(u*1000,0,z*1000))
# ================================================================ 1. straatvleugel met poort
P0=lambda x,t,b,w,ty,x0=18,s=17.94,g=560:((x-x0)/s,round((g-b)/s,2),w,round((b-t)/s,2),ty)     # aflezen van de opmeting (pixels) [G]
G1='1 Straatvleugel en poort/Muren'; ZN=9.9
up=(303-18)/17.94; ya=34.8-up; OPP=[(2.72,0,3.75,4.1,'AA'),(2.72,4.75,1.25,2.35,'S'),(.72,6.8,.7,2.3,'H'),(4.72,6.8,.7,2.3,'H'),(2.72,10.95,1.4,2.3,'K')]
A,B=(.2,34.8),(.2,10.05); massa('Straatvleugel',[(.2,10.05),(6.5,10.05),(6.5,34.95),(.2,34.8)],ZN,G1)
ops=[(1.65,1.1,.7,1.35,'R'),(1.65,3.15,.7,1.2,'L'),P0(95,482,533,1.4,'R'),P0(187,482,533,1.4,'R'),P0(95,409,460,1.4,'K'),P0(187,409,460,1.4,'K'),(19.35,1.15,.75,1.7,'R'),(19.6,3.75,1.1,1.35,'L'),P0(411,388,434,1.4,'K')]+[(up+u-2.72,z,w+.06,h_+.06,'AN' if t=='AA' else 'SN' if t=='S' else 'N') for u,z,w,h_,t in OPP if z<9]
MW=gevel('Straatgevel noord',A,B,ZN,ops,G1,'Straatvleugel',zw=5.4,lijst=(5.42,),anker=[(2.9,8.6),(6.8,8.6),(11.6,8.6),(20.3,8.6),(23.6,8.6),(2.9,4.6),(6.8,4.6),(20.6,4.6),(23.6,4.6)])
for x in(95,187,411): kap('trapkapel',MW,(x-18)/17.94,ZN)
# poortrisaliet met trapgevel [G][P]
up=(303-18)/17.94; ya=34.8-up; Ap,Bp=(.08,ya+2.72),(.08,ya-2.72)
opp=OPP
vrijgevel('Poortgevel straat',Ap,Bp,2.72,13.1,.5,16.9,6,G1,[(0,0),(5.44,0),(5.44,ZN),(2.72,15.2),(0,ZN)],opp,zw=5.4,lijst=(5.42,10.6),anker=[(1.45,9.6),(4,9.6)],achter=False,d=1.2)
GAT.setdefault('Straatvleugel',[]).append(_tr(pr(BG(1875,4100,1350,-10),-900,9000),vlak(Ap,Bp)[0]*schuif(2720,0,0)))
# binnenplaatszijde straatvleugel [P]
A,B=(6.5,10.1),(6.5,34.6); uo=ya-10.1
ops=[(2.0,1.35,1.1,1.55,'K'),(3.8,1.35,.7,1.55,'L'),(1.9,4.0,1.2,1.5,'K'),(.75,4.35,.45,.8,'L'),(2.3,6.55,1.15,2.1,'K'),(uo+5.1,1.35,1.4,2.6,'K'),(uo+5.1,5.9,1.4,2.6,'K'),(uo,0,3.8,4.13,'AN'),(uo,6.27,1.56,2.26,'N')]
MWB=gevel('Straatvleugel binnenplaats',A,B,ZN,ops,G1,'Straatvleugel',zw=1.05,lijst=(5.6,),anker=[(3.3,8.6),(uo+3.9,8.6),(3.1,5.0),(uo+3.9,5.0),(uo+6.4,5.0)])
for u in(2.3,uo+5.1): kap('trapkapel',MWB,u,ZN)
vrijgevel('Poortgevel binnenplaats',(6.62,ya-2.9),(6.62,ya+2.9),2.9,12.9,.55,16.9,6,G1,[(0,0),(5.8,0),(5.8,ZN),(2.9,15.2),(0,ZN)],[(2.9,0,3.75,4.1,'AA'),(2.9,6.3,1.5,2.2,'K'),(2.9,10.9,1.4,2.3,'K')],zw=1.05,lijst=(5.9,10.6),anker=[(1.6,8.9),(4.2,8.9)],achter=False,d=1.2)
for y0,y1 in((10.0,34.95),): zadel('Dak straatvleugel',(.0,y0,ZN-.15),(.0,y1,ZN-.15),(6.7,y0,ZN-.15),(6.7,y1,ZN-.15),(3.35,y0,15.2),(3.35,y1,15.2),'lei','6 Daken/Straatvleugel')
for x0,x1 in((.6,3.35),(3.35,6.1)):              # dwarskapje achter de poortgevels
    zadel('Dak poort %s'%('straat' if x0<1 else 'binnenplaats'),(x0,ya-2.5,ZN+1.2),(x1,ya-2.5,ZN+1.2),(x0,ya+2.5,ZN+1.2),(x1,ya+2.5,ZN+1.2),(x0,ya,14.9),(x1,ya,14.9),'lei','6 Daken/Straatvleugel')
vrijgevel('Noordgevel straatvleugel',(6.5,35.0),(.2,34.85),3.15,ZN-.3,.5,16.4,8,G1,[(0,0),(6.3,0),(6.3,ZN),(3.15,15.3),(0,ZN)],d=.5,zw=5.4)
schoorsteen(3.35,34.3,.9,.9,14,18.2,True); schoorsteen(3.35,ya+3.0,.9,.9,13,18.2,True); schoorsteen(3.35,ya-3.0,.9,.9,13,18.2,True)
log('straatvleugel')
# ================================================================ 2. grote zaal [L][G][P]
G2='2 Grote zaal/Muren'; ZZ=11.9
massa('Grote zaal',[(.1,.0),(21.5,0),(21.5,10.2),(.1,10.1)],ZZ,G2)
q=lambda x,t,b,w,ty:((x-462)/17.94,round((560-b)/17.94,2),w,round((b-t)/17.94,2),ty)
opz=[q(498,466,533,1.6,'R'),q(604,466,533,1.6,'R'),q(498,367,429,1.6,'K'),q(604,367,429,1.6,'K'),q(513,301,341,1.4,'K'),q(587,301,341,1.4,'K'),q(527,253,273,.8,'Z'),q(573,253,273,.8,'Z')]
dz=[(0,0),(10.05,0),(10.05,ZZ),(4.95,20.2),(0,ZZ)]
MZ=vrijgevel('Westgevel grote zaal',(.0,10.08),(-.1,.0),5.06,ZZ+.25,.62,21.2,12,G2,dz,opz,zw=7.7,lijst=(7.65,12.05,16.1),anker=[(1.0,11.2),(3.4,11.2),(6.6,11.2),(9.1,11.2),(3.2,8.9),(6.7,8.9)]+[(4.1+i*.45,6.9) for i in range(5)])
vrijgevel('Oostgevel grote zaal',(21.55,.12),(21.55,9.95),4.9,ZZ-.1,.62,21.2,12,G2,[(0,0),(9.83,0),(9.83,ZZ),(5.03,20.2),(0,ZZ)])
q=lambda x,t,b,w,ty:((x-853)/17.92+.35,round((527-b)/17.92,2),w,round((b-t)/17.92,2),ty)          # binnenplaatszijde, links = oost
ops=[q(x,336,398,1.55,'K') for x in(877,930,985,1037,1088)]+[q(x,431,500,1.5,'K') for x in(873,985,1037,1088)]+[(3.95,.06,1.5,3.1,'AN')]
MZN=gevel('Grote zaal binnenplaats',(21.5,10.2),(6.4,10.2),ZZ,ops,G2,'Grote zaal',zw=1.15,lijst=(6.9,),anker=[(2.8,10.9),(5.8,10.9),(8.8,10.9),(11.7,10.9),(2.8,5.9),(8.8,5.4),(11.7,5.4)])
for x in(930,1037): kap('trapkapel',MZN,(x-853)/17.92+.35,ZZ)
ops=[(4.5,7.3,1.5,3.1,'K'),(4.5,1.2,1.5,3.5,'K'),(7.6,1.2,1.5,3.5,'K')]; MZS=gevel('Grote zaal zuid',(.1,0),(21.5,0),ZZ,ops,G2,'Grote zaal',zw=1.,lijst=(6.9,),anker=[(6.0,10.9),(6.05,5.6)]); kap('trapkapel',MZS,7.9,ZZ)
zadel('Dak grote zaal',(.5,10.45,ZZ-.25),(21.2,10.45,ZZ-.25),(.5,-.25,ZZ-.25),(21.2,-.25,ZZ-.25),(.5,5.15,20.2),(21.2,5.15,20.2),'lei','6 Daken/Grote zaal')
def dakluik(y0,z0,y1,z1,z,xs,noord,M=None):      # luikdakkapellen op een dakschild
    y=y0+(z-z0)/(z1-z0)*(y1-y0)
    for x in xs: KAP.setdefault('luikkapel',[]).append(plaats(N_ if noord else S_,x*1000,(y+(.05 if noord else -.05))*1000,z*1000))
S_,N_,O_,W_=(0,-1,0),(0,1,0),(1,0,0),(-1,0,0)
dakluik(10.45,11.65,5.15,20.2,15.6,(2.2,7.8,13.5,19.3),True); dakluik(10.45,11.65,5.15,20.2,17.9,(4.7,10.4,16.3),True); dakluik(-.25,11.65,5.15,20.2,16.6,(4.3,10.7),False)
kap('vaan',MZ,4.97,21.28); log('grote zaal')
# ================================================================ 3. bottelarij en keuken
G3='3 Bottelarij en keuken/Muren'; ZB=9.7; ZK=10.6
massa('Bottelarij',[(21.5,3.6),(34.5,3.6),(34.5,10.1),(21.5,10.1)],ZB,G3); massa('Bottelarij',[(21.5,-.5),(34.5,-.5),(34.5,3.7),(21.5,3.7)],7.8,G3)
q=lambda x,t,b,w,ty:((x-615)/17.92,round((527-b)/17.92,2),w,round((b-t)/17.92,2),ty)
ops=[q(x,377,437,1.45,'K') for x in(634,680,724,777,826)]+[q(634,460,505,1.45,'K'),q(678,460,505,1.45,'K'),q(724,460,505,.75,'H'),q(776,458,505,1.45,'K'),(11.8,0.1,1.35,2.9,'A')]
MB=gevel('Bottelarij binnenplaats',(34.4,10.1),(21.5,10.1),ZB,ops,G3,'Bottelarij',zw=1.15,lijst=(4.9,),anker=[(2.4,8.9),(4.9,8.9),(7.5,8.9),(10.4,8.9),(2.4,4.2),(7.6,4.2)])
for x in(634,724,826): kap('trapkapel',MB,(x-615)/17.92,ZB)
gevel('Bottelarij tuin',(27.4,-.5),(34.5,-.5),7.8,[(1.6,1.2,.8,1.6,'L'),(4.4,1.2,.8,1.6,'L'),(1.6,4.9,.8,1.5,'L'),(4.4,4.9,.8,1.5,'L')],G3,'Bottelarij',zw=1.)
zadel('Dak bottelarij',(21.8,10.35,ZB-.15),(38.8,10.35,ZB-.15),(21.8,2.45,10.4),(38.8,2.45,10.4),(21.8,6.4,16.3),(38.8,6.4,16.3),'lei','6 Daken/Bottelarij en keuken')
q=[(21.5,-.75,7.6),(34.5,-.75,7.6),(34.5,3.6,11.8),(21.5,3.6,11.8)]; zet('Dak bottelarij - gang',veelvlak([[mm(p) for p in f] for f in(q,[q[0],q[1],(34.5,3.6,7.6),(21.5,3.6,7.6)],[q[3],q[2],(34.5,3.6,7.6),(21.5,3.6,7.6)],[q[0],q[3],(21.5,3.6,7.6)],[q[1],q[2],(34.5,3.6,7.6)])]),'6 Daken/Bottelarij en keuken','leidonker'); dakvlak(q,'lei','6 Daken/Bottelarij en keuken')
dakluik(10.35,9.55,6.4,16.3,13.2,(25.2,30.8),True); schoorsteen(27.6,6.2,1.1,.9,14,17.9); schoorsteen(34.4,6.2,1.1,.9,14,17.9)
# keuken: zuidelijk deel hoger, met trapgevels; noordelijk deel met rode pannen [L][P]
YK=13.4; massa('Keuken',[(34.4,-.5),(43.0,-.5),(43.0,YK),(34.4,YK)],ZK,G3); massa('Keuken',[(34.4,YK-.1),(43.0,YK-.1),(43.0,19.3),(41.9,19.3),(41.9,37.1),(34.4,36.7)],ZK,G3); massa('Keuken',[(41.8,21.5),(43.3,21.5),(43.3,28.7),(41.8,28.7)],10.1,G3)
qw=lambda x,t,b,w,ty:(30.1-(10+(407-x)/17.92),round((527-b)/17.92,2),w,round((b-t)/17.92,2),ty)     # westgevel aan de binnenplaats, links = noord
gx=qw(309,448,527,3,'AA')[0]
ops=[(1.1,1.3,1.45,2.9,'R'),(gx-10.5,.1,1.3,2.9,'A'),(gx-7.2,1.35,.75,3.0,'H'),(gx-5.05,1.35,1.45,3.0,'K'),(gx-2.95,1.35,.75,3.0,'H'),(gx,0,3.1,4.4,'AA'),(gx+3.05,2.0,.6,1.3,'L'),(gx+4.75,1.7,.8,2.8,'H'),(1.4,6.1,1.45,3.0,'K'),(3.1,7.4,.5,.6,'L'),(gx-7.3,6.0,1.45,3.0,'K'),(gx-5.4,6.0,.75,3.0,'H'),(gx-.1,6.0,1.45,3.1,'K'),(gx+2.9,6.1,.7,1.1,'L'),(gx+4.6,5.7,1.4,2.7,'K')]
MK=gevel('Keuken binnenplaats',(34.4,30.1),(34.4,10.1),ZK,ops,G3,'Keuken',zw=1.2,lijst=(5.4,),anker=[(2.3,9.6),(4.9,9.6),(gx-3.4,9.6),(gx-1.6,9.6),(2.3,4.6),(gx-8.9,4.6)])
GAT.setdefault('Keuken',[]).append(_tr(pr(BG(1550,4400,1116,-10),-900,12000),MK*schuif(gx*1000,0,0)))
qe=lambda x,t,b,w,ty:((x-260)/18.1,round((606-b)/18.1,2),w,round((b-t)/18.1,2),ty)            # oostgevel, links = zuid
yg=30.1-gx
ops=[qe(343,458,506,1.3,'K'),qe(448,458,506,1.3,'K'),qe(448,527,578,1.35,'K'),(yg+.5,0,3.1,4.4,'AA'),(yg+.6,6.2,1.5,2.9,'K')]
ME=gevel('Keuken oost',(43.0,-.5),(43.0,19.3),ZK,ops,G3,'Keuken',zw=1.4,lijst=(5.5,),anker=[(3,9.4),(7.4,9.4),(12.4,9.4),(3,4.6),(8.6,4.6)])
for x in(343,448): kap('trapkapel',ME,(x-260)/18.1,ZK)
MEU=gevel('Keuken uitbouw oost',(43.3,21.5),(43.3,28.7),10.1,[(1.3,6.4,1.4,2.7,'K'),(1.3,1.6,1.4,2.7,'K'),(4.3,5.9,.95,1.35,'P'),(4.3,1.7,.95,1.35,'P'),(6.1,1.7,.95,1.35,'P')],G3,'Keuken',zw=1.4,lijst=(5.5,))
gevel('Keuken uitbouw zuid',(41.9,21.5),(43.3,21.5),10.1,[],G3,'Keuken',zw=1.4); gevel('Keuken uitbouw noord',(43.3,28.7),(41.9,28.7),10.1,[],G3,'Keuken',zw=1.4); gevel('Keuken inspringing',(43.0,19.3),(41.9,19.3),ZK,[],G3,'Keuken',zw=1.4)
gevel('Keuken oost noordelijk',(41.9,28.7),(41.9,37.1),ZK,[(2.0,6.4,1.4,2.7,'K'),(2.0,1.4,1.4,2.7,'K'),(5.9,6.4,1.4,2.7,'K'),(5.9,1.4,1.4,2.7,'K')],G3,'Keuken',zw=1.4,lijst=(5.5,)); gevel('Keuken oost tussenstuk',(41.9,19.3),(41.9,21.5),ZK,[(1.1,6.4,1.0,2.7,'K'),(1.1,1.6,1.0,2.7,'K')],G3,'Keuken',zw=1.4)
vrijgevel('Keuken zuidgevel',(34.4,-.62),(43.0,-.62),4.3,ZK-.1,.5,18.2,10,G3,[(0,0),(8.6,0),(8.6,ZK),(4.3,17),(0,ZK)],[(6.0,3.2,.95,1.5,'V'),(2.2,5.8,1.25,3.0,'V'),(5.5,5.8,1.5,3.4,'V'),(2.2,10.2,.85,1.9,'V'),(5.4,10.3,1.1,2.1,'V')],zw=1.,lijst=(1.6,))
vrijgevel('Keuken tussengevel',(43.0,YK+.45),(34.4,YK+.45),4.3,ZK-.1,.6,18.4,10,G3,[(0,0),(8.6,0),(8.6,ZK),(4.3,17),(0,ZK)],d=.6)
vrijgevel('Keuken noordgevel',(41.9,37.15),(34.4,36.75),3.75,ZK-.1,.5,17.6,10,G3,[(0,0),(7.5,0),(7.5,ZK),(3.75,16.2),(0,ZK)],[(2.0,1.4,1.2,2.4,'K'),(5.4,6.4,1.2,2.4,'K')],zw=1.4)
zadel('Dak keuken zuid',(34.15,-.2,ZK-.15),(34.15,YK,ZK-.15),(43.25,-.2,ZK-.15),(43.25,YK,ZK-.15),(38.7,-.2,17.0),(38.7,YK,17.0),'lei','6 Daken/Bottelarij en keuken')
zadel('Dak keuken noord (pannen)',(34.7,YK+.3,ZK),(34.7,36.5,ZK),(42.1,YK+.3,ZK-.3),(42.1,36.5,ZK-.3),(38.3,YK+.3,16.2),(38.3,36.5,16.2),'pan','6 Daken/Bottelarij en keuken')
for y in(16.0,23.5,31.5): KAP.setdefault('pandakkapel wit' ,[]).append(plaats(O_,41150,y*1000,11900))
for y in(16.2,21.8,27.2): KAP.setdefault('pandakkapel rood',[]).append(plaats(W_,35450,y*1000,11900))
zet('Keuken uitbouw - zinken dak',profiel([(-60,0),(1500,0),(1500,350),(-60,90)],0,7400).copy() if False else _tr(profiel([(-90,10100),(1450,10100),(1450,10420),(-90,10200)],-80,7280),vlak((43.3,21.5),(43.3,28.7))[0]),'6 Daken/Bottelarij en keuken','zink')
schoorsteen(38.7,YK+.1,1.3,1.0,16,19.6); schoorsteen(38.3,17.6,1.0,.9,15,18.4); kap('hek',MK,15.0,ZK)
# tussenlid en trapaanbouw
massa('Tussenlid',[(42.9,-.4),(50.9,-.2),(50.7,3.3),(42.9,3.3)],5.8,G3); gevel('Tussenlid noord',(50.7,3.3),(43.0,3.3),5.8,[(2.0,3.3,.9,1.2,'P'),(5.6,.1,1.2,2.4,'A')],G3,'Tussenlid',zw=1.); gevel('Tussenlid zuid',(43.0,-.4),(50.9,-.2),5.8,[(2.9,3.6,1.6,1.15,'P'),(6.1,3.7,.8,1.0,'P'),(4.0,.05,1.05,2.3,'A'),(1.7,1.1,.6,.9,'L')],G3,'Tussenlid',zw=0,spek=False)
zadel('Dak tussenlid',(42.9,3.5,5.7),(51,3.5,5.7),(42.9,-.6,5.7),(51,-.6,5.7),(42.9,1.45,8.3),(51,1.45,8.3),'pan','6 Daken/Bakhuis')
massa('Garderobetoren',[(21.6,-3.05),(26.6,-3.05),(26.6,3.6),(21.6,3.6)],11.2,G3); massa('Garderobetoren',[(26.5,-3.05),(27.5,-3.05),(27.5,0),(26.5,0)],6.8,G3)
gevel('Garderobetoren aanbouw zuid',(26.6,-3.05),(27.5,-3.05),6.8,[],G3,'Garderobetoren',zw=1.); gevel('Garderobetoren aanbouw oost',(27.5,-3.05),(27.5,-.5),6.8,[],G3,'Garderobetoren',zw=1.); dakvlak([(26.6,-3.2,7.6),(27.7,-3.2,6.75),(27.7,0,6.75),(26.6,0,7.6)],'lei','6 Daken/Bottelarij en keuken'); dq=[(0,0),(5,0),(5,11.2),(2.5,14.7),(0,11.2)]; vrijgevel('Garderobetoren zuid',(21.6,-3.1),(26.6,-3.1),2.5,11.1,.45,15.6,6,G3,dq,[(1.3,6.2,.8,1.6,'L'),(3.6,1.3,.8,1.6,'L'),(2.5,11.4,.7,1.1,'L')],zw=1.,lijst=(5.4,)); gevel('Garderobetoren oost',(26.6,-2.55),(26.6,3.6),11.2,[(.95,7.8,.8,1.5,'L')],G3,'Garderobetoren',zw=1.)
zadel('Dak garderobetoren (pannen)',(21.4,-2.7,11.1),(21.4,5,11.1),(26.8,-2.7,11.1),(26.8,5,11.1),(24.1,-2.7,14.8),(24.1,5,14.8),'pan','6 Daken/Bottelarij en keuken')
log('bottelarij en keuken')
# ================================================================ 4. galerij met traptoren
G4='4 Galerij en traptoren/Muren'; ZG=10.0; GA_,GB_=(9.6,28.85),(34.3,30.2); MG,LG,_=vlak(GA_,GB_); nb=8; bw=LG/nb; ZS,ZT_=3550,4950
n_=lambda u,d:(MG*V(u*1000,d*1000,0)*.001); pg=lambda u,d:(n_(u,d).x,n_(u,d).y)
massa('Galerij',[pg(-3,0),pg(LG/1000,0),(34.4,36.65),(6.4,35.2)],ZG,G4)
hol=box(-2200,LG-60,420,5000,60,3560); gew=Part.Face(Part.Wire([Part.Arc(V(0,420,3550),V(0,2700,5150),V(0,4980,3550)).toShape(),Part.makeLine(V(0,4980,3550),V(0,420,3550))])).extrude(V(LG-60+2200,0,0)); gew.translate(V(-2200,0,0))
bog=[pr(boog(bw/2-170,ZT_,ZT_-ZS,ZS-10),-200,2350) for i in range(nb)]; [b.translate(V((i+.5)*bw,0,0)) for i,b in enumerate(bog)]
GAT['Galerij']=[_tr(s,MG) for s in[hol,gew,box(0,LG-40,-300,430,60,ZS+1)]+bog]
gp=sbox(-1500,ZS,LG,ZG*1000).difference(shapely.union_all([shapely.affinity.translate(Polygon([(p.x,p.z) for p in boog(bw/2-170,ZT_,ZT_-ZS,ZS-10).discretize(60)]),(i+.5)*bw,0) for i in range(nb)]))
gw_=[sbox((i+.5)*bw-700,6450,(i+.5)*bw+700,9000) for i in range(nb)]; bekleed(assen(MG),gp.difference(shapely.union_all(gw_)),rijen(0),G4)
for i in range(nb): GAT['Galerij'].append(_tr(box((i+.5)*bw-700,(i+.5)*bw+700,-300,380,6450,9000),MG)); UN.setdefault(('K',1400,2550),[]).append((MG*schuif((i+.5)*bw,0,6450),G4))
def zuil(h):                                     # hardstenen bundelzuil met hoge achtkante voet en kapiteel [P]
    q=[octp(235,97,0,150),octp(205,85,150,1010),octp(205,85,1010,1090,232,96),octp(232,96,1090,1120),octp(215,89,1120,1230,150,62)]
    q+=[Part.makeCylinder(84,h-1230-330,V(72*math.cos(t),72*math.sin(t),1230)) for t in[math.pi/4+i*math.pi/2 for i in range(4)]]+[octp(168,70,h-400,h-350),octp(135,56,h-350,h-300),octp(140,58,h-300,h-110,235,97),octp(250,104,h-110,h-60),octp(270,112,h-60,h)]
    return comp(q)
KZ=[MG*schuif(i*bw,190,60) for i in range(nb+1)]; reeks('Galerijzuil',zuil(ZS-60),KZ,'4 Galerij en traptoren/Galerij','zuilsteen')
ab=bpv(bw/2-180,ZT_-5,ZT_-ZS,ZS-60); ar=comp([s.common(box(-bw/2,bw/2,-200,420,ZS,ZT_+500)) for s in ringen(ab,[(0,45,110,400),(45,95,0,400),(95,130,45,400),(130,185,-75,100)])]); BM=[MG*schuif((i+.5)*bw,0,0) for i in range(nb)]; reeks('Galerijboog - natuursteen',ar,BM,'4 Galerij en traptoren/Galerij','zandsteen')
# netgewelf: ribben op een segmentvormig gewelf
Ry=(2280**2+1600**2)/(2*1600); gz_=lambda y:3550+math.sqrt(max(0,Ry*Ry-(y-2700)**2))-(Ry-1600)-25; rb=[]
for dx in(-1,1):
    for s0 in(0,.5):
        p=[(dx*bw*(y/4560)*1.0+(0 if dx>0 else bw)+s0*bw*0,420+y,gz_(420+y)) for y in np.linspace(0,4560,27) if not s0 or y>1100]
        if s0: p=[(x+dx*bw/2,y,z) for x,y,z in p]
        rb+=[staaf(a,b,75,95) for a,b in zip(p,p[1:]) if -2100/1<a[0]+0]
kn=[Part.makeCone(a_,b_,h_,V(x,y,gz_(y)-z_)) for a_,b_,h_,z_ in((60,95,70,250),(95,70,90,180),(20,60,60,310)) for x,y in((0,2700),(bw/2,2700),(bw/4,1560),(bw*.75,1560),(bw/4,3840),(bw*.75,3840))]
RM_=[MG*schuif(i*bw,0,0) for i in range(nb-1)]; reeks('Netgewelf - ribben per travee',comp(rb),RM_,'4 Galerij en traptoren/Galerij','zandsteen'); reeks('Netgewelf - gewelfsleutels',comp(kn),RM_,'4 Galerij en traptoren/Galerij','zandsteen')
zet('Galerij - binnenwanden (pleister)',_tr(comp([box(-2100,LG-70,4975,4999,60,3560),box(-1900,LG-70,4970,4975,0,60)]),MG),'4 Galerij en traptoren/Galerij','pleister')
gb=gew.cut(_tr(gew.copy(),schuif(0,0,0)).scaled(1) if False else box(-9e4,9e4,-9e4,9e4,-9,9)); sch=Part.Arc(V(0,430,3555),V(0,2700,5140),V(0,4970,3555)).toShape().extrude(V(LG-200,0,0)); sch=sch.cut(bog); kl_=[]
for i in range(nb):
    t_=pr(boog(bw/2-175,ZT_-5,ZT_-ZS,ZS-60),420,2345); t_.translate(V((i+.5)*bw,0,0)); kl_+=[f for f in t_.Faces if abs(f.normalAt(0,0).y)<.5 and f.CenterOfMass.z>ZS+20]
kl_=comp(kl_).cut(gew); zet('Netgewelf - schaal (pleister)',_tr(comp([sch,kl_]),MG),'4 Galerij en traptoren/Galerij','pleister')
zet('Galerij - trekstangen',_tr(comp([buis((i*bw,250,3700),(i*bw,4970,3700),20) for i in range(1,nb)]),MG),'4 Galerij en traptoren/Galerij','ijzer')
def tegels(M,x0,x1,y0,y1,z,a,kl,nm,groep,pal):    # tegelvloer schuin gelegd
    R_=sbox(x0,y0,x1,y1); c=math.cos(math.pi/4); n=int((x1-x0+y1-y0)/a)+2; t={k:[] for k in pal}; ks=list(pal)
    for i in range(-n,n):
        for j in range(-n,n):
            p=[((i+u)*a*c-(j+v)*a*c+x0,(i+u)*a*c+(j+v)*a*c+y0) for u,v in((.012,.012),(.988,.012),(.988,.988),(.012,.988))]; q=Polygon(p)
            if not q.intersects(R_): continue
            q=q.intersection(R_); k=ks[int(rng.choice(len(ks),p=[pal[k] for k in ks]))] if kl is None else ks[(i+j)%len(ks)]
            if q.area<900: continue
            e=[M*V(x,y,z) for x,y in list(q.exterior.coords)[:-1]]; t[k]+=[(tuple(e[0]),tuple(e[m]),tuple(e[m+1])) for m in range(1,len(e)-1)]
    for k,l in t.items(): mesh('%s - %s'%(nm,k),np.array(l),groep,k)
tegels(MG,-1190,LG-65,-150,4970,63,480,None,'Galerij - tegels','4 Galerij en traptoren/Galerij',{'tegelroze':.42,'tegelgrijs':.25,'tegelblauw':.18,'tegelzand':.15})
zet('Galerij - vloer en trede',_tr(comp([box(-1200,LG-60,-420,4980,0,60),box(-1200,LG-60,-820,-420,0,30)]),MG),'4 Galerij en traptoren/Galerij','tegel')
zet('Galerij - deuren',_tr(comp([box(LG-1950,LG-1050,4940,4976,60,2160),box(-2150,-2085,900,1900,60,2150),box(-2150,-2085,3500,4700,60,2350)]),MG),'4 Galerij en traptoren/Galerij','zwart')
# kroonlijst en balustrade
zet('Galerij - kroonlijst',_tr(profiel([(-150,9950),(-150,10040),(500,10040),(500,9820),(0,9820)],-1300,LG),MG),'4 Galerij en traptoren/Balustrade','zandsteen'); pq=[box(-170,170,-210,130,10040,11050),box(-200,200,-240,160,11050,11130),draai([(120,11130),(190,11220),(205,11310),(150,11400),(70,11460),(45,11540)]).translated(V(0,-40,0)),Part.makeSphere(60,V(0,-40,11570))]+[box(e*105-22,e*105+22,-228,-205,10220,10920) for e in(-1,1)]; pc=comp([box(-190,190,-260,140,9880,10040),Part.makeCone(215,60,430,V(0,-40,9890),V(0,0,-1))])
reeks('Balustradepost met bol',comp(pq),[MG*schuif(i*bw,0,0) for i in range(nb+1)],'4 Galerij en traptoren/Balustrade','steendonker'); reeks('Balustrade - console',pc,[MG*schuif(i*bw,0,0) for i in range(nb+1)],'4 Galerij en traptoren/Balustrade','zandsteen'); w=bw-340; m=7; bq=[box(-w/2,w/2,-90,10,10130,10210),box(-w/2,w/2,-110,30,10900,11000)]
for i in range(m):
    x0,x1=-w/2+w*i/m,-w/2+w*(i+1)/m; xm=(x0+x1)/2; bq+=[Part.makeCone(48,5,120,V(xm+a_*70,-40,10555+b_*70),V(a_,0,b_)) for a_,b_ in((1,0),(-1,0),(0,1),(0,-1))]+[box(xm-60,xm+60,-85,5,10495,10615)]; bq+=[staaf((x0,-40,10200),(x1,-40,10910),60,70),staaf((x1,-40,10200),(x0,-40,10910),60,70)]
reeks('Balustradepaneel met kruisen',comp(bq),[MG*schuif((i+.5)*bw,0,0) for i in range(nb)],'4 Galerij en traptoren/Balustrade','steendonker')
MKB=vlak((34.4,29.4),(34.4,13.9))[0]; nk=5; bk=15.5/nk; reeks('Balustradepaneel keuken',comp(bq),[MKB*schuif((i+.5)*bk*1000,0,ZK*1000-10000) for i in range(nk)],'4 Galerij en traptoren/Balustrade','steendonker'); reeks('Balustradepost keuken',comp(pq),[MKB*schuif(i*bk*1000,0,ZK*1000-10000) for i in range(nk+1)],'4 Galerij en traptoren/Balustrade','steendonker')
zet('Galerij - plat dak (zink)',prisma([mm(p) for p in[pg(-2.4,.45),pg(LG/1000-.3,.45),(34.3,36.4),(6.6,35.0)]],10000,10380),'6 Daken/Galerij','zink')
gevel('Noordmuur galerij (Hofstraat)',(34.4,36.7),(6.4,35.2),ZG,[(4,6.6,1.2,1.8,'K'),(9.5,6.6,1.2,1.8,'K'),(15,6.6,1.2,1.8,'K'),(20.5,6.6,1.2,1.8,'K'),(24.8,1.5,.9,1.2,'L')],G4,'Galerij',zw=5.4,lijst=(5.42,))
for u in(8.5,20.5):                              # leien spitsjes op het platte dak
    p=pg(u,5.0); KAP.setdefault('dakspitsje',[]).append(schuif(p[0]*1000,p[1]*1000,10380))
# achtkante traptoren [L][P]
CX,CY=8.0,29.65; G4T='4 Galerij en traptoren/Traptoren'; tr_=[(2.36,0,5.9),(2.30,5.9,11.4),(2.25,11.4,17.4),(2.20,17.4,23.2),(2.16,23.2,26.3)]; ro=[]; tl=[]; TA=math.tan(math.pi/8)
ram=[(2,.9,.6),(2,2.3,.9),(2,4.6,1.0),(1,2.6,.8),(1,5.0,.9),(3,7.6,1.3),(2,8.3,1.2),(1,12.3,1.2),(3,14.2,1.1),(2,23.9,1.6),(3,23.9,1.6),(1,23.9,1.6),(0,23.9,1.6),(6,23.9,1.6),(5,13.4,1.2)]; gt=[]
for h,z0,z1 in tr_:
    q=octp(h*1000,h*TA*1000,z0*1000,z1*1000); q.translate(V(CX*1000,CY*1000,0)); ro.append(q)
    for z,e in((z1,.09),(z1-.09,.04)): r=octp((h+e)*1000,(h+e)*TA*1000,z*1000-90,z*1000+10); r.translate(V(CX*1000,CY*1000,0)); tl.append(r)
    for i in range(8):
        an=-math.pi+i*math.pi/4; n=(math.cos(an),math.sin(an),0); s=h*TA; M=plaats(n,(CX+n[0]*h)*1000,(CY+n[1]*h)*1000); g=[]
        for k,z,hh in ram:
            if k==i and z0<=z<z1: g.append(sbox(-320,z*1000,320,(z+hh)*1000)); gt.append(_tr(box(-320,320,-300,380,z*1000,(z+hh)*1000),M)); UN.setdefault(('L',640,round(hh*1000)),[]).append((M*schuif(0,0,z*1000),G4T))
        P=sbox(-s*1000,z0*1000,s*1000,z1*1000); bekleed(assen(M),P.difference(shapely.union_all(g)) if g else P,rijen(0),G4T)
MAS['Traptoren']=[G4T,ro]; GAT['Traptoren']=gt; zet('Traptoren - waterlijsten',comp(tl),G4T,'lijst')
# ui-spits: loden peer met ribben, hogels, pinakels en rode luikjes [P]
OL=[(2.3,26.3),(2.3,26.42),(1.7,26.75),(1.38,27.15),(1.5,27.5),(1.95,28.0),(2.15,28.55),(2.1,29.1),(1.8,29.65),(1.25,30.15),(.72,30.6),(.42,31.1),(.24,31.7),(.12,32.3)]; oc=lambda h,z:[(CX*1000+p.x,CY*1000+p.y,p.z) for p in oct_pts(h*1000,h*TA*1000,z*1000)]
from scipy.interpolate import PchipInterpolator
zz_=[l[1] for l in OL]; fr=PchipInterpolator(zz_,[l[0] for l in OL]); ZL_=[26.3]+list(np.linspace(26.42,32.3,34)); NS=32
def ring(z): h=float(fr(z)); return [(CX*1000+R_*math.cos(t),CY*1000+R_*math.sin(t),z*1000) for t in [math.radians(22.5+360*i/NS) for i in range(NS)] for R_ in [h*1000*(1/math.cos(math.pi/8)*(.5+.5*abs(math.cos((t-math.radians(22.5))*4)))+1.0*(.5-.5*abs(math.cos((t-math.radians(22.5))*4))))]]
rg=[ring(z) for z in ZL_]; to=np.array([[(a[i],a[(i+1)%NS],b[(i+1)%NS]),(a[i],b[(i+1)%NS],b[i])] for a,b in zip(rg,rg[1:]) for i in range(NS)]).reshape(-1,3,3); mesh('Ui-spits - lood',to,'6 Daken/Ui-spits','lood')
o=[oc(float(fr(z)),z) for z in [26.3,26.42]+list(np.linspace(26.75,32.3,22))]; rb=[]; ho=[]; pi_=[]
for i in range(8):
    for a,b in zip(o[2:],o[3:]): rb.append(buis(a[i],b[i],42))
    for a,b in list(zip(o[2:],o[3:]))[::2]: ho.append(Part.makeSphere(75,V((a[i][0]+b[i][0])/2+(a[i][0]-CX*1000)*.075,(a[i][1]+b[i][1])/2+(a[i][1]-CY*1000)*.075,(a[i][2]+b[i][2])/2)))
    an=math.radians(22.5+45*i); x,y=CX*1000+2620*math.cos(an),CY*1000+2620*math.sin(an); pi_+=[octp(65,27,27700,28900),Part.makeCone(75,8,900,V(0,0,28900)),Part.makeCone(8,70,350,V(0,0,27350))]
    for q in pi_[-3:]: q.translate(V(x,y,0))
    pi_.append(staaf((x,y,28500),o[8][i],45))
zet('Ui-spits - ribben en hogels',comp(rb+ho),'6 Daken/Ui-spits','loodwit'); zet('Ui-spits - pinakels',comp(pi_),'6 Daken/Ui-spits','loodwit')
for i in range(4):
    an=i*math.pi/2; KAP.setdefault('torenluikje',[]).extend([plaats((math.cos(an),math.sin(an),0),(CX+r*math.cos(an))*1000,(CY+r*math.sin(an))*1000,z*1000) for r,z in((1.95,26.45),(1.75,29.7))])
WV=np.load(ROOT+'/scripts/windvaan.npz'); wh,wm,wf,ws=WV['h'],WV['m'],WV['f'],int(WV['s']); mmp=2150/1280.  # vaan ca. 1,55 m lang: silhouet uit foto RM 9244 (H. Wareman, CC BY-SA 3.0 nl)
def zeeridder():
    # windvaan: vergulde zeeridder met kromzwaard en schild; omtrek en relief uit de foto
    X_=lambda j:CX*1000-(j*ws-430)*mmp; Z_=lambda i:34150+(905-i*ws)*mmp; t={0:[],1:[],2:[],3:[]}; wc=wm[:-1,:-1]&wm[1:,:-1]&wm[:-1,1:]&wm[1:,1:]
    for i,j in zip(*np.nonzero(wc)):
        k=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
        for e in(-1,1):
            a=[(X_(q),CY*1000+e*(4+wh[p,q]*mmp*.9),Z_(p)) for p,q in k]; t[int(wf[i,j])]+=[(a[0],a[1],a[2]),(a[0],a[2],a[3])] if e>0 else [(a[0],a[2],a[1]),(a[0],a[3],a[2])]
    for d,(p0,q0),(p1,q1) in(((0,-1),(0,0),(1,0)),((0,1),(0,1),(1,1)),((-1,0),(0,0),(0,1)),((1,0),(1,0),(1,1))):
        n=np.zeros_like(wc); n[max(0,-d[0]):wc.shape[0]-max(0,d[0]),max(0,-d[1]):wc.shape[1]-max(0,d[1])]=wc[max(0,d[0]):wc.shape[0]-max(0,-d[0]),max(0,d[1]):wc.shape[1]-max(0,-d[1])]
        for i,j in zip(*np.nonzero(wc&~n)):
            a,b=(i+p0,j+q0),(i+p1,j+q1); P=[(X_(q),CY*1000+e*(4+wh[p,q]*mmp*.9),Z_(p)) for p,q,e in((*a,-1),(*b,-1),(*b,1),(*a,1))]; t[0]+=[(P[0],P[1],P[2]),(P[0],P[2],P[3])]
    return t
for k_,l in zeeridder().items():
    if l: mesh('Windvaan - zeeridder%s'%['',' (schild rood)',' (schild groen)',' (schild donker)'][k_],np.array(l),'6 Daken/Ui-spits',['goud','luikrood','deurgroen','zwart'][k_])
zet('Windvaan - bol',comp([Part.makeSphere(330,V(CX*1000,CY*1000,32950)),Part.makeTorus(330,28,V(CX*1000,CY*1000,32950),V(0,0,1))]),'6 Daken/Ui-spits','goud'); zet('Windvaan - spil',comp([buis((CX*1000,CY*1000,32200),(CX*1000,CY*1000,34260),42),staaf((CX*1000-560,CY*1000,33480),(CX*1000+560,CY*1000,33880),38),Part.makeCone(70,40,500,V(CX*1000,CY*1000,32250))]),'6 Daken/Ui-spits','ijzer')
log('galerij en toren')
# ================================================================ 5. woonkwartier rond de kleine binnenplaats
G5='5 Woonkwartier/Muren'; ZW_=11.6
massa('Galerij straat',[(-.2,-.05),(3.3,-.05),(2.1,-19.4),(2.1,-22.1),(-1.85,-22.1)],6.6,G5)
A,B=(-.2,-.05),(-1.85,-22.1); us=[2.95,8.2,13.6,19.2]; tus=[5.6,10.9,16.4]
MS=gevel('Straatgevel galerij',A,B,6.6,[(u,1.75,1.45,2.6,'R') for u in us+tus],G5,'Galerij straat',zw=4.95,lijst=(5.0,),anker=[(u,4.6) for u in(1.3,4.4,7,9.6,12.3,15,17.8,21)])
for u in us: kap('trapkapel laag',MS,u,6.6)
A,B=(2.1,-19.4),(3.3,-.05); MJ,LJ,_=vlak(A,B)
def loggia(nm,M,L,nb,zs,zt,h,ramen):             # open booggalerij op een lage muur [G27][G30]
    bw=L/nb; bg=[Polygon([(p.x+(i+.5)*bw,p.z) for p in boog(bw/2-150,zt,zt-zs,zs-10).discretize(50)]) for i in range(nb)]
    GAT.setdefault(nm,[]).extend([_tr(s,M) for s in[box(250,L-250,330,2300,850,zs+350),box(0+150,L-150,-300,340,850,zs+1)]]); 
    for i in range(nb): s=pr(boog(bw/2-150,zt,zt-zs,zs-10),-200,700); s.translate(V((i+.5)*bw,0,0)); GAT[nm].append(_tr(s,M))
    P=sbox(0,zs,L,h).difference(shapely.union_all(bg+[sbox(u-w/2,z,u+w/2,z+hh) for u,z,w,hh,_ in ramen]))
    bekleed(assen(M),P,rijen(0),G5); bekleed(assen(M),sbox(0,0,L,850),rijen(5000),G5)
    for u,z,w,hh,ty in ramen: GAT[nm].append(_tr(box(u-w/2,u+w/2,-300,380,z,z+hh),M)); UN.setdefault((ty,round(w),round(hh)),[]).append((M*schuif(u,0,z),G5))
    zet(nm+' - dekplaat borstwering',_tr(box(0,L,-80,400,850,920),M),G5,'hardsteen'); ZUK.extend([M*schuif(i*bw,160,900) for i in range(1,nb)])
    a_=pr(boog(bw/2-20,zt+130,zt-zs+100,zs-10),-50,100).cut(pr(boog(bw/2-155,zt-5,zt-zs,zs-20),-90,150)); BOK.setdefault(round(bw/20),[a_.common(box(-bw/2,bw/2,-90,190,zs,zt+300)),[]])[1].extend([M*schuif((i+.5)*bw,0,0) for i in range(nb)])
ZUK=[]; BOK={}
loggia('Galerij straat',MJ,LJ,7,3450,4450,6600,[(((x-327)/27.3)*1000,5450,w,h_,'L') for x,w,h_ in((369,900,1000),(507,600,900),(666,600,900),(763,900,1000),(821,600,900))])
zadel('Dak galerij straat',(-.45,-.0,6.5),(-2.1,-22.2,6.5),(3.55,-.0,6.5),(2.3,-22.2,6.5),(1.55,-.0,10.0),(.15,-22.2,10.0),'lei','6 Daken/Woonkwartier')
massa('Galerij zuid',[(2.1,-19.4),(10.5,-20.0),(10.5,-22.3),(2.1,-22.3)],7.8,G5); MJ2,LJ2,_=vlak((10.5,-20.0),(2.1,-19.4))
loggia('Galerij zuid',MJ2,LJ2,3,3450,4450,7800,[(3100,5750,1450,1750,'K'),(7050,5750,1450,1750,'K')])
q=[(2.0,-19.2,7.7),(10.5,-19.8,7.7),(10.5,-22.2,10.7),(2.0,-22.2,10.9)]; dakvlak([q[0],q[1],q[2],(2.0,-22.2,10.7)],'lei','6 Daken/Woonkwartier'); zet('Dak galerij zuid',veelvlak([[mm(p) for p in f] for f in([q[0],q[1],q[2]],[q[0],q[2],(2,-22.2,10.7)],[q[0],q[1],(10.5,-22.2,7.7)],[q[0],(10.5,-22.2,7.7),(2,-22.2,7.7)],[q[1],q[2],(10.5,-22.2,7.7)],[q[0],(2,-22.2,10.7),(2,-22.2,7.7)],[q[2],(2,-22.2,10.7),(2,-22.2,7.7),(10.5,-22.2,7.7)])]),'6 Daken/Woonkwartier','leidonker')
# zuidvleugel met trapgevel aan de straat [G10]
massa('Zuidvleugel',[(-1.85,-30.2),(14,-29.4),(14,-22.1),(-1.75,-22.1)],10.6,G5); q=lambda x,t,b,w,ty:((x-1037)/17.94,round((552-b)/17.94,2),w,round((b-t)/17.94,2),ty)
vrijgevel('Straatgevel zuidvleugel',(-1.9,-22.1),(-2.0,-30.2),4.05,ZK+.2,.45,18.5,9,G5,[(0,0),(8.1,0),(8.1,10.6),(4.05,17.2),(0,10.6)],[q(1078,465,527,1.45,'R'),q(1138,465,527,1.45,'R'),q(1078,387,440,1.45,'K'),q(1138,387,440,1.45,'K'),(4.0,10.95,1.35,2.1,'K'),(4.0,14.4,.6,.9,'Z')],zw=5.5,lijst=(5.5,10.55),anker=[(1.0,9.6),(4.0,9.6),(7.1,9.6),(1.0,4.6),(4.0,4.6),(7.1,4.6)])
gevel('Zuidvleugel zijmuur straat',(-2.0,-30.2),(.3,-30.1),10.6,[(1.05,1.3,1.1,3.2,'R'),(1.05,6.1,1.0,2.7,'K')],G5,'Zuidvleugel',zw=5.5,lijst=(5.5,)); gevel('Zuidvleugel zuidmuur',(8.4,-29.7),(14,-29.4),10.6,[],G5,'Zuidvleugel',zw=1.)
MZV=gevel('Zuidvleugel binnenplaats',(14,-22.1),(-1.75,-22.1),10.6,[],G5,'Zuidvleugel',zw=0,plint=0)
for u in(6.0,10.6): kap('trapkapel laag',MZV,u,10.75)
zadel('Dak zuidvleugel',(-1.5,-21.9,10.45),(16.5,-21.9,10.45),(-1.5,-30.4,10.45),(16.5,-30.0,10.45),(-1.5,-26.1,17.3),(17.5,-26.1,17.3),'lei','6 Daken/Woonkwartier'); y_=lambda z:-21.9-(z-10.45)/6.85*4.2
for x in(.8,5.2,9.4): KAP.setdefault('luikkapel',[]).append(plaats(N_,x*1000,(y_(13.9)+.05)*1000,13900))
# hoekhuis aan de zuidzijde
massa('Hoekhuis',[(.25,-30.0),(1.0,-35.1),(4.4,-34.75),(8.6,-34.2),(8.4,-29.7)],9.7,G5); A,B=(.25,-30.0),(1.0,-35.1)
MH=gevel('Hoekhuis straat',A,B,9.7,[(2.3,6.2,1.5,2.6,'K'),(3.4,.05,1.5,2.6,'Ar')],G5,'Hoekhuis',zw=5.3,lijst=(5.35,),anker=[(1.0,8.7),(3.9,8.7),(1.2,4.4)]); kap('trapkapel',MH,2.3,9.7)
vrijgevel('Hoekhuis zuidgevel',(.95,-35.15),(8.6,-34.25),3.85,9.6,.5,15.2,8,G5,[(0,0),(7.7,0),(7.7,9.7),(3.85,14.3),(0,9.7)],zw=5.3); gevel('Hoekhuis oost',(8.6,-34.2),(8.4,-29.7),9.7,[],G5,'Hoekhuis',zw=1.)
zadel('Dak hoekhuis voor',(.1,-29.6,9.6),(.8,-34.9,9.6),(4.6,-29.6,10.2),(4.7,-34.5,10.2),(2.75,-29.6,12.7),(2.95,-34.7,12.7),'lei','6 Daken/Woonkwartier'); zadel('Dak hoekhuis achter',(4.6,-29,10.2),(4.7,-34.5,10.2),(9.6,-29,9.9),(9.5,-34.0,9.9),(7.1,-29,14.4),(7.2,-34.2,14.4),'lei','6 Daken/Woonkwartier')
# woonvleugel met Franse tuingevel uit 1709 [G18]
massa('Woonvleugel',[(13.65,.1),(13.65,-29.4),(18.3,-29.6),(18.3,-26.4),(22.0,-26.4),(21.5,-3.0),(21.5,.1)],ZW_,G5); YA=(22.0,-26.4); YB=(21.5,-3.0); q=lambda x:(x-440)/17.95
bays=[q(x) for x in(456,510,562,609,656,706,753,801,848)]; ops=[(u,6.3,1.5,2.95,'G') for u in bays]+[(u,1.25,1.5,3.0,'G') for i,u in enumerate(bays) if i!=4]+[(bays[4],.15,1.5,4.1,'G')]
MT=gevel('Tuingevel 1709',YA,YB,ZW_,ops,G5,'Woonvleugel',plint=.55,klad=False)
_P=sbox(0,0,math.dist(YA,YB)*1000,9900).difference(shapely.union_all([sbox((u-w/2)*1000,z*1000,(u+w/2)*1000,(z+h_)*1000) for u,z,w,h_,_ in ops])); bekleed(assen(MT),_P,[(i*75.,(i+1)*75.,'tuin') for i in range(140)],G5); LT=math.dist(YA,YB)*1000
pil=[box(-210,210,-70,10,i*330+6,i*330+324) for i in range(30)]; pu=[(a+b)/2 for a,b in zip(bays,bays[1:])]+[.22,LT/1000-.22]; reeks('Tuingevel - lisenen in blokken',comp(pil),[MT*schuif(u*1000,0,0) for u in pu],'5 Woonkwartier/Tuingevel 1709','tuinsteen')
zet('Tuingevel - lijsten',_tr(comp([box(0,LT,-60,10,z,z+130) for z in(4450,5900,9350)]),MT),'5 Woonkwartier/Tuingevel 1709','tuinsteen')
zet('Tuingevel - kroonlijst',_tr(profiel([(-60,9900),(-60,10850),(-230,11050),(-470,11350),(-470,11560),(300,11720),(300,9900)],0,LT),MT),'5 Woonkwartier/Tuingevel 1709','wit')
ub=bays[4]*1000; hk2=[box(ub-1500,ub+1500,-950,0,5800,5930)]+[box(ub+e*1100-60,ub+e*1100+60,-700,0,5300,5800) for e in(-1,1)]; zet('Tuingevel - balkonplaat',_tr(comp(hk2),MT),'5 Woonkwartier/Tuingevel 1709','lijst')
bh=[box(ub-1480,ub+1480,-930,-890,z,z+45) for z in(5990,6880)]+[box(ub+e*1460-20,ub+e*1460+20,-930,0,z,z+45) for e in(-1,1) for z in(5990,6880)]+[box(ub-1480+i*185-9,ub-1480+i*185+9,-920,-902,5930,6900) for i in range(17)]; zet('Tuingevel - balkonhek',_tr(comp(bh),MT),'5 Woonkwartier/Tuingevel 1709','ijzer')
zet('Tuingevel - balkonhek vergulding',_tr(comp([Part.makeTorus(150,22,V(ub-1200+i*400,-912,6440),V(0,1,0)) for i in range(7)]+[Part.makeTorus(260,24,V(ub,-912,6440),V(0,1,0))]),MT),'5 Woonkwartier/Tuingevel 1709','goud')
zet('Tuingevel - stoep',_tr(comp([box((bays[4]-1.3)*1000,(bays[4]+1.3)*1000,-1100+i*350,0,0,50*(i+1)) for i in range(3)]),MT),'5 Woonkwartier/Tuingevel 1709','hardsteen')
for u in(3.65,6.4,11.5,16.7,19.5): KAP.setdefault('frontonkapel',[]).append(MT*schuif(u*1000,250,11720))
HK=[(20.9,-31.9),(25.2,-31.7),(25.4,-26.35),(20.9,-26.35)]; massa('Hoekkamer',HK,11.4,G5); gevel('Hoekkamer oost',HK[1],HK[2],11.4,[(2.7,7.0,.7,1.1,'L')],G5,'Hoekkamer',zw=.6,plint=.55)
gevel('Hoekkamer noord',HK[2],(22.0,-26.4),11.4,[(1.9,6.3,1.1,2.95,'G'),(1.9,1.25,1.1,3.0,'G')],G5,'Hoekkamer',zw=.6,spek=False,plint=.55); gevel('Hoekkamer zuid',HK[0],HK[1],11.4,[],G5,'Hoekkamer',zw=.6,plint=.55); gevel('Hoekkamer west',(20.9,-29.4),HK[0],11.4,[],G5,'Hoekkamer',zw=.6)
KL='6 Daken/Woonkwartier'; zet('Hoekkamer - kroonlijst',comp([_tr(profiel([(-60,9900),(-60,10850),(-230,11050),(-470,11350),(-470,11560),(10,11560),(10,9900)],-300,math.dist(a,b)*1000+300),vlak(a,b)[0]) for a,b in((HK[0],HK[1]),(HK[1],HK[2]),(HK[2],(22.0,-26.4)))]),'5 Woonkwartier/Tuingevel 1709','wit')
zadel('Dak hoekkamer',(17.8,-32.2,11.5),(25.6,-32.1,11.5),(17.8,-26.0,11.5),(25.8,-26.0,11.5),(17.8,-29.1,15.75),(23.3,-29.1,15.75),'lei',KL); PIR0=(23300,-29100,15750)
ops=[]; MWC=gevel('Woonvleugel kleine binnenplaats',(13.65,-4.2),(13.65,-17.5),ZW_,ops,G5,'Woonvleugel',zw=1.,lijst=(5.4,),anker=[(1.6,10.4),(5.2,10.4),(8.8,10.4)])
MWC=vlak((13.65,-4.2),(13.65,-17.5))[0]
gevel('Woonvleugel zuid',(13.65,-29.4),(18.3,-29.6),ZW_,[],G5,'Woonvleugel',zw=1.)
vrijgevel('Woonvleugel topgevel zuid',(13.65,-29.55),(21.7,-29.55),4.05,ZW_-.1,.5,19.6,10,G5,[(0,0),(8.05,0),(8.05,ZW_),(4.0,18.8),(0,ZW_)],d=.5)
zadel('Dak woonvleugel',(13.4,1.5,ZW_-.15),(13.4,-29.2,ZW_-.15),(21.75,1.5,11.75),(22.1,-29.2,11.75),(17.65,1.5,18.8),(17.75,-29.2,18.8),'lei',KL)
for y in(-10.2,-20.4): schoorsteen(17.7,y,.95,1.1,17.5,20.6)
schoorsteen(17.7,-28.9,.95,1.0,17.5,20.6)
def rechttoren(nm,x0,x1,y0,y1,h,top,ops,kant):   # vierkante traptorens [G28-30]
    massa(nm,[(x0,y0),(x1,y0),(x1,y1),(x0,y1)],h,G5); z={'Z':((x0,y0),(x1,y0)),'O':((x1,y0),(x1,y1)),'N':((x1,y1),(x0,y1)),'W':((x0,y1),(x0,y0))}
    for k,(a,b) in z.items(): gevel('%s %s'%(nm,k),a,b,h,ops.get(k,[]),G5,nm,zw=1. if k in kant else 0,lijst=(7.4,h-.12) if k in kant else (h-.12,),plint=1. if k in kant else 0)
    cx,cy=(x0+x1)/2,(y0+y1)/2; dx,dy=max(0,(x1-x0)-(y1-y0))/2,max(0,(y1-y0)-(x1-x0))/2; a=.3
    zadel('Dak '+nm,(x0-a,y0-a,h),(x1+a,y0-a,h),(x0-a,y1+a,h),(x1+a,y1+a,h),(cx-dx-.12,cy,top),(cx+dx+.12,cy,top),'lei',KL)
    for sx in(cx-dx-.12,cx+dx+.12): PIR.append((sx*1000,cy*1000,top*1000))
PIR=[PIR0]
W=lambda u,z,h_=1.6,w=.75:(u,z,w,h_,'L' if h_<1.8 else 'X')
rechttoren('Traptoren noord',9.2,13.7,-4.3,.1,14.9,18.7,{'W':[W(1.0,2.6,2.1),W(3.2,3.2,2.1),W(1.0,7.0,2.1),W(3.2,8.0,2.1),W(1.0,11.9,1.8)],'Z':[(3.6,.05,1.05,2.7,'A'),W(1.0,3.2,2.1),W(3.6,4.7,2.1),W(1.0,8.2,2.1),W(3.6,9.0,2.1),W(1.0,12.4,2.0),W(3.6,12.6,1.8)]},'WZ')
rechttoren('Traptoren zuid',10.5,13.7,-22.1,-17.35,14.2,17.2,{'N':[W(1.0,2.8,1.5),W(2.3,6.9,2.1),W(1.0,10.4,1.5)],'W':[(1.3,.05,1.1,2.7,'A'),W(1.4,7.0,1.4),W(1.4,10.8,1.4)]},'NW')
log('woonkwartier')
# ================================================================ 6. bakhuis en achterplaats
G6='7 Bakhuis en achterplaats/Muren'; o0=V(50.95,.05,0); hk_=math.radians(7.2); bk=lambda a,b:(o0.x+a*math.cos(hk_)-b*math.sin(hk_),o0.y+a*math.sin(hk_)+b*math.cos(hk_)); LB,BB=18.7,7.1; ZH=7.7
massa('Bakhuis',[bk(0,0),bk(LB,0),bk(LB,BB),bk(0,BB)],ZH,G6)
q=lambda x,t,b,w,ty:((x-318)/27.1,round((1068-b)/27.1,2),w,round((b-t)/27.1,2),ty)
MN=gevel('Bakhuis noord',bk(LB,BB),bk(0,BB),ZH,[q(430,941,1020,1.35,'K'),q(640,928,1015,1.4,'K'),q(708,928,1015,1.4,'K'),(16.9,.5,1.3,3.6,'A')],G6,'Bakhuis',zw=1.7,lijst=(1.75,),anker=[(2.4,6.6),(10.9,6.6),(13.1,6.6),(15.6,6.6)])
for x in(428,706): kap('trapkapel laag',MN,(x-318)/27.1,ZH)
MZH=gevel('Bakhuis zuid',bk(0,0),bk(LB,0),ZH,[(3.8,2.6,1.4,2.2,'K'),(8.6,2.6,1.4,2.2,'K'),(13.8,2.6,1.4,2.2,'K')],G6,'Bakhuis',zw=1.,spek=False)
db=[(0,0),(BB,0),(BB,ZH),(BB/2,13.1),(0,ZH)]; vrijgevel('Bakhuis westgevel',bk(0,BB),bk(0,0),BB/2,ZH-.1,.45,14.3,8,G6,db,[(2.2,8.3,.8,1.3,'L')],zw=1.); vrijgevel('Bakhuis oostgevel',bk(LB,0),bk(LB,BB),BB/2,ZH-.1,.45,14.3,8,G6,db,[(3.55,8.3,.8,1.4,'L')],zw=1.)
c3=lambda a,b,z:(*bk(a,b),z); zadel('Dak bakhuis',c3(.3,BB+.25,ZH-.15),c3(LB-.3,BB+.25,ZH-.15),c3(.3,-.25,ZH-.15),c3(LB-.3,-.25,ZH-.15),c3(.3,BB/2,13.1),c3(LB-.3,BB/2,13.1),'lei','6 Daken/Bakhuis')
for u in(5.9,12.6): m=MN*schuif(u*1000,1900,10600); KAP.setdefault('luikkapel',[]).append(m)
for a in(1.2,9.2,LB-1.0): p=bk(a,BB/2); schoorsteen(p[0],p[1],1.0,.9,12,15.2)
ut=(540-318)/27.1; a0=LB-ut-1.65; massa('Bakhuis traptoren',[bk(a0,BB-1),bk(a0+3.3,BB-1),bk(a0+3.3,BB+3),bk(a0,BB+3)],8.6,G6)
vrijgevel('Bakhuis traptoren voorgevel',bk(a0+3.3,BB+3),bk(a0,BB+3),1.65,8.6,.35,12.4,6,G6,[(0,0),(3.3,0),(3.3,8.6),(1.65,11.2),(0,8.6)],[(.95,.75,1.0,2.6,'A'),(2.3,2.9,.75,1.2,'L'),(2.1,6.6,.75,1.2,'L')],zw=1.7,d=.4,lijst=(1.75,)); gevel('Bakhuis traptoren west',bk(a0,BB+3),bk(a0,BB),8.6,[],G6,'Bakhuis traptoren',zw=1.7); gevel('Bakhuis traptoren oost',bk(a0+3.3,BB),bk(a0+3.3,BB+3),8.6,[],G6,'Bakhuis traptoren',zw=1.7)
zadel('Dak bakhuis traptoren',c3(a0-.15,BB+2.7,8.5),c3(a0-.15,BB/2+.6,8.5),c3(a0+3.45,BB+2.7,8.5),c3(a0+3.45,BB/2+.6,8.5),c3(a0+1.65,BB+2.7,11.2),c3(a0+1.65,BB/2+.6,11.2),'lei','6 Daken/Bakhuis')
massa('Bijgebouw',[(64.6,9.4),(68.3,9.9),(66.8,17.4),(63.2,17.1)],4.25,G6); gevel('Bijgebouw west',(63.2,17.1),(64.6,9.4),4.25,[],G6,'Bijgebouw',zw=0,spek=False,plint=0); gevel('Bijgebouw noord',(66.8,17.4),(63.2,17.1),4.25,[],G6,'Bijgebouw',zw=0,spek=False,plint=0)
q=[(63.0,17.35,4.3),(64.5,9.2,4.3),(68.4,9.8,4.9),(66.9,17.6,4.9)]; zet('Bijgebouw - zinken dak',Part.makeSolid(Part.Shell([Part.Face(Part.makePolygon([V(*mm(p)) for p in f]+[V(*mm(f[0]))])) for f in([q[0],q[1],q[2]],[q[0],q[2],q[3]],[(a,b,4.2) for a,b,_ in(q[0],q[1],q[2])],[(a,b,4.2) for a,b,_ in(q[0],q[2],q[3])])+tuple([[q[i],q[(i+1)%4],(*q[(i+1)%4][:2],4.2),(*q[i][:2],4.2)] for i in range(4)])])),'6 Daken/Bakhuis','zink')
massa('Poortmuur',[(66.8,17.4),(66.7,18.0),(74.3,19.3),(74.4,18.7)],4.9,G6); gevel('Poortmuur',(74.3,19.3),(66.7,18.0),4.9,[(4.6,0,3.0,3.5,'A')],G6,'Poortmuur',zw=2.); MP=vlak((74.3,19.3),(66.7,18.0))[0]; zet('Poortmuur - ezelsrug',_tr(profiel([(-80,4900),(680,4900),(680,4960),(300,5250),(-80,4960)],0,7700),MP),G6,'lijst')
log('bakhuis')
# ================================================================ 10. koetshuis
exec(compile(open(ROOT+'/scripts/koetshuis.py').read(),'koetshuis.py','exec'))
# ================================================================ poort, nis, baldakijn, putten
GP='1 Straatvleugel en poort/Poort en nis'; MP=vlak(Ap,Bp)[0]*schuif(2720,0,0); q=[]
po=bpv(1875,4100,1350,0,True); ni=bpv(520,6980,520,4900,True)
q=ringen(po,[(0,95,70,320),(95,160,-20,300),(160,250,40,300),(250,330,-70,300),(330,400,0,300)])+[s_.common(box(-3e3,3e3,-900,900,4901,9000)) for s_ in ringen(ni,[(0,60,60,200),(60,120,-60,200),(120,200,10,200),(200,270,-110,200)])]
kap_=bpv(2330,4640,1950,2350,True).union(bpv(850,7480,850,4500,True)); kap_=kap_.buffer(420).buffer(-420); veld=kap_.difference(po.buffer(395)).difference(ni.buffer(265)).intersection(sbox(-2600,2350,2600,9000)); q+=[pp(veld,-26,60),box(-790,790,-70,60,4790,4901)]
q.append(pp(kap_.buffer(110).difference(kap_).intersection(sbox(-2600,2380,2600,9000)),-190,60)); q.append(pp(kap_.buffer(60).difference(kap_.buffer(-10)).intersection(sbox(-2600,2380,2600,9000)),-120,60))
q+=[pp(sbox(min(e*1875,e*2275),0,max(e*1875,e*2275),850).buffer(0),-110,60) for e in(-1,1)]+[Part.makeCone(40,150,230,V(e*2390,-90,2170)) for e in(-1,1)]
q+=[octp(300,124,4560,4860,470,195).translated(V(0,40,0)),octp(120,50,4330,4560,300,124).translated(V(0,40,0)),octp(490,203,4860,4930).translated(V(0,40,0))]
kz=7590; q+=[Part.makeCone(150,55,420,V(0,-70,kz)),octp(70,29,kz+380,kz+800).translated(V(0,-70,0))]+bloem(0,-70,kz+470,170)+bloem(0,-70,kz+850,130)+[box(-250,250,-120,-20,kz+600,kz+680)]
zet('Poort - gelede booglijst en nis',_tr(comp(q),MP),GP,'zandsteen')
zet('Poort - deur (halve open stand)',_tr(comp([box(-1870,-1790,520,2300,20,2900),box(1790,1870,520,2300,20,2900)]+[box(e*1775-(12 if e>0 else 0),e*1775+(0 if e>0 else 12),540+i*250,555+i*250,20,2900) for e in(-1,1) for i in range(8)]),MP),GP,'luikrood')
exec(compile(open(ROOT+'/scripts/beelden.py').read(),'beelden.py','exec'))
mesh('Mariabeeld in nis',maria_staand(1500),GP,'lijst',[MP*schuif(0,20,4930)])
reeks('Poortgevel - zijpinakel',pinakel(0,0,10700,14700,16000,150),[MP*schuif(e*2560,-90,0) for e in(-1,1)],GP,'zandsteen')
zet('Poortgevel - middenpinakel',_tr(comp([octp(150,62,15300,17350),octp(100,41,14900,15300,150,62),octp(160,66,17290,17430,260,108),octp(260,108,17430,17500)]),MP*schuif(0,-70,0)),GP,'zandsteen')
mesh('Poortgevel - schildhouder',maria_staand(1150,False),GP,'lijst',[MP*schuif(0,-70,17500)]); w_=Polygon([(-170,520),(170,520),(170,250),(120,120),(0,20),(-120,120),(-170,250)]); reeks('Poortgevel - wapenschild',pp(w_.buffer(-22),-262,-230),[MP*schuif(0,-70,17480)],GP,'luikrood'); reeks('Poortgevel - wapenschild rand',pp(w_,-245,-215),[MP*schuif(0,-70,17480)],GP,'goud')
# baldakijn voor de ingang van de zaal [P]
MD=MZN*schuif(4600,0,0); GB='2 Grote zaal/Baldakijn'; X=1500; Dp=2050; zc=3500; q=[box(-X-220,X+220,-Dp-220,0,0,60)]+[octp(210,87,60,1150).translated(V(e*X,-Dp,0)) for e in(-1,1)]+[box(min(e*X-150,e*X+150),max(e*X-150,e*X+150),-Dp,0,60,1000) for e in(1,)]+[box(-X,X,-Dp-170,-Dp+170,940,1020)]     # ingang links, borstwering voor en rechts (foto)
def bundel(r,z0,z1): return [Part.makeCylinder(r*.62,z1-z0,V(r*.55*math.cos(t),r*.55*math.sin(t),z0)) for t in[math.pi/4+i*math.pi/2 for i in range(4)]]
kp=[k_.translated(V(e*X,-Dp,0)) for e in(-1,1) for k_ in bundel(125,1150,zc-60)+[octp(165,68,1150,1250,130,54),octp(140,58,zc-90,zc-40),octp(140,58,zc-40,zc+130,235,97),octp(235,97,zc+130,zc+200)]]
def paneel(b,z0,z1,n):                           # opengewerkt paneel: vierpassen met zwikgaten
    R_=sbox(-b,z0,b,z1); g=[]; s_=2*b/n; zm=(z0+z1)/2; r=min(s_,z1-z0)*.21
    for i in range(n):
        x=-b+(i+.5)*s_; g.append(shapely.union_all([shapely.Point(x+dx*r*.95,zm+dz*r*.95).buffer(r*.92) for dx,dz in((1,0),(-1,0),(0,1),(0,-1))]))
        g+=[Polygon([(x+e*s_*.44,z+f*(z1-z0)*.02),(x+e*s_*.20,z+f*(z1-z0)*.02),(x+e*s_*.44,z+f*(z1-z0)*.24)]).buffer(-8) for e in(-1,1) for z,f in((z0,1),(z1,-1))]
    return R_.buffer(45,join_style=2).difference(shapely.union_all(g))
def kwartdraai(s,e): s=s.copy(); s.rotate(V(0,0,0),V(0,0,1),-90 if e>0 else 90); return s
af=bpv(X-215,4720,1130,zc-100); zo=bpv(Dp/2-240,4640,1000,zc-100); vlF=sbox(-X-200,zc+200,X+200,5350); vlZ=sbox(-Dp/2-200,zc+200,Dp/2+100,5350)
def voorvlak(vl,op_,w):                          # gelede boog + accoladeboog met hogels + blindtracering
    q=[pp(vl.difference(op_.buffer(150)),0,200)]+ringen(op_,[(0,55,90,200),(55,110,-25,200),(110,150,30,200)])
    q=[s.common(box(-9e3,9e3,-300,400,zc+200,5350)) for s in q]; top=op_.bounds[3]
    for e in(-1,1):
        P_=[(e*w*.98,zc+420),(e*w*.80,top-330),(e*w*.45,top+60),(e*w*.18,top+230),(0,top+560)]; q+=[staaf((a[0],-35,a[1]),(b[0],-35,b[1]),70,80) for a,b in zip(P_,P_[1:])]; q+=[s for a,b in zip(P_[1:],P_[2:]) for s in bloem((a[0]+b[0])/2+e*70,-60,(a[1]+b[1])/2+80,78)]
        for k in(.55,.85): q.append(Part.makeTorus(115,24,V(e*w*k,-6,5150-(0 if k>.6 else -30)),V(0,1,0)))
    return comp(q+bloem(0,-60,5230,110))
bl=[voorvlak(vlF,af,X-60).translated(V(0,-Dp-200,0)),box(-X-290,X+290,-Dp-290,0,5350,5420),box(-X-240,X+240,-Dp-240,0,5420,5480),box(-X-60,X+60,-Dp,0,5150,5350)]
for e in(-1,1): z_=kwartdraai(voorvlak(vlZ,zo,Dp/2-160),-e); z_.translate(V(e*(X+200),-Dp/2-50,0)); bl.append(z_)
bl+=[pp(paneel(X-190,5590,6330,8),-Dp-120,-Dp-20),box(-X,X,-Dp-160,-Dp+20,6375,6470)]
for e in(-1,1): z_=kwartdraai(pp(paneel(Dp/2-200,5590,6330,5),0,100),-e); z_.translate(V(e*(X+120),-Dp/2+10,0)); bl+=[z_,box(min(e*(X-20),e*(X+160)),max(e*(X-20),e*(X+160)),-Dp,0,6375,6470),pinakel(e*(X+30),-Dp-50,5480,6700,8150,135)]
zet('Baldakijn - voet en zuilen',_tr(comp(q+kp),MD),GB,'hardsteen'); zet('Baldakijn - bogen en balustrade',_tr(comp(bl),MD),GB,'zandsteen'); D_=MD*schuif(-650,0,0); zet('Baldakijn - borstwering',_tr(box(-X+195,X-195,-Dp-140,-Dp+140,60,940),MD),GB,'steen1')
zet('Baldakijn - deur',_tr(pr(BG(750,3160,540,60),260,320).cut([box(x-5,x+5,240,268,0,2500) for x in(-250,250)]+[box(-750,750,240,268,2495,2505)]),D_),GB,'deurblauw'); zet('Baldakijn - deuromlijsting',_tr(pr(BG(930,3340,620,60),-35,60).cut(pr(BG(750,3160,540,-20),-90,120)),D_),GB,'zandsteen')
def put(x,y): c=V(x*1000,y*1000,0); return comp([octp(1300,538,0,110).translated(c),octp(1080,447,110,200).translated(c),Part.makeCylinder(800,700,c+V(0,0,180)).cut(Part.makeCylinder(600,900,c+V(0,0,250))),Part.makeCylinder(870,130,c+V(0,0,860)).cut(Part.makeCylinder(600,200,c+V(0,0,800))),Part.makeCylinder(840,60,c+V(0,0,480)).cut(Part.makeCylinder(700,80,c+V(0,0,470)))])
zet('Waterputten',comp([put(9.6,12.6),put(56.5,13.6).translated(V(0,0,zt(56.5,13.6)*1000-90))]),'8 Terrein','hardsteen'); ij=[]
for a in range(4):
    t=a*math.pi/2+.4; P_=[(9600+r*math.cos(t),12600+r*math.sin(t),z) for r,z in((740,980),(740,2350),(640,2680),(420,2900),(210,3080),(90,3350),(30,3700))]; ij+=[buis(p,q,24) for p,q in zip(P_,P_[1:])]+[Part.makeSphere(24,V(*p)) for p in P_]+[Part.makeTorus(120,14,V(9600+590*math.cos(t),12600+590*math.sin(t),2480),V(-math.sin(t),math.cos(t),0))]
zet('Waterput - smeedwerk',comp(ij+[Part.makeTorus(740,22,V(9600,12600,2300)),Part.makeTorus(230,30,V(9600,12600,2620),V(1,0,0)),buis((8860,12600,2620),(10340,12600,2620),20),buis((9600,12600,2600),(9600,12600,1000),9),Part.makeSphere(75,V(9600,12600,3760)),Part.makeCone(40,4,450,V(9600,12600,3800))]),'8 Terrein','ijzer')
# ================================================================ dakkapellen en dakdetails tekenen
def eigen(f):                                    # bekleding in lokale onderdelen
    global BUF; o,BUF=BUF,{}; f(); r,BUF=BUF,o; return r
UM=(V(0,0,0),V(1,0,0),V(0,0,1),V(0,-1,0))
def trapkapel(sl,b,zg,top,n,w,h,zr,d,ty,G):
    r,T=trapkap(0,b,zg,.2,top,n); full=[(-b,0),(b,0)]+r; P=Polygon([mm(p) for p in full]).buffer(0); f=Part.Face(Part.makePolygon([V(x*1000,0,z*1000) for x,z in full+full[:1]])).extrude(V(0,330,0)).cut(box(-w*500,w*500,-90,300,zr*1000,(zr+h)*1000)); m=KAP[sl]
    k=fuse([box(-b*1000,b*1000,320,d*1000,0,zg*1000)]); reeks('Trapdakkapel %s - romp'%sl,comp([f,k]),m,G,'bakvoeg'); reeks('Trapdakkapel %s - dekstenen'%sl,dekstenen(0,T,330,45).fuse(box(-b*1000-40,b*1000+40,-70,60,-60,30)),m,G,'lijst')
    dk=Part.Face(Part.makePolygon([V(x,320,z) for x,z in((-b*1000-130,zg*1000-60),(b*1000+130,zg*1000-60),(0,zg*1000+b*1350),(-b*1000-130,zg*1000-60))])).extrude(V(0,(d+1.0)*1000,0)); reeks('Trapdakkapel %s - leien kap'%sl,dk,m,G,'leidonker')
    def bk():
        bekleed(UM,P.difference(sbox(-w*500,zr*1000,w*500,(zr+h)*1000)),rijen(0),'x')
        for e in(-1,1): bekleed((V(e*b*1000,0 if e>0 else d*1000,0),V(0,e,0),V(0,0,1),V(e,0,0)),sbox(0,0,d*1000,zg*1000),rijen(0),'x'); a=V(e*(b*1000+130),0,zg*1000-60); vv=V(-e*(b*1000+130),0,b*1350+60); L=vv.Length; vv.normalize(); u=V(0,e,0); bekleed((V(a.x,320 if e>0 else (d+1.32)*1000,a.z),u,vv,u.cross(vv)),sbox(0,0,(d+1.0)*1000,L),DAKRIJ['lei'],'x')
    for (_,kl),l in eigen(bk).items(): mesh('Trapdakkapel %s - %s'%(sl,kl),np.concatenate(l).reshape(-1,3,3),G,kl,m)
    UN.setdefault((ty,round(w*1000),round(h*1000)),[]).extend([(x*schuif(0,0,zr*1000),G) for x in m])
GD='6 Daken/Dakkapellen'; trapkapel('trapkapel',1.05,2.65,4.35,4,1.3,1.95,.25,2.4,'T',GD); trapkapel('trapkapel laag',.95,2.2,3.7,4,1.15,1.6,.2,2.2,'T',GD)
# luikdakkapel met zwart-wit zigzagluik en leien spitsje [P]
m=KAP['luikkapel']; reeks('Luikdakkapel - kastje',box(-310,310,-420,1200,-100,1060),m,GD,'wit'); zz=[Part.Face(Part.makePolygon([V(x,-432,z) for x,z in((-265,i*230),(0,i*230+190),(265,i*230),(265,i*230+115),(0,i*230+305),(-265,i*230+115),(-265,i*230))])).extrude(V(0,14,0)) for i in range(-1,6)]; reeks('Luikdakkapel - zigzag',comp(zz).common(box(-265,265,-450,-400,0,1000)),m,GD,'zwart')
sp=[[(-450,-570,1040),(450,-570,1040),(450,1500,1040),(-450,1500,1040)],[(-190,-300,1330),(190,-300,1330),(190,1500,1330),(-190,1500,1330)]]
reeks('Luikdakkapel - spitsje',comp([veelvlak([sp[0],sp[1]]+[(sp[0][i],sp[0][(i+1)%4],sp[1][(i+1)%4],sp[1][i]) for i in range(4)]),octp(200,83,1320,2050,16,7).translated(V(0,-90,0))]),m,GD,'leidonker'); reeks('Luikdakkapel - piron',comp([Part.makeSphere(55,V(0,-90,2080)),Part.makeCone(28,6,330,V(0,-90,2110))]),m,GD,'goud')
for kl,nm in(('wit','pandakkapel wit'),('luikrood','pandakkapel rood')):
    m=KAP[nm]; b=box(-550,550,-250,2200,0,1050); reeks(nm+' - kast',b.cut(box(-440,440,-300,-200,120,950)),m,GD,kl); reeks(nm+' - raam',comp([box(-440,440,-215,-210,120,950)]),m,GD,'glas' if kl=='wit' else 'luikrood'); reeks(nm+' - kap',Part.Face(Part.makePolygon([V(x,-400,z) for x,z in((-700,1000),(700,1000),(0,1750),(-700,1000))])).extrude(V(0,3000,0)),m,GD,'pan')
    if kl=='wit': reeks(nm+' - roeden',comp([box(x-14,x+14,-240,-205,120,950) for x in(-220,0,220)]+[box(-440,440,-240,-205,z-14,z+14) for z in(395,670)]),m,GD,'wit')
m=KAP['frontonkapel']; reeks('Tuindakkapel - kast',box(-640,640,-150,2300,0,2050).cut(box(-520,520,-200,60,130,1930)),m,GD,'wit'); reeks('Tuindakkapel - glas',box(-520,520,20,26,130,1930),m,GD,'glaslicht')
reeks('Tuindakkapel - roeden',comp([box(-45,45,-60,25,130,1930)]+[box(-520,520,-50,25,z-14,z+14) for z in(490,850,1210,1570)]+[box(e*280-12,e*280+12,-50,25,130,1930) for e in(-1,1)]),m,GD,'wit'); reeks('Tuindakkapel - kap',veelvlak([[(-790,-300,2050),(790,-300,2050),(790,3300,2050),(-790,3300,2050)],[(-790,-300,2050),(790,-300,2050),(0,350,2850)],[(790,-300,2050),(790,3300,2050),(0,3300,2850),(0,350,2850)],[(-790,-300,2050),(0,350,2850),(0,3300,2850),(-790,3300,2050)],[(-790,3300,2050),(790,3300,2050),(0,3300,2850)]]),m,GD,'leidonker')
m=KAP['torenluikje']; reeks('Torenluikje',comp([box(-300,300,-160,1000,-60,560).cut(box(-190,190,-200,-60,40,460)),Part.Face(Part.makePolygon([V(x,-240,z) for x,z in((-400,540),(400,540),(0,1000),(-400,540))])).extrude(V(0,1200,0)),Part.makeCone(60,15,420,V(0,-180,900))]),m,'6 Daken/Ui-spits','loodwit'); reeks('Torenluikje - rood luik',box(-190,190,-110,-70,40,460),m,'6 Daken/Ui-spits','luikrood'); reeks('Torenluikje - balletje',Part.makeSphere(60,V(0,-180,1360)),m,'6 Daken/Ui-spits','goud')
reeks('Dakspitsje galerij',comp([octp(700,290,-200,700),octp(850,352,700,820),octp(820,340,820,1450,430,178),octp(430,178,1450,2300,20,8),Part.makeSphere(80,V(0,0,2380))]),KAP['dakspitsje'],'6 Daken/Galerij','lood')
# schoorstenen met speklagen
for i,(x,y,a,b,z0,z1,v) in enumerate(SCH):
    X0,X1,Y0,Y1=[c*1000 for c in(x-a/2,x+a/2,y-b/2,y+b/2)]; zet('Schoorsteen %d'%(i+1),box(X0,X1,Y0,Y1,z0*1000,z1*1000).fuse(box(X0-60,X1+60,Y0-60,Y1+60,z1*1000-10,z1*1000+90)),'6 Daken/Schoorstenen','bakvoeg')
    for A,B in(((x-a/2,y-b/2),(x+a/2,y-b/2)),((x+a/2,y-b/2),(x+a/2,y+b/2)),((x+a/2,y+b/2),(x-a/2,y+b/2)),((x-a/2,y+b/2),(x-a/2,y-b/2))): M,L,_=vlak(A,B); bekleed(assen(M),sbox(0,z0*1000,L,z1*1000-10),rijen(0),'6 Daken/Schoorstenen')
    if v: KAP.setdefault('vaan',[]).append(schuif(x*1000,y*1000,z1*1000+90))
m=KAP['vaan']; reeks('Vaantje op schoorsteen',comp([buis((sx*380,sy*380,0),(0,0,750),18) for sx in(-1,1) for sy in(-1,1)]+[buis((0,0,600),(0,0,2300),20),Part.makeSphere(60,V(0,0,1150)),buis((-260,0,1650),(260,0,1650),12)]),m,'6 Daken/Schoorstenen','ijzer'); reeks('Vaantje - vlag',box(20,480,-6,6,1950,2200),m,'6 Daken/Schoorstenen','goud')
# nokken, pirons, goten
for g in sorted({g for *_,g in NOK}): zet('Nokken en hoekkepers - '+g.split('/')[-1],comp([buis(mm(a),mm(b),75) for a,b,gg in NOK if gg==g and math.dist(a,b)>.2]),g,'pan' if 0 else 'lood')
zet('Pirons',comp([s for x,y,z in PIR for s in(buis((x,y,z-100),(x,y,z+900),20),Part.makeSphere(90,V(x,y,z+450)))]),KL,'lood')
go=[]; pg_=[]
for A,B,z,pu_ in(((.2,34.8),(.2,ya+2.8),ZN,(6.9,)),((.2,ya-2.8),(.2,10.2),ZN,(4.9,)),((6.5,10.3),(6.5,ya-3),ZN,(5.4,)),((6.5,ya+3),(6.5,27.3),ZN,(.35,)),((21.1,10.2),(6.6,10.2),ZZ,(.3,14.2)),((34.3,10.1),(21.6,10.1),ZB,(4.0,)),((43,-.4),(43,13.2),ZK,(5.8,13.3)),((-.2,-.2),(-1.85,-22),6.6,(.4,)),((13.65,-4.4),(13.65,-17.3),ZW_,()),((.3,-30.1),(1.0,-35.0),9.7,(4.7,)),(bk(LB-.5,BB),bk(.5,BB),ZH,(.6,10.2,17.9)),(bk(.5,0),bk(LB-.5,0),ZH,(8,))):
    M,L,_=vlak(A,B); go.append(_tr(box(0,L,-330,-130,z*1000-240,z*1000-90).cut(box(20,L-20,-310,-150,z*1000-215,z*1000)),M)); pg_+=[_tr(comp([buis((u*1000,-120,250),(u*1000,-120,z*1000-200),48),box(u*1000-110,u*1000+110,-220,-20,z*1000-420,z*1000-200)]),M) for u in pu_]
zet('Goten',comp(go),'6 Daken/Goten en regenpijpen','lood'); zet('Regenpijpen',comp(pg_),'6 Daken/Goten en regenpijpen','lood')
reeks('Muuranker',comp([box(-22,22,-40,5,-420,420),box(-45,45,-34,5,-20,20)]),ANK,'9 Muurankers','ijzer')
reeks('Zuil kleine binnenplaats',zuil(2550),ZUK,'5 Woonkwartier/Kleine binnenplaats','zuilsteen')
for k,(s,m) in BOK.items(): reeks('Boog kleine binnenplaats %d'%k,s,m,'5 Woonkwartier/Kleine binnenplaats','zandsteen')
log('dakkapellen')
# ================================================================ vensters plaatsen, massa's uitsnijden, bekleding wegschrijven
NMV={'K':'Kruisvenster','R':'Kruisvenster met rode korf','H':'Half kruisvenster','L':'Klein venster','G':'Schuifraam tuingevel','T':'Dakkapelvenster','P':'Roedenraam','Z':'Luikvenster','X':'Half venster met zigzagluik','V':'Hoog roedenraam','A':'Boogdeur','Ar':'Boogdeur rood'}; NMV.update(NMV_X)
for (ty,w,h),pl_ in sorted(UN.items()):
    for dn,s,kl in venster(ty,w,h):
        if len(s.Faces): reeks('%s %dx%d - %s'%(NMV[ty],w/10,h/10,dn),s,[p for p,_ in pl_],'9 Vensters/%s'%NMV[ty],kl)
dbl=[]
for (nm,(g,l)) in MAS.items():
    s=fuse(l); c=GAT.get(nm,[])+[q for n_o,q in DOOR if n_o!=nm and s.BoundBox.intersect(q.BoundBox)]
    if c: s=s.cut(c)
    zet(nm+' - massa',s,g,'bakvoeg')
BD=0
for (g,kl),l in sorted(BUF.items()): t=np.concatenate(l); BD+=len(t); mesh('%s - %s'%(g.replace('/Muren','').split(' ',1)[1].replace('/',' '),kl),t,g,kl)
log('%d driehoeken bekleding'%BD)
# ================================================================ terrein
T='8 Terrein'; zet('Straat',prisma([mm(p) for p in[(-14,-42),(.3,-42),(1.2,-35),(-1.9,-30),(-1.8,-22),(.2,0),(.2,46),(-14,46)]],-120,12),T,'keien'); zet('Hofstraat en achterplaats',prisma([mm(p) for p in[(.2,34.8),(41.9,37.2),(42,-1),(50,0),(70,2.2),(78,20),(78,46),(.2,46)]],-120,10),T,'keien')
zet('Grote binnenplaats - klinkers',prisma([mm(p) for p in[(.0,10),(43.1,10),(43.1,19),(34.4,19),(34.4,30.3),(6.4,30.3),(.0,22)]],-120,14),T,'klinker'); ks=[box(x*1000-140,x*1000+140,10300,29200,14,20) for x in(13.2,19.9,26.8)]+[box(6600,34300,y*1000-140,y*1000+140,14,20) for y in(16.0,22.2)]+[box(-3000,43000,ya*1000-250,ya*1000+250,14,20)]; zet('Grote binnenplaats - hardstenen banen',fuse(ks),T,'hardsteen')
zet('Kleine binnenplaats - keien',prisma([mm(p) for p in[(2,0),(14,0),(14,-20.5),(2,-20.5)]],-120,14),T,'bestrating'); zet('Tuin - gras',prisma([mm(p) for p in[(26,-4),(61,-2),(61.5,-21.5),(26,-25)]],-120,30),T,'gras'); zet('Tuin - paden',prisma([mm(p) for p in[(21.4,-.6),(70,1.5),(64,-21),(22,-26.6)]],-120,12),T,'bestrating')
vj=V(54800,-13600,0); zet('Tuin - vijverrand',Part.makeCylinder(3300,420,vj).cut(Part.makeCylinder(2950,500,vj+V(0,0,60))),T,'hardsteen'); zet('Tuin - water',Part.makeCylinder(2950,300,vj),T,'water'); 
bv=comp([box(-450,450,-450,450,0,250),box(-330,330,-330,330,250,1150),box(-420,420,-420,420,1150,1280)]); bv.translate(V(43500,-14200,0)); zet('Tuin - sokkel',bv,T,'hardsteen'); q=V(43500,-14200,1900); zet('Tuin - armillarium',comp([Part.makeTorus(560,28,q,V(*d)) for d in((1,0,.2),(0,1,.2),(.3,.2,1))]+[buis(tuple(q-V(420,0,520)),tuple(q+V(420,0,520)),16),Part.makeCone(120,40,160,V(43500,-14200,1250))]),T,'ijzer')
mesh('Tuin - verguld fonteinbeeld',maria_staand(1300,False),T,'goud',[schuif(54800,-13600,900)]); zet('Tuin - fonteinschaal',Part.makeCone(120,470,170,V(54800,-13600,2190)),T,'goud'); zet('Tuin - fonteinvoet',Part.makeCone(480,260,700,V(54800,-13600,200)),T,'hardsteen')
def haag(p,b=700,h=700): return comp([_tr(box(0,vlak(a,c)[1],0,b,0,h),vlak(a,c)[0]) for a,c in zip(p,p[1:])])
zet('Tuin - buxushagen',haag([(29,-3.2),(52,-2.4)]).fuse(haag([(30,-22.8),(58,-19.8)])),T,'gras'); zet('Tuinmuur',_tr(box(0,40000,-0,450,0,2900).fuse(profiel([(-60,2900),(510,2900),(225,3150)],0,40000)),vlak((62.5,-21.0),(25.4,-26.6))[0]).common(box(25450,62500,-40000,0,0,9000)),T,'rbakmuur')
MTR=vlak((62.5,1.0),(62.5,-21.0)); L=22000; M_=vlak((62.5,-21.0),(62.5,1.0))[0]; MW_=vlak((62.5,1.0),(62.5,-21.0))[0]; nis=pr(BG(1300,2750,1250,300),-10,900); nis.translate(V(L/2,0,0)); w_=box(0,L,0,1100,0,3300).cut(nis)
zet('Terrasmuur - kern en nis',_tr(w_,MW_),T,'bakvoeg'); bekleed(assen(MW_),sbox(0,0,L,3300).difference(shapely.affinity.translate(Polygon([(p.x,p.z) for p in BG(1300,2750,1250,300).discretize(60)]),L/2,0)),rijen(0,False),T)
nb_=7; bb=L/nb_; zet('Terrasmuur - pijlers en lijsten',_tr(comp([box(i*bb-280,i*bb+280,-90,300,0,4300) for i in range(nb_+1)]+[box(0,L,-120,320,3200,3400),box(0,L,-60,260,4100,4230)]),MW_),T,'hardsteen'); bal=draai([(60,0),(70,40),(45,120),(95,280),(50,520),(45,600),(70,690)]); reeks('Terrasmuur - baluster',bal,[MW_*schuif(i*bb+280+(bb-560)*(k+.5)/9,110,3400) for i in range(nb_) for k in range(9)],T,'hardsteen'); reeks('Terrasmuur - tuinvaas',draai([(150,0),(90,120),(260,330),(290,520),(200,560),(60,700)]),[MW_*schuif(i*bb,100,4300) for i in range(nb_+1)],T,'hardsteen')
zet('Terras',box(62600,70000,-21000,1000,0,3290).cut(box(62600,63650,-22000,2000,-10,9000)),T,'bestrating')
for (g,kl),l in sorted(BUF.items()):
    if g==T: mesh('Terrasmuur - %s'%kl,np.concatenate(l),T,kl)
# controle: DUBBEL = bekledingen die in hetzelfde vlak over elkaar liggen (geeft zwarte vlekken)
_dub=[]
for i_,(a_,p_) in enumerate(VLK):
    o1,u1,v1,n1=[np.array(tuple(q)) for q in a_]
    for b_,r_ in VLK[:i_]:
        o2,u2,v2,n2=[np.array(tuple(q)) for q in b_]
        if n1@n2<.9999 or abs((o2-o1)@n1)>6: continue
        t_=shapely.affinity.affine_transform(r_,[u2@u1,v2@u1,u2@v1,v2@v1,(o2-o1)@u1,(o2-o1)@v1]); q_=p_.intersection(t_)
        if q_.area>5e4: c_=q_.representative_point(); w_=(o1+u1*c_.x+v1*c_.y)/1000; _dub.append((round(q_.area/1e6,2),[round(float(k),1) for k in w_],[round(float(k)) for k in n1]))
log('DUBBEL: %d'%len(_dub)); [print('  ',d) for d in sorted(_dub,key=lambda d:-d[0])[:40]]
opslaan()
