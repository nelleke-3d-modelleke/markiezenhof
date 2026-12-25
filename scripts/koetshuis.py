"""Koetshuis (voorraadschuur, 1508-14; na de brand van 10-8-1935 herbouwd, 1984-85 gerestaureerd, sinds 2016 West-Brabants Archief), Hofstraat 2B. Wordt met exec ingelezen door bouw_hof.py.
Assen: a = langs de Hofstraat van west naar oost, b = van de Hofstraat naar de tuin (m). [L] laser + BAG, [F] foto RCE 20032053 (1967), [T] plattegronden 1986 (Studies uit Bergen op Zoom deel 5), [O] luchtfoto 2021-24, [A] aangenomen."""
# golfpannen en vorsten, overgenomen uit ~/Programming/gouvernement/scripts/bouw_gouvernement.py
def golf(as_,P,groep):
    """golfpannen 220 x 300 zichtmaat op een vlak; 6 stroken per pan"""
    O_,U,V_,N=[np.array(tuple(a),float) for a in as_]; B_,R_,K=220.,300.,6; pf=np.array([10,34,46,34,10,0,10.]); x0,y0,x1,y1=P.bounds; shapely.prepare(P); nx,ny=int((x1-x0)/B_)+2,int((y1-y0)/R_)+2
    c,r=np.meshgrid(np.arange(nx),np.arange(ny)); t=rng.integers(0,3,c.shape)
    for k in range(K):
        a=x0-60+c*B_+k*B_/K; b=a+B_/K; v0=y0+r*R_; bx=shapely.box(a,v0,b,v0+R_); vol=shapely.covers(P,bx); half=shapely.intersects(P,bx)&~vol
        W=lambda u,v,h:O_+np.multiply.outer(u,U)+np.multiply.outer(v,V_)+np.multiply.outer(h,N)
        A_,B1,Y=a[vol],b[vol],v0[vol]; o=np.ones_like(A_); q=[W(A_,Y,o*(pf[k]+34)),W(B1,Y,o*(pf[k+1]+34)),W(B1,Y+R_,o*(pf[k+1]+4)),W(A_,Y+R_,o*(pf[k]+4))]; z=[W(A_,Y,o*0),W(B1,Y,o*0)]
        T=np.stack([np.stack(x,1) for x in((q[0],q[1],q[2]),(q[0],q[2],q[3]),(z[0],z[1],q[1]),(z[0],q[1],q[0]))],1)
        for s in range(3): naar_buf((groep,TINT['pan'][s]),T[t[vol]==s].reshape(-1,3,3))
        g,ix=shapely.intersection(bx[half],P),np.flatnonzero(half.ravel()); av,vv,tv=a.ravel(),v0.ravel(),t.ravel()
        for gg,i in zip(g,ix):
            for h in getattr(gg,'geoms',[gg]):
                if h.geom_type!='Polygon' or h.area<60: continue
                for d in shapely.constrained_delaunay_triangles(h).geoms:
                    co=np.array(shapely.geometry.polygon.orient(d).exterior.coords)[:3]; hh=pf[k]+(pf[k+1]-pf[k])*(co[:,0]-av[i])/(B_/K)+30*(1-(co[:,1]-vv[i])/R_)+4; naar_buf((groep,TINT['pan'][tv[i]]),(O_+np.outer(co[:,0],U)+np.outer(co[:,1],V_)+np.outer(hh,N))[None])
def vorst(a,b):
    a,b=V(*mm(a)),V(*mm(b)); L=(b-a).Length; n=max(1,round(L/330)); d=(b-a)*(1/n); s=[]
    for i in range(n): p=a+d*i+V(0,0,-18); s.append(Part.makeCone(112,96,d.Length*1.04,p,d))
    return s
GK='10 Koetshuis'; hK=math.radians(23.38); kh=lambda a,b:(78.03+a*math.cos(hK)+b*math.sin(hK),32.59+a*math.sin(hK)-b*math.cos(hK)); LK,BK=21.7,10.5; ZG_=7.6; sN=1.53; zN=lambda b:7.85+sN*b; zW=lambda a:10.0+1.5*a; zO=lambda a:10.15+1.5*(LK-a)      # dakvlakken [L]
VENSTER=VENSTER+('Ah','D'); _venster0=venster
def venster(ty,w,h):
    if ty=='Ah':                                 # laadluik: getoogd, hardstenen blokken, rollaag, planken met gehengen [F]
        P=bp(w/2,h,True,w*.36); r=[('luik',pp(P,70,112).cut([box(x-4,x+4,60,80,0,h) for x in np.arange(-w/2+w/9,w/2-9,w/9)]),'luikrood'),('gehengen',comp([box(-w/2+40,w/2-90,56,72,z,z+50) for z in(260,h-520)]),'ijzer')]; q=[]; z=0; k=0
        while z<h-w*.36-40: a=(210,120)[k%2]; zz=min(z+235,h-w*.36); q+=[box(min(e*w/2,e*(w/2+a)),max(e*w/2,e*(w/2+a)),-14,60,z+4,zz-4) for e in(-1,1)]; z=zz; k+=1
        ring=P.buffer(235,join_style=1).difference(P).intersection(sbox(-9e3,h-w*.36,9e3,9e3)); n=17; cx=h-w*.62; st=[]
        for i in range(n): t0,t1=[math.pi*(j/n) for j in(i,i+1)]; st.append(ring.intersection(Polygon([(0,cx)]+[(3e3*math.cos(t),cx+3e3*math.sin(t)) for t in(t0+.006,t1-.006)])))
        return r+[('omlijsting',comp(q+[box(-w/2-130,w/2+130,-45,70,-190,-4)]),'zandsteen'),('rollaag',comp([pp(s_,-12,50) for s_ in st]),'kbak0')]
    if ty=='D':                                  # houten venster van de herbouw: zes ruiten per vleugel [A]
        return [('kozijn',comp([box(-w/2,w/2,60,150,0,h).cut([box(-w/2+70,-35,50,200,70,h-70),box(35,w/2-70,50,200,70,h-70)])]+[box(e*w/4+(17 if e>0 else -17)-11,e*w/4+(17 if e>0 else -17)+11,95,130,0,h) for e in(-1,1)]+[box(-w/2,w/2,95,130,h*i/4-11,h*i/4+11) for i in(1,2,3)]),'wit'),('glas',box(-w/2,w/2,120,126,0,h),'glas'),('dorpel',box(-w/2-60,w/2+60,-60,90,-90,0),'zandsteen'),('strek',comp([box(-w/2-90+i*(w+180)/n+4,-w/2-90+(i+1)*(w+180)/n-4,-11,50,h+4,h+225) for n in[round((w+180)/72)] for i in range(n)]),'kbak0')]
    return _venster0(ty,w,h)
NMV_X={'Ah':'Laadluik','D':'Roedenvenster koetshuis'}
massa('Koetshuis',[kh(0,BK),kh(LK,BK),kh(LK,0),kh(0,0)],ZG_,GK+'/Muren'); r_=[(0,ZG_-.05),(1.38,9.9),(BK-1.38,9.9),(BK,ZG_-.05)]
MAS['Koetshuis'][1]+=[_tr(pp(Polygon([mm(q) for q in r_]),0,500),vlak(*q)[0]) for q in((kh(0,0),kh(0,BK)),(kh(LK,BK),kh(LK,0)))]
HL=[(LK-a,4.15,1.25,1.65,'Ah') for a in(4.7,10.7,16.6)]; DK_=[(4.93,0),(16.8,0),(7.8,1),(11.5,1),(15.1,1),(18.6,1)]
KN_=gevel('Koetshuis Hofstraat',kh(LK,0),kh(0,0),ZG_,HL,GK+'/Muren','Koetshuis',zw=3.22,plint=0,lijst=(3.22,))
sil=[(BK-1.38,9.9),(1.38,9.9)]
KW_=gevel('Koetshuis westgevel',kh(0,0),kh(0,BK),ZG_,[(4.9,1.72,1.7,2.75,'Ar'),(2.0,3.3,1.1,1.5,'D'),(8.0,3.3,1.1,1.5,'D'),(5.0,6.2,1.3,1.6,'D')],GK+'/Muren','Koetshuis',zw=2.4,sil=sil,plint=0,spek=False)
KZ_=gevel('Koetshuis tuingevel',kh(0,BK),kh(LK,BK),ZG_,[(a,3.35,1.45,2.1,'D') for a,k in DK_ if k]+[(3.3,3.35,.9,1.5,'D')],GK+'/Muren','Koetshuis',zw=2.4,plint=0,spek=False)
gevel('Koetshuis oostgevel',kh(LK,BK),kh(LK,0),ZG_,[],GK+'/Muren','Koetshuis',zw=3.22,sil=sil,plint=0)
hb=[]; z=3.3; k=0
while z<7.3: h_=.145 if k%2 else .20; w_=.46 if k%2 else .26; hb.append((z,h_,w_)); z+=h_+.03; k+=1     # hoekblokken [F]
zet('Koetshuis - hoekblokken',comp([_tr(box(*((0,w*1000) if e<0 else (L-w*1000,L)),-13,40,z*1000,(z+h)*1000),M) for M,L,e in((KN_,LK*1000,-1),(KN_,LK*1000,1),(KW_,BK*1000,-1)) for z,h,w in [(z,h,w if M is KN_ else .72-w) for z,h,w in hb]]),GK+'/Muren','zandsteen')
# kap: twee lange schilden en twee wolfseinden
o_=.25; zv0=zN(-o_); bW=(zW(-.15)-7.85)/sN; bO=(zO(LK+.15)-7.85)/sN; aW=(zN(BK/2)-10)/1.5; aO=LK-(zN(BK/2)-10.15)/1.5; k3=lambda a,b,z:(*kh(a,b),z); G_=[-.15,LK+.15]
Nv=[k3(-.15,-o_,zv0),k3(LK+.15,-o_,zv0),k3(LK+.15,bO,zN(bO)),k3(aO,BK/2,zN(BK/2)),k3(aW,BK/2,zN(BK/2)),k3(-.15,bW,zN(bW))]; sp_=lambda a,b,z:k3(a,BK-b,z)
Zv=[sp_(-.15,-o_,zv0),sp_(LK+.15,-o_,zv0),sp_(LK+.15,bO,zN(bO)),sp_(aO,BK/2,zN(BK/2)),sp_(aW,BK/2,zN(BK/2)),sp_(-.15,bW,zN(bW))]
Wv=[Nv[5],Nv[4],Zv[5]]; Ov=[Nv[2],Nv[3],Zv[2]]; DG=GK+'/Dak'
vl_=[Nv,Zv,Wv,Ov,[Nv[0],Nv[5],Zv[5],Zv[0]],[Nv[1],Nv[2],Zv[2],Zv[1]],[Nv[0],Nv[1],Zv[1],Zv[0]]]; kap_k=Part.makeSolid(Part.makeShell([Part.Face(Part.makePolygon([V(*[c_*1000 for c_ in p]) for p in q+q[:1]])) for q in vl_])); kap_k=kap_k if kap_k.Volume>0 else kap_k.reversed()
kap_k=kap_k.cut(fuse(MAS['Koetshuis'][1]).common(comp([_tr(box(-10,LK*1000+10,-10,480,7e3,2e4),M) for M in(KN_,KZ_)]+[_tr(box(-10,BK*1000+10,-10,480,7e3,2e4),M) for M in(KW_,vlak(kh(LK,BK),kh(LK,0))[0])]))) ; kap_k=kap_k.cut(comp([_tr(box(-9e3,2e4,-900,60,7e3,9720),KW_),_tr(box(-9e3,2e4,-900,60,7e3,9870),vlak(kh(LK,BK),kh(LK,0))[0])])); zet('Koetshuis - kap',kap_k,DG,'pan')
# dakkapellen: Mk = plaats op het dak, x langs de goot, -y naar buiten
MKN=KN_; MKZ=KZ_; gaten={0:[],1:[]}; DKm=[]
for a,k in DK_: M,u=(MKZ,a) if k else (MKN,LK-a); DKm.append(M*schuif(u*1000,0,0)); gaten[k].append((a-.86,a+.86,-1.,1.52))
hij=(10.97,1.12,1.95); gaten[0].append((hij[0]-hij[1],hij[0]+hij[1],-1.,hij[2]))
for k,vv in((0,Nv),(1,Zv)):                     # pannen met uitsparing voor de kapellen
    p=[V(*mm(q)) for q in vv]; n=(p[1]-p[0]).cross(p[3]-p[0]); n.normalize(); n=n if n.z>0 else n*-1; u=V(0,0,1).cross(n); u.normalize(); v=n.cross(u); o=p[0] if (p[1]-p[0]).dot(u)>0 else p[1]; f2=lambda q:((q-o).dot(u),(q-o).dot(v)); P=Polygon([f2(q) for q in p]).buffer(0)
    if hij and k==0: a,h_,t=hij; P=P.difference(Polygon([f2(V(*mm(k3(x,b,zN(b))))) for x,b in((a-h_,-1),(a+h_,-1),(a+h_,.95),(a,t),(a-h_,.95))]).buffer(0))
    for a0,a1,b0,b1 in gaten[k][:6 if k else 2]: P=P.difference(Polygon([f2(V(*mm((k3 if k==0 else sp_)(x,b,zN(b))))) for x,b in((a0,b0),(a1,b0),(a1,b1),(a0,b1))]).buffer(0))
    golf((o,u,v,n),P,DG)
for vv in(Wv,Ov):
    p=[V(*mm(q)) for q in vv]; n=(p[1]-p[0]).cross(p[2]-p[0]); n.normalize(); n=n if n.z>0 else n*-1; u=V(0,0,1).cross(n); u.normalize(); v=n.cross(u); golf((p[0],u,v,n),Polygon([((q-p[0]).dot(u),(q-p[0]).dot(v)) for q in p]).buffer(0),DG)
zf=10050; rk=box(-860,860,-60,1530,7700,zf).cut([box(-760,760,-90,40,7830,zf-130)]); wig=Part.Face(Part.makePolygon([V(-2e3,y,z) for y,z in((-300,7000),(1700,7000),(1700,zN(1.7)*1000-140),(-300,zN(-.3)*1000-140),(-300,7000))])).extrude(V(4e3,0,0)); rk=rk.cut(wig)
reeks('Koetshuis dakkapel - romp',rk,DKm,GK+'/Dakkapellen','wit'); reeks('Koetshuis dakkapel - raam',comp([box(-760,760,-40,30,7830,zf-130).cut([box(x0,x1,-90,90,7900,zf-200) for x0,x1 in((-690,-30),(30,690))])]+[box(e*360-10,e*360+10,-25,10,7830,zf-130) for e in(-1,1)]+[box(-760,760,-25,10,z,z+20) for z in(8480,9120)]),DKm,GK+'/Dakkapellen','wit'); reeks('Koetshuis dakkapel - glas',box(-760,760,-8,-2,7830,zf-130),DKm,GK+'/Dakkapellen','glas')
reeks('Koetshuis dakkapel - zinken dak',comp([box(-930,930,-150,1560,zf,zf+70)]+[box(x-14,x+14,-150,1560,zf+70,zf+105) for x in(-900,-450,0,450,900)]),DKm,GK+'/Dakkapellen','zink')
# hijskapel boven het middelste luik, met puntdak en hijsbalk [O]
a,h_,t=hij; Mh=[KN_*schuif((LK-a)*1000,0,0)]; zk_=9.35; zt_=zN(t); sl=[(-1000,7500),(1000,7500),(1000,zk_*1000),(0,zt_*1000-120),(-1000,zk_*1000)]; wh=Part.Face(Part.makePolygon([V(-2e3,y,z) for y,z in((-300,7000),(2600,7000),(2600,zN(2.6)*1000-140),(-300,zN(-.3)*1000-140),(-300,7000))])).extrude(V(4e3,0,0))
reeks('Koetshuis hijskapel - romp',profiel([(0,0),(1,0),(1,1)],0,1) if 0 else pp(Polygon(sl),-40,2300).cut([wh,box(-560,560,-90,30,7760,9250)]),Mh,GK+'/Dakkapellen','bruin'); reeks('Koetshuis hijskapel - luik',comp([box(-560,-6,-10,25,7760,9250),box(6,560,-10,25,7760,9250)]),Mh,GK+'/Dakkapellen','luikrood')
dk_=Polygon([(-1190,zk_*1000-150),(0,zt_*1000-20),(1190,zk_*1000-150),(1190,zk_*1000-20),(0,zt_*1000+110),(-1190,zk_*1000-20)]); reeks('Koetshuis hijskapel - loden dak',pp(dk_,-330,2500).cut([wh]),Mh,GK+'/Dakkapellen','lood'); reeks('Koetshuis hijskapel - hijsbalk',comp([box(-75,75,-1050,400,9560,9740),buis((0,-900,9560),(0,-900,9400),14),Part.makeTorus(55,12,V(0,-900,9345),V(1,0,0))]),Mh,GK+'/Dakkapellen','ijzer')
nk=[(Nv[4],Nv[3]),(Nv[5],Nv[4]),(Zv[5],Nv[4]),(Nv[2],Nv[3]),(Zv[2],Nv[3])]; zet('Koetshuis - vorsten',comp(sum([vorst(a_,b_) for a_,b_ in nk],[])),DG,'pan1')
gt=[]                                            # zinken bakgoten op beugels en regenpijpen [F]
for M in(KN_,KZ_): gt+=[_tr(comp([profiel([(-420,7560),(-420,7430),(-250,7400),(-20,7400),(-20,7420),(-240,7420),(-405,7445),(-405,7560)],-150,LK*1000+150)]),M)]
zet('Koetshuis - goten',comp(gt),DG,'zink'); br=comp([box(-16,16,-400,0,7375,7398),staaf((0,-380,7380),(0,-5,7110),26,14),box(-16,16,-14,4,7080,7400)]); reeks('Koetshuis - gootbeugel',br,[M*schuif(x,0,0) for M in(KN_,KZ_) for x in np.linspace(500,LK*1000-500,13)],DG,'ijzer')
rp=[_tr(comp([buis((u*1000,-90,1500),(u*1000,-90,7050),45),buis((u*1000,-90,7050),(u*1000,-250,7420),45),buis((u*1000,-90,1500),(u*1000,-90,2800),58)]),M) for M,u in((KN_,1.9),(KN_,LK-.75),(KZ_,.6),(KZ_,LK-.8))]; zet('Koetshuis - regenpijpen',comp(rp),DG,'zink')
p_=kh(LK-.55,7.0); schoorsteen(p_[0],p_[1],.75,.75,10.2,13.1)
kk=comp([box(-450,450,-560,0,1200,2230).cut(box(-360,360,-470,10,1300,2400)),box(-360,360,-470,0,2150,2165)]+[box(x-9,x+9,-470,0,2165,2190) for x in range(-300,301,100)]); reeks('Koetshuis - koekoek kelder',kk,[M*schuif(u*1000,0,-(0 if M is KN_ else 330)) for M,u in((KN_,LK-18.3),(KN_,LK-8.6),(KN_,LK-.9),(KZ_,18.4),(KZ_,10.5),(KZ_,3.4))],GK+'/Muren','hardsteen')
# ================================================================ muur langs de Hofstraat en overdekte poort naast het koetshuis [L][O][F]
mu=[(42.2,36.6),(46.0,36.8),(56.2,38.0),(64.8,38.8),(73.6,40.3),(75.8,40.9),(76.7,38.8),(76.55,37.2)]; GM=GK+'/Hofstraatmuur en poort'; dik=.45; ez=[]
for i,(A,B) in enumerate(zip(mu,mu[1:])):
    M,L,n=vlak(B,A) if i<5 else vlak(B,A); L_=L/1000; massa('Hofstraatmuur',[A,B,(B[0]-n[0]*dik,B[1]-n[1]*dik),(A[0]-n[0]*dik,A[1]-n[1]*dik)],4.55,GM,0.); gevel('Hofstraatmuur %d buiten'%i,B,A,4.55,[],GM,'Hofstraatmuur',zw=2.6,plint=0); gevel('Hofstraatmuur %d binnen'%i,(A[0]-n[0]*dik,A[1]-n[1]*dik),(B[0]-n[0]*dik,B[1]-n[1]*dik),4.55,[],GM,'Hofstraatmuur',zw=2.2,plint=0)
    for s_ in(-1,1): c=V(M.A14,M.A24,M.A34)-V(n[0],n[1],0)*(dik*500)+V(0,0,4550); u=V(M.A11,M.A21,M.A31)*s_; y=V(n[0],n[1],0)*s_; v=y*-.66+V(0,0,.75); v.normalize(); nn=u.cross(v); o=c+y*330 if s_>0 else c+y*330+V(M.A11,M.A21,M.A31)*L; bekleed((o,u,v,nn),sbox(0,0,L,470),[(0,235,'pan'),(235,470,'pan')],GM)
    ez.append(_tr(profiel([(-90,4530),(540,4530),(225,4870)],0,L),M))
zet('Hofstraatmuur - pannenkap',comp(ez),GM,'pan')
PA,PB=kh(0,-.02),(76.55,37.2); M,L,n=vlak(PA,PB); d_=.7; q=[(PB[0],PB[1]),(PA[0],PA[1]),(PA[0]-n[0]*d_,PA[1]-n[1]*d_),(PB[0]-n[0]*d_,PB[1]-n[1]*d_)]
q=q if Polygon(q).exterior.is_ccw else q[::-1]; massa('Hofstraatpoort',q,5.45,GM); op_=[(L/2000,1.75,3.1,3.0,'Ar')]; gevel('Hofstraatpoort buiten',PA,PB,5.45,op_,GM,'Hofstraatpoort',zw=2.6,plint=0); gevel('Hofstraatpoort binnen',(PB[0]-n[0]*d_,PB[1]-n[1]*d_),(PA[0]-n[0]*d_,PA[1]-n[1]*d_),5.45,[(L/2000,1.7,3.1,3.05,'Ax')],GM,'Hofstraatpoort',zw=2.6,plint=0)
e_=lambda p,t,z:(p[0]-n[0]*t,p[1]-n[1]*t,z); zadel('Hofstraatpoort - dak',e_(PB,-.3,5.35),e_(PA,-.3,5.35),e_(PB,d_+.3,5.35),e_(PA,d_+.3,5.35),e_(PB,d_/2,6.3),e_(PA,d_/2,6.3),'pan',GM)
# ================================================================ oplopend terrein van de achterplaats en het bovenste deel van de Hofstraat [L]
sys.path.insert(0,ROOT+'/scripts/lokaal') if 'sys' in globals() else __import__('sys').path.insert(0,ROOT+'/scripts/lokaal'); import lok as _lk
from scipy.ndimage import gaussian_filter,distance_transform_edt
gx,gy=np.meshgrid(np.arange(42,109.),np.arange(-23,53.)); X_,Y_=_lk.rd(gx,gy); Tk=np.load(ROOT+'/scripts/lokaal/dtm_kh.npy'); ii=((390300-Y_)*2).astype(int); jj=((X_-78480)*2).astype(int); ok=(ii>=0)&(ii<120)&(jj>=0)&(jj<140); tz=np.where(ok,Tk[ii.clip(0,119),jj.clip(0,139)],np.where((X_<78522)&(Y_>390161)&(Y_<390263),_lk.HT(gx,gy),np.nan))-6.4
tz=np.where((tz>3)|(tz<-.5),np.nan,tz); id_=distance_transform_edt(np.isnan(tz),return_distances=False,return_indices=True); tz=gaussian_filter(tz[id_[0],id_[1]],1.3); w_=np.clip((gx-42)/9,0,1); w_=w_*w_*(3-2*w_); tz=.09+(np.maximum(tz,.1)-.09)*w_
TV=Polygon([(42.02,4),(51,4),(69.4,6.2),(69.6,2),(61.85,1.35),(61.85,-5.65),(70.3,-5.65),(73.2,-18.8),(74,-21.5),(86,-18),(108,-14),(108,52),(60,52),(42.02,46)]); per={'keien':[],'gras':[]}
def zt(x,y): i=min(max(y+23,0),74.999); j=min(max(x-42,0),65.999); a,b=int(i),int(j); f,g=i-a,j-b; return (tz[a,b]*(1-f)+tz[a+1,b]*f)*(1-g)+(tz[a,b+1]*(1-f)+tz[a+1,b+1]*f)*g
gr=Polygon([(62.5,29.5),(75.5,33.5),(75.3,39.3),(64.5,37.9),(53,36.7),(52,34.2)]).union(shapely.union_all([Polygon([(88.9, 0.3), (100.0, 2.2), (100.6, -8.1), (89.6, -13.5)]).buffer(0),Polygon([(84.3, 15.4), (88.5, 3.4), (99.5, 5.6), (98.9, 15.3), (89.4, 22.5)]).buffer(0)]))      # gazons [O]
for j in range(42,108):
    for i in range(-23,52):
        c_=sbox(j,i,j+1,i+1).intersection(TV)
        for kl,g_ in(('gras',c_.intersection(gr)),('keien',c_.difference(gr))):
            for p in getattr(g_,'geoms',[g_]):
                if p.geom_type=='Polygon' and p.area>1e-4:
                    for d in shapely.constrained_delaunay_triangles(p).geoms: per[kl].append([(x*1000,y*1000,zt(x,y)*1000+(20 if kl=='gras' else 0)) for x,y in list(shapely.geometry.polygon.orient(d).exterior.coords)[:3]])
for kl,t_ in per.items(): mesh('Achterplaats oplopend - %s'%kl,np.array(t_),'8 Terrein',kl)
print('maaiveld put, lantaarns',[round(float(zt(*q)),2) for q in((56.5,13.6),(60,24),(66,20))])
log('koetshuis')
