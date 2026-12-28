"""Bibliotheek (leeszaal 1978 aan de tuin, met oude noordvleugel, traptoren en terras). Wordt met exec ingelezen door bouw_hof.py, na koetshuis.py (gebruikt golf en vorst).
Assen: s = langs de tuingevel van noord naar zuid, d = van de tuin naar het oosten (m). [L] laser + BAG, [F] foto's WLANL (mennofokke, hansfokke), [O] luchtfoto 2021-24, [A] aangenomen."""
GB='11 Bibliotheek'; bh=lambda s,d:(69.2+.2075*s+.9782*d,-.4-.9782*s+.2075*d); LS,LD=17.0,14.5; ZT=2.9; ZE,HB=9.25,1.2; ZF=13.6; b3=lambda s,d,z:(*bh(s,d),z)
TINT.setdefault('bbak',['bbak0','bbak1','bbak2']); VENSTER=VENSTER+('Bb','Bo'); NMV_X.update(Bb='Venster bibliotheek verdieping',Bo='Vensterdeur bibliotheek'); _venster1=venster
def venster(ty,w,h):
    if ty not in('Bb','Bo'): return _venster1(ty,w,h)
    r_=.13*w*1.0; R=(w*w/4+r_*r_)/(2*r_); top=lambda x,o=0:h-R+math.sqrt((R-o)**2-x*x); seg=lambda o:Polygon([(-w/2+o,o),(w/2-o,o)]+[(x,top(x,o)) for x in np.linspace(w/2-o,-w/2+o,25)])       # segmentboog [F]
    P=seg(0); bin_=seg(62); kr=[sbox(-42,0,42,h)]; hh=h-r_*.3; zz=[]
    if ty=='Bo': zt=h*.615; kr.append(sbox(-w/2,zt-45,w/2,zt+45)); zz=[62+(zt-107)*i/4 for i in(1,2,3)]+[zt+45+(h-62-zt-45)/2]
    else: zz=[62+(h-124)*i/4 for i in(1,2,3)]
    roe=[sbox(e*(w/4+5)-11,0,e*(w/4+5)+11,h) for e in(-1,1)]+[sbox(-w/2,z-11,w/2,z+11) for z in zz]; f=P.difference(bin_).union(shapely.union_all(kr).intersection(P)); g=shapely.union_all(roe).intersection(bin_)
    hoek=sbox(-w/2,0,w/2,h).difference(P); n=round((w+170)/70); boog_=[]; cz=-w*.9
    for i in range(n): x0,x1=[-w/2-60+(w+120)*(i+k)/n for k in(.05,.95)]; q=lambda x,z:(x*(1+(z-h)/(w*1.5)),z); boog_.append(Polygon([q(x0,h+3),q(x1,h+3),q(x1,h+225),q(x0,h+225)]))
    return [('kozijn',pp(f,45,130),'wit'),('roeden',pp(g,70,110),'wit'),('glas',pp(P,95,101),'glas'),('boogvulling',pp(hoek,-9,140),'bbak1'),('strek',comp([pp(b,-13,30) for b in boog_]),'bbak2'),('dorpel',box(-w/2-50,w/2+50,-50,120,-70,0),'hardsteen')]
def pvl(q):                                      # punten (m) -> assen en veelhoek in het vlak
    p=[V(*mm(x)) for x in q]; n=V(0,0,0)
    for i in range(1,len(p)-1): n=n+(p[i]-p[0]).cross(p[i+1]-p[0])
    n.normalize(); n=n if n.z>0 else n*-1; u=V(0,0,1).cross(n); u.normalize(); v=n.cross(u); return (p[0],u,v,n),Polygon([((x-p[0]).dot(u),(x-p[0]).dot(v)) for x in p]).buffer(0)
def lichaam(vl): sh=Part.Shell([Part.Face(Part.makePolygon([V(*[c*1000 for c in p]) for p in q+q[:1]])) for q in vl]); so=Part.makeSolid(sh); return so if so.Volume>0 else so.reversed()
# ---------------------------------------------------------------- leeszaal
G1=GB+'/Leeszaal'; massa('Bibliotheek',[bh(0,0),bh(LS,0),bh(LS,LD),bh(0,LD)],9.3,G1)
us=[1.51,4.43,7.13,9.87,12.57,15.49]; rij=lambda u,o=1:[(x,7.0,1.2,1.2,'Bb') for x in u]+([(x,3.12,1.2,2.5,'Bo') for x in u] if o else [])      # [F]
MW=gevel('Bibliotheek tuingevel',bh(0,0),bh(LS,0),9.3,rij(us),G1,'Bibliotheek',zw=0,spek=False,plint=0)
MO=gevel('Bibliotheek oostgevel',bh(LS,LD),bh(0,LD),9.3,rij(us),G1,'Bibliotheek',zw=0,spek=False,plint=0)      # [A] zelfde indeling
MZ=gevel('Bibliotheek zuidgevel',bh(LS,0),bh(LS,LD),9.3,rij([2.2,5.6,8.9,12.3]),G1,'Bibliotheek',zw=0,spek=False,plint=0)      # [A]
MN_=gevel('Bibliotheek noordgevel',bh(0,LD),bh(0,0),9.3,rij([LD-2.0,LD-4.3]),G1,'Bibliotheek',zw=0,spek=False,plint=0)      # [A]
hk=[]
def strook(M,u,e,z0,vast=.26,tand=.17):          # hoekketting: vaste strook met om en om een tand naar kant e [F]
    a,b=sorted((u*1000,(u+e*vast)*1000)); hk.append(_tr(box(a,b,-24,20,z0*1000,9.0*1000),M)); z=z0*1000+80; k=0
    while z<8750:
        if k%2: a,b=sorted(((u+e*vast)*1000,(u+e*(vast+tand))*1000)); hk.append(_tr(box(a,b,-24,20,z,z+300),M))
        z+=300; k+=1
for M,L,z0 in((MW,LS,ZT),(MO,LS,1.),(MZ,LD,1.),(MN_,LD,1.)):
    strook(M,-.024,1,z0) if M is not MN_ else None; strook(M,L+.024,-1,z0)
    if L==LS: strook(M,3.06,-1,z0,.28); strook(M,L-3.06,1,z0,.28)
    hk.append(_tr(box(0,L*1000,-22,20,8820,8960),M))
zet('Bibliotheek - hoekkettingen en band',comp(hk),G1,'steen0'); zet('Bibliotheek - plint',comp([_tr(box(-30,L*1000+30,-35,20,0,2550),M) for M,L in((MO,LS),(MZ,LD))]+[_tr(box(LD*1000-6500,LD*1000+30,-35,20,0,2550),MN_)]),G1,'hardsteen')
# kroonlijst met goot; de hoekvakken springen iets naar voren [F]
kl_=lambda o:[(20,9000),(-60,9000),(-60,9070),(-150,9100),(-300,9150),(-420,9190),(-420,9230),(-470,9260),(-470,9400),(-420,9400),(-400,9280),(20,9280)]
kr=[]
for M,L in((MW,LS),(MO,LS),(MZ,LD),(MN_,LD)):
    kr.append(_tr(profiel(kl_(0),-440,L*1000+440),M))
    if L==LS: kr+=[_tr(profiel([(y-45,z) for y,z in kl_(0)],a,b),M) for a,b in((-485,3150),(L*1000-3150,L*1000+485))]
zet('Bibliotheek - kroonlijst',comp(kr),G1,'wit')
# dak: vier schilden in lei rond een plat dak [L]
i_=(ZF-ZE)/HB; e0=-.05; ze=ZE+HB*e0; g_=[(e0,e0),(LS-e0,e0),(LS-e0,LD-e0),(e0,LD-e0)]; t_=[(i_,i_),(LS-i_,i_),(LS-i_,LD-i_),(i_,LD-i_)]; ond=[b3(*p,ze) for p in g_]; bov=[b3(*p,ZF) for p in t_]; D1=GB+'/Dak leeszaal'
zet('Bibliotheek - kap',lichaam([ond[::-1],bov]+[[ond[i],ond[(i+1)%4],bov[(i+1)%4],bov[i]] for i in range(4)]),D1,'leidonker')
# noordvleugel: nok 12,9 m, helling 1,6 [L]
DW,DO=7.5,14.45; DM=(DW+DO)/2; ZNb,HN=12.9,1.6; SN=-18.7; zB=lambda d:ZNb-HN*abs(d-DM); sA=lambda z:(z-ZE)/HB; dA=DM-(ZNb-ZE)/HN; dB=DM+(ZNb-ZE)/HN; sK=sA(ZNb)
for i in range(3): dakvlak([ond[i],ond[(i+1)%4],bov[(i+1)%4],bov[i]],'lei',D1)
dakvlak([ond[3],b3(e0,dB,ze),b3(sK,DM,ZNb),b3(e0,dA,ze),ond[0],bov[0],bov[3]],'lei',D1)
zet('Bibliotheek - plat dak',prisma([mm(p[:2]) for p in bov],ZF*1000,ZF*1000+25),D1,'leidonker'); rol=[buis(tuple(c*1000 for c in bov[i]),tuple(c*1000 for c in bov[(i+1)%4]),75) for i in range(4)]+[buis(tuple(c*1000 for c in ond[i]),tuple(c*1000 for c in bov[i]),55) for i in range(4)]; zet('Bibliotheek - loden randen',comp(rol),D1,'lood')
pir=draai([(150,0),(150,120),(70,170),(60,380),(110,430),(150,520),(120,640),(40,720),(20,860)]); reeks('Bibliotheek - dakpiron',pir,[V_ for V_ in [schuif(*[c*1000 for c in p]) for p in bov]],D1,'lood')
dv=[(5.,5.6,.22,.5),(10.6,6.1,.28,.6),(7.,8.8,.16,.4),(11.4,5.3,.12,.5)]; zet('Bibliotheek - dakdoorvoeren',comp([Part.makeCylinder(r*1000,h*1000,V(*mm(b3(s,d,ZF)))) for s,d,r,h in dv]),D1,'lood'); m_=vlak(bh(7.,9.),bh(8.2,9.))[0]; zet('Bibliotheek - dakluik',_tr(box(0,1200,-900,0,ZF*1000,ZF*1000+180),m_),D1,'zink')
# dakkapellen: houten front met getoogde lijst, loden boogdakje [F]
w,z0,z1=.66,9.98,11.18; bg=lambda b,z,r:[(x*1000,(z+r*(1-(x/b)**2))*1000) for x in np.linspace(b,-b,21)]; dak=lambda y:(ZE+HB*y)*1000-25; wg=Part.Face(Part.makePolygon([V(-2e3,y*1000,z) for y,z in((-.5,8000),(4.,8000),(4.,dak(4.)),(-.5,dak(-.5)),(-.5,8000))])).extrude(V(4e3,0,0))
fr=Polygon([(-w*1000,z0*1000),(w*1000,z0*1000)]+bg(w,z1,.17)); op=Polygon([(-430,z0*1000+130),(430,z0*1000+130)]+[(x*1000,(z1-.17+.14*(1-(x/.43)**2))*1000) for x in np.linspace(.43,-.43,17)]); MD=[M*schuif(u*1000,0,0) for M,l in((MW,us[1:5]),(MO,us[1:5]),(MZ,(5.6,8.8)),(MN_,(LD-3.4,))) for u in l]; GD=GB+'/Dakkapellen'
ra=pp(op,640,690).cut(pp(op.buffer(-55),600,720)).fuse([box(x-10,x+10,650,680,z0*1000+130,z1*1000-40) for x in(-190,0,190)]+[box(-420,420,650,680,z-10,z+10) for z in(10350,10610,10860)])
li=Polygon([(-w*1000-90,z1*1000-10)]+[(x,z) for x,z in bg(w+.09,z1+.0,.2)][::-1]+[(w*1000+90,z1*1000-10)]).difference(Polygon([(-w*1000-95,z1*1000-120)]+[(x,z-90) for x,z in bg(w+.095,z1,.19)][::-1]+[(w*1000+95,z1*1000-120)])).buffer(0)
reeks('Bibliotheek dakkapel - front',pp(fr.difference(op),580,760).fuse([box(-w*1000-60,w*1000+60,540,700,z0*1000-60,z0*1000)]),MD,GD,'wit'); reeks('Bibliotheek dakkapel - lijst',pp(li,500,640),MD,GD,'wit'); reeks('Bibliotheek dakkapel - raam',ra,MD,GD,'wit'); reeks('Bibliotheek dakkapel - glas',pp(op,682,688),MD,GD,'glas')
reeks('Bibliotheek dakkapel - lood',pp(Polygon([(-w*1000+20,9400),(w*1000-20,9400)]+[(x,z+12) for x,z in bg(w+.03,z1,.17)]),700,2700).cut(wg),MD,GD,'lood')
# ---------------------------------------------------------------- noordvleugel
G2=GB+'/Noordvleugel'; ZBb=zB(DW); massa('Noordvleugel',[bh(SN+.05,DW),bh(0,DW),bh(0,DO),bh(SN+.05,DO)],ZBb,G2); D2=GB+'/Dak noordvleugel'
MB=gevel('Noordvleugel oost',bh(0,DO),bh(SN,DO),ZBb,[(u,2.5,1.35,2.3,'K') for u in(2.4,6.2,9.6,13.,16.4)],G2,'Noordvleugel',zw=2.2,anker=[(4.3,6.3),(7.9,6.3),(11.3,6.3),(14.7,6.3)])      # [A]
MV=gevel('Noordvleugel west',bh(SN,DW),bh(0,DW),ZBb,[(3.2,2.5,1.35,2.2,'K'),(8.4,1.25,1.2,2.4,'A'),(12.2,2.5,1.35,2.2,'K')],G2,'Noordvleugel',zw=2.2)      # [A]
u0=(DO-DW)/2; vrijgevel('Noordvleugel topgevel',bh(SN,DO),bh(SN,DW),u0,ZBb-.1,.4,14.0,9,G2,[(0,0),(2*u0,0),(2*u0,ZBb),(u0,ZNb),(0,ZBb)],[(u0,8.6,1.35,1.6,'K'),(1.7,2.6,1.3,2.2,'K'),(5.3,2.6,1.3,2.2,'K')],d=.5,zw=2.2,doel='Noordvleugel')      # [O] venster in de top
o_=.18; s0=SN+.5; ew,eo=b3,b3; W1=[b3(s0,DW-o_,zB(DW-o_)),b3(0,DW-o_,zB(DW-o_)),b3(0,dA,ZE),b3(sK,DM,ZNb),b3(s0,DM,ZNb)]; O1=[b3(s0,DO+o_,zB(DO+o_)),b3(0,DO+o_,zB(DO+o_)),b3(0,dB,ZE),b3(sK,DM,ZNb),b3(s0,DM,ZNb)]
n1=lambda s:[b3(s,DW-o_,zB(DW-o_)),b3(s,DO+o_,zB(DO+o_)),b3(s,DM,ZNb)]; a1,a2=n1(s0),n1(sK); zet('Noordvleugel - kap',lichaam([a1,a2[::-1],[a1[0],a2[0],a2[1],a1[1]],[a1[1],a2[1],a2[2],a1[2]],[a1[2],a2[2],a2[0],a1[0]]]).cut(prisma([mm(bh(.02,DW-1)),mm(bh(5,DW-1)),mm(bh(5,DO+1)),mm(bh(.02,DO+1))],0,ZE*1000)),D2,'pan')
as_,P=pvl(W1); golf(as_,P,D2); as_,P=pvl(O1); KU=[2.3+0,7.5,12.7]; KB=[16.6,11.4,6.2]                    # drie pannenkapellen op het oostschild [O]
golf(as_,P,D2); zet('Noordvleugel - vorsten',comp(vorst(b3(s0,DM,ZNb+.02),b3(sK,DM,ZNb+.02))),D2,'pan1')
for M,L in((MB,-SN),(MV,-SN)): zet('Noordvleugel - goot %s'%('oost' if M is MB else 'west'),_tr(comp([profiel([(-330,ZBb*1000-60),(-330,ZBb*1000-180),(-20,ZBb*1000-180),(-20,ZBb*1000-165),(-315,ZBb*1000-165),(-315,ZBb*1000-60)],20 if M is MB else 0,L*1000-(0 if M is MB else 2600))]+[buis((u*1000,-90,1200),(u*1000,-90,ZBb*1000-170),45) for u in((.7,L-.8) if M is MB else (1.,))]),M),D2,'zink')
y1,y2=1.15,2.75; za=zB(DO-y1)*1000; zb=zB(DO-y2)*1000; ka=Part.Face(Part.makePolygon([V(-560,y*1000,z) for y,z in((y1,za-60),(y1,za+930),(y2+.35,zb+90),(y2+.35,zb-60),(y1,za-60))])).extrude(V(1120,0,0)); kd=Part.Face(Part.makePolygon([V(-680,y*1000,z) for y,z in((y1-.18,za+890),(y1-.18,za+960),(y2+.6,zb+zb*0+330),(y2+.6,zb+200),(y1-.18,za+890))])).extrude(V(1360,0,0)); MK=[MB*schuif(u*1000,0,0) for u in KB]
reeks('Noordvleugel kapel - romp',ka.cut(box(-450,450,y1*1000-50,y1*1000+60,za+130,za+830)),MK,D2,'wit'); reeks('Noordvleugel kapel - raam',comp([box(-450,450,y1*1000+10,y1*1000+50,za+130,za+830).cut([box(a,b,0,9e3,za+190,za+770) for a,b in((-400,-25),(25,400))])]),MK,D2,'wit'); reeks('Noordvleugel kapel - glas',box(-450,450,y1*1000+40,y1*1000+46,za+130,za+830),MK,D2,'glas'); reeks('Noordvleugel kapel - pannendak',kd,MK,D2,'pan')
# ronde traptoren in de hoek [O][L]
tc=V(*mm(bh(-1.3,DW))); G3=GB+'/Traptoren'; zet('Traptoren - romp',Part.makeCylinder(1300,6650,tc),G3,'bakvoeg'); N_=24
for i in range(N_):
    a,b=[2*math.pi*k/N_ for k in(i,i+1)]; A_=(tc.x/1000+1.3*math.cos(a),tc.y/1000+1.3*math.sin(a)); B_=(tc.x/1000+1.3*math.cos(b),tc.y/1000+1.3*math.sin(b)); c_=((A_[0]+B_[0])/2-69.2)*.9782+((A_[1]+B_[1])/2+.4)*.2075
    if c_<DW+.1: gevel('Traptoren %d'%i,A_,B_,6.65,[],G3,'Traptoren',zw=2.2,plint=0); as_,P=pvl([(*[tc[k]/1000+1.42*f_(a) for k,f_ in((0,math.cos),(1,math.sin))],6.6),(*[tc[k]/1000+1.42*f_(b) for k,f_ in((0,math.cos),(1,math.sin))],6.6),(tc.x/1000,tc.y/1000,8.6)]); golf(as_,P,G3)
zet('Traptoren - kegeldak',Part.makeCone(1420,0,2000,tc+V(0,0,6590)),G3,'pan')
# afdak in de binnenplaats, tegen de muur van het bijgebouw [L]
af=[b3(-17.6,1.45,5.1),b3(-11.2,1.45,5.1),b3(-11.2,3.7,3.5),b3(-17.6,3.7,3.5)]; as_,P=pvl(af); golf(as_,P,GB+'/Binnenplaats'); zet('Afdak - dakplaat',lichaam([af,[(x,y,z-.09) for x,y,z in af][::-1]]+[[af[i],af[(i+1)%4],(*af[(i+1)%4][:2],af[(i+1)%4][2]-.09),(*af[i][:2],af[i][2]-.09)] for i in range(4)]),GB+'/Binnenplaats','hout')
zet('Afdak - stijlen',comp([box(-70,70,-70,70,1000,3420).translated(V(*mm((*bh(s,3.6),0)))) for s in(-17.4,-15.4,-13.4,-11.4)]),GB+'/Binnenplaats','hout')
massa('Binnenplaatsmuur',[bh(-17.9,1.0),bh(-10.9,1.0),bh(-10.9,1.4),bh(-17.9,1.4)],5.35,GB+'/Binnenplaats'); gevel('Binnenplaatsmuur',bh(-10.9,1.4),bh(-17.9,1.4),5.35,[],GB+'/Binnenplaats',zw=1.6,plint=0)
# ---------------------------------------------------------------- terras met balustrade, nis en trap [F][L]
GT=GB+'/Terras'; bo_=lambda cx,cy,r,a,b:[(cx+r*math.cos(math.radians(t)),cy+r*math.sin(math.radians(t))) for t in np.linspace(a,b,7)]
P0,P1=(61.8,-5.7),(61.9,-10.25); b1=bo_(62.05,-11.5,1.25,90,0); b2=bo_(62.05,-15.75,1.25,0,-90); P5=(62.15,-21.5); lijn=[P0,P1]+b1+b2+[P5]
def recht(A,B): return vlak(A,B)
rand=lijn+[(72.9,-18.9),bh(LS,.0),bh(5.3,.0)]; body=prisma([mm(p) for p in rand],0,ZT*1000-60); MNi,LN,_=vlak(b1[-1],b2[0]); nis=pr(BG(1150,2450,1050,250),-60,820); nis.translate(V(LN/2,0,0)); zet('Terras - kern',body.cut(_tr(nis,MNi)),GT,'bakvoeg'); zet('Terras - vloer',prisma([mm(p) for p in rand],ZT*1000-60,ZT*1000),GT,'bestrating')
nP=shapely.affinity.translate(Polygon([(p.x,p.z) for p in BG(1150,2450,1050,250).discretize(60)]),LN/2,0); hs=[]; bs=[]; vz=[]
nr=BG(1300,2600,1150,250); ns=pr(nr,-60,60).cut(pr(BG(1150,2450,1050,250),-200,200)); ns.translate(V(LN/2,0,0)); hs.append(_tr(ns.common(box(0,1e4,-200,200,0,4e3)),MNi))
bal=draai([(60,0),(70,40),(45,120),(95,280),(50,520),(45,600),(70,690)])
def leuning(A,B,muur=True,z=ZT,pijl=(1,1)):
    """wandvak met hardstenen lijst, balusters en dekstuk; A links, B rechts gezien vanaf de tuin"""
    M,L,_=vlak(A,B); hs.extend([_tr(box(-5,L+5,-110,320,z*1000-60,z*1000+110),M),_tr(box(-5,L+5,-50,250,z*1000+800,z*1000+930),M)]); a,b=[250 if k else 0 for k in pijl]; n=max(1,round((L-a-b)/330)); bs.extend([M*schuif(a+(L-a-b)*(i+.5)/n,100,z*1000+110) for i in range(n)])
    if muur: bekleed(assen(M),sbox(0,0,L,z*1000-60).difference(nP) if muur=='nis' else sbox(0,0,L,z*1000-60),rijen(0,False),GT)
    return M,L
def pijler(p,A,B,z0=0.,z=ZT):                    # geblokte pijler met vaas
    M,_,_n=vlak(A,B); M=M.copy() if hasattr(M,'copy') else M; q=V(p[0]*1000,p[1]*1000,0); R_=App.Matrix(M); R_.A14,R_.A24,R_.A34=q.x,q.y,0; hs.append(_tr(comp([box(-245,245,-95,250,z0*1000+i*250+8,min(z0*1000+(i+1)*250-8,z*1000-60)) for i in range(int(math.ceil((z*1000-60-z0*1000)/250)))]+[box(-225,225,-80,240,z0*1000,z*1000-60),box(-280,280,-135,320,z*1000-60,z*1000+110),box(-240,240,-90,270,z*1000+110,z*1000+800),box(-290,290,-140,320,z*1000+800,z*1000+930)]),R_)); vz.append(R_*schuif(0,90,z*1000+930))
leuning(P0,P1)
for q in(b1,b2):
    for A,B in zip(q,q[1:]): leuning(A,B,pijl=(0,0))
leuning(b1[-1],b2[0],'nis'); leuning(b2[-1],P5)
for p,A,B in((P0,P0,P1),(P1,P0,P1),(b1[-1],b1[-1],b2[0]),(b2[0],b1[-1],b2[0]),(b2[-1],b2[-1],P5),(P5,b2[-1],P5)): pijler(p,A,B)
# schelpfontein in de nis [F]
sch=[Part.makeCylinder(900,350,V(LN/2,-150,0)).cut(Part.makeCylinder(780,400,V(LN/2,-150,120))),Part.makeCone(260,170,500,V(LN/2,330,300)),Part.makeCone(170,620,330,V(LN/2,330,800)),*[pp(Polygon([(LN/2+x_*rr*(1+.07*abs(math.cos(7*t)))*math.cos(t),zc+rr*(1+.07*abs(math.cos(7*t)))*math.sin(t)) for t in np.linspace(0,2*math.pi,120)]).buffer(0),y_-dk/2,y_+dk/2) for x_,rr,zc,y_,dk in((1.15,400,1560,640,150),(1.0,310,1560,560,60),(.95,250,2030,640,130),(.9,180,2030,570,50),(.6,130,2330,640,100))],*[buis((LN/2+90*math.cos(t),520,1560+90*math.sin(t)),(LN/2+400*math.cos(t),555,1560+350*math.sin(t)),20) for t in np.linspace(.15,math.pi-.15,9)]]; zet('Terras - schelpfontein',_tr(comp(sch),MNi),GT,'steen1')
ov=pp(Polygon([(280*math.cos(t),390*math.sin(t)) for t in np.linspace(0,2*math.pi,49)]),-40,10); reeks('Terras - ovaal medaillon',ov,[vlak(A,B)[0]*schuif(vlak(A,B)[1]/2,0,1450) for A,B in((P0,P1),(b2[-1],P5))],GT,'rbakmuur')
reeks('Terras - bank',comp([box(-1300,1300,-420,-60,400,480)]+[box(x-60,x+60,-380,-80,0,400) for x in(-1000,0,1000)]),[vlak(A,B)[0]*schuif(vlak(A,B)[1]/2,0,0) for A,B in((P0,P1),(b2[-1],P5))],GT,'hardsteen')
# trap van 1,2 m naar het terras en treden naar de tuin
xt0,xt1=61.85,64.75; nt=10; zl=1.2; yt=-5.7; tr=[box(xt0*1000,xt1*1000,(yt+i*.3)*1000,(yt+(i+1)*.3)*1000,0,(ZT-(i+1)*(ZT-zl)/nt)*1000) for i in range(nt)]; zet('Terras - trap',comp(tr),GT,'hardsteen')
yb=yt+nt*.3; sl_=lambda x,b,z0,z1:Part.Face(Part.makePolygon([V(x*1000,y*1000,z*1000) for y,z in((yt,ZT+z0),(yb,zl+z0),(yb,zl+z1),(yt,ZT+z1),(yt,ZT+z0))])).extrude(V(b*1000,0,0))
for x in(xt0-.05,xt1): hs+=[sl_(x,.3,-.05,.12),sl_(x,.28,.8,.93)]; bs+=[schuif((x+.14)*1000,(yt+.3+i*.3)*1000,(ZT-(.3+i*.3)*(ZT-zl)/(nt*.3)+.12)*1000) for i in range(9)]
wv=Part.Face(Part.makePolygon([V(xt0*1000-10,y*1000,z*1000) for y,z in((yt,0),(yb,0),(yb,zl-.05),(yt,ZT-.05),(yt,0))])).extrude(V(60,0,0)); zet('Terras - trapwang',wv,GT,'bakvoeg'); M,L,_=vlak((xt0-.01,yb),(xt0-.01,yt)); bekleed(assen(M),Polygon([(0,0),(L,0),(L,ZT*1000-60),(0,zl*1000-60)]),rijen(0,False),GT)
A,B=(xt0,-1.15),(xt0,yb); leuning(A,B,z=zl); pijler(A,A,B,0,zl); pijler(B,A,B,0,zl)
nk=8; zet('Terras - treden naar de tuin',comp([box((xt0-(i+1)*.3)*1000,(xt0-i*.3+.0)*1000,-900,1250,0,(zl-(i+1)*zl/nk)*1000) for i in range(nk-1)]+[box(xt0*1000,xt0*1000+250,-1150,1350,0,zl*1000)]),GT,'hardsteen')
leuning((xt1+.25,-5.45),bh(5.05,.0),False)       # noordrand van het terras
C_=lambda A,B:vlak(A,B); zet('Terras - hardsteen',comp(hs),GT,'hardsteen'); reeks('Terras - baluster',bal,bs,GT,'hardsteen'); reeks('Terras - tuinvaas',draai([(150,0),(90,120),(260,330),(290,520),(200,560),(60,700)]),vz,GT,'hardsteen')
for k_ in [k for k in BUF if k[0]==G1 and k[1].startswith('kbak')]: BUF.setdefault((G1,'b'+k_[1][1:]),[]).extend(BUF.pop(k_))      # bruinrode baksteen van de leeszaal
log('bibliotheek')
