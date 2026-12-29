from art import *
import sys,random,subprocess,time,multiprocessing as mp
names={k:v['name'] for k,v in p.items()}
names.update({k:v['display_name'] for k,v in p.items() if 'display_name' in v})
def clip(v):return max(0,min(1,v))
def sm(v):
 v=clip(v);return v*v*(3-2*v)
def ease(v):
 # smooth acceleration, near-constant cruising speed
 t=clip(v);b=.174
 return (t*t/(2*b) if t<b else 1-b-(1-t)**2/(2*b) if t>1-b else t-b/2)/(1-b)
def getxy(s,key):return pointpos(s,key)
def day(l):
 if not l['date']:return 'MAR 27–29'
 d=datetime.date.fromisoformat(l['date'])
 a=d.strftime('%b').upper()+' '+str(d.day)
 if 'arrival_date' in l:
  b=datetime.date.fromisoformat(l['arrival_date'])
  a+=('–' if d.month==b.month else ' – '+b.strftime('%b').upper()+' ')+str(b.day)
 return a
def details(l):
 mod=l['mode'];k=l['id'];sv=l['service'] or ''
 if mod=='plane':return {'Iberia':'Iberia','American':'American Airlines','Delta-marketed':'Aeroméxico','Delta':'Delta','Frontier':'Frontier','WestJet':'WestJet','Aeromexico':'Aeroméxico','Virgin':'Virgin Atlantic','Air':'Air France'}.get(sv.split()[0],sv),'FLIGHT'
 if mod=='train':
  if k=='europe-14':return 'East Coast Main Line','RAIL'
  if 'SEPTA' in sv:return 'SEPTA Airport Line','RAIL'
  if 'Amtrak' in sv:return 'Amtrak Keystone','RAIL'
  return sv.split()[0] if 'Renfe' not in sv else 'Renfe Avlo','HIGH-SPEED RAIL'
 if mod=='cruise_ship':return 'Disney Wonder','CRUISE'
 if mod=='taxi':return 'Antigua Guatemala','TAXI'
 if mod=='bus' and k.startswith('alaska'):return 'Klondike Highway','BUS'
 if mod=='atv':return 'Volcanic trails','ATV'
 if mod=='minibus':return 'Timberbush Tours','MINIBUS'
 if mod=='unknown':return 'By road','TRANSFER'
 if mod=='bus':return 'Airport bus','BUS'
 if k.startswith('mexico-0') and k[-1] in '34':return 'Pyramids tour','CAR'
 if k.startswith('pennsylvania'):return ('Hotel Anthracite' if k.endswith('05') else 'Pennsylvania'),'CAR'
 if k=='alaska-10':return 'Pacific Northwest','CAR'
 return 'Los Cabos','CAR'
def route(c,pts,active=True,width=8.4):
 if len(pts)<2:return
 c.save()
 c.set_line_cap(cairo.LINE_CAP_ROUND);c.set_line_join(cairo.LINE_JOIN_ROUND)
 if active:
  line(c,pts,'#fff1c9',width+5,.96)
  line(c,pts,'#b93623',width,.32)
  c.set_dash([16,10])
  line(c,pts,'#a32016',width,1)
 else:
  line(c,pts,ivory,8,.65);c.set_dash([10,8]);line(c,pts,'#8c311f',5,.8)
 c.restore()
def pin(c,x,y,col,now=False):
 circle(c,x+1,y+3,13,'#391c14',a=.31)
 circle(c,x,y,12,ivory,ink,2)
 circle(c,x,y,7,col)
 if now:circle(c,x,y,19,None,col,2)
def preparepath(s,l):
 pts=np.array(scaledpath(s,l));ds=np.linalg.norm(np.diff(pts,axis=0),axis=1)
 dl=np.r_[0,ds.cumsum()]
 return pts,dl
def between(vals,q):
 pts,dl=vals
 d=clip(q)*dl[-1];j=min(len(dl)-2,max(0,np.searchsorted(dl,d,side='right')-1))
 return j,pts[j]+(pts[j+1]-pts[j])*(d-dl[j])/max(.00001,dl[j+1]-dl[j])
def cart(c,vals,q,mode,alpha,i,idx):
 j,(x,y)=between(vals,q)
 a,b=between(vals,max(0,q-.03))[1],between(vals,min(1,q+.03))[1]
 ux,uy=b-a
 rot=m.atan2(uy,ux)
 icon,shadow=vehicle(mode)
 c.save();c.translate(x,y)
 if mode=='plane':
  c.rotate(rot)
  for dy in [-18,18]:
   line(c,[(-49,dy),(-91,dy)],ivory,2,.65*alpha)
 elif mode!='plane':
  if mode in ['cruise_ship','atv','bus','minibus','unknown','train','car','taxi']:
   dir0=vals[0][-1,0]-vals[0][0,0]
   if mode=='atv':dir0=1 if q<.49 else -1
   if dir0<0:c.scale(-1,1)
  if mode=='cruise_ship':c.rotate(.047*m.sin(q*m.pi*6))
  elif mode=='train':c.rotate(.055*m.sin(q*10))
  else:c.translate(0,1.4*m.sin(q*39))
  for side in [-12,-3,6]:line(c,[(-57,side),(-73-abs(side)*.8,side)],ivory,3,.84*alpha)
 zoom=.262 if mode=='plane' else .305 if mode=='cruise_ship' else .291
 if vals[1][-1]<120:zoom*=.79
 elif vals[1][-1]>270:zoom*=1.13
 if mode=='plane':
  img(c,shadow,6*m.cos(rot)+12*m.sin(rot),-6*m.sin(rot)+12*m.cos(rot),alpha,zoom,True)
 else:img(c,shadow,4,8,alpha,zoom,True)
 img(c,icon,0,0,alpha,zoom,True);c.restore()
def cartouche(c,x,y,w,h,cut,base=ink):
 def frame(d=0,shift=0):
  a=x+d;b=y+d+shift;r=x+w-d;t=y+h-d+shift;q=cut-d*.42
  return [(a+q,b),(r-q,b),(r,b+q),(r,t-q),(r-q,t),(a+q,t),(a,t-q),(a,b+q)]
 poly(c,frame(-3,10),'#271308',alpha=.4)
 poly(c,frame(),base,ivory,4)
 line(c,frame(9),gold,1.7,1,True)
 line(c,frame(15),gold,.95,.75,True)

# Artistic lettering follows geographical coordinates. Engraved water labels
# and broad regional labels are deliberately quieter than the itinerary.
regions={
 'dc':[('Tennessee',-86.13,35.96),('Virginia',-78.93,37.01),('Carolinas',-80.0,34.99)],
 'fl':[('Alabama',-86.56,31.97),('Georgia',-82.16,32.38),('Gulf of Mexico',-85.06,28.95,1)],
 'jfk':[('Kentucky',-84.39,37.7),('Atlantic Ocean',-74.81,34.32,1)],
 'mad':[('North Atlantic',-38.3,32.7,1),('Canada',-61.7,58.2),('Africa',-7,24)],
 'sp':[('Spain',-3.0,39.84),('Mediterranean Sea',.13,37.65,1),('France',1,43.08)],
 'clt':[('North Atlantic',-41,30,1),('Canada',-67,57.1),('Africa',-5,24)],
 'atl':[('South Carolina',-81.8,34.),('Georgia',-83.63,34.83)],
 'ewr':[('Ohio',-82.45,40.08),('Atlantic Ocean',-75.0,34.18,1),('Virginia',-77.03,37.7)],
 'pa':[('Pennsylvania',-75.83,41.08),('New Jersey',-74.7,40.96)],
 'mx':[('Gulf of Mexico',-92.6,25.6,1),('Cuba',-78.2,22.05)],
 'teo':[('Valley of Mexico',-99.091,19.61),('Texcoco',-98.866,19.49)],
 'sjd':[('Mexico',-103.4,23.86),('Pacific Ocean',-107.17,17.64,1)],
 'cabo':[('Baja California Sur',-109.9,23.045),('Pacific Ocean',-110.0,22.95,1)],
 'mx2':[('Texas',-99.19,31.18),('Mexico',-103.47,23),('Gulf of Mexico',-91.5,24.84,1)],
 'edi':[('North Atlantic',-28,32.8,1),('Canada',-71.4,55.04)],
 'sky':[('Scotland',-3.22,56.87),('Inner Hebrides',-6.12,56.5,1)],
 'eng':[('North Sea',2.2,54.4,1),('England',-2.17,52.87),('France',-1.89,48.23)],
 'cdg':[('North Atlantic',-38,32,1),('Canada',-70,56)],
 'gua':[('Gulf of Mexico',-90.79,25.7,1),('Caribbean Sea',-78.44,16.1,1)],
 'ant':[('Guatemala',-90.58,14.49),('Volcán de Agua',-90.76,14.48,1)],
 'atv':[('Guatemala',-90.60,14.422)],
 'yvr':[('United States',-101.61,36.2),('Canada',-103.42,52.1)],
 'coast':[('British Columbia',-122,53.85),('Pacific Ocean',-134.18,51.24,1)],
 'skg':[('Gulf of Alaska',-136.18,57.96,1),('Alaska',-133.78,58.82)],
 'yuk':[('British Columbia',-134.76,59.63),('Alaska',-135.42,59.535)],
 'icy':[('Gulf of Alaska',-137.9,56.18,1),('British Columbia',-130.43,57.59)],
 'passage':[('Pacific Ocean',-131.48,50.58,1),('British Columbia',-123.92,53.6)],
 'sea':[('Vancouver Island',-124.07,48.71),('Washington',-121.46,48.0)],
 'delta':[('United States',-103,35.53),('Canada',-102.4,52.18)],
 'phl':[('Ohio',-82.11,39.18),('Atlantic Ocean',-75.7,34.69,1)],
 'rail':[('New Jersey',-74.39,40.17),('Pennsylvania',-75.55,40.55)]
}
for source,targets in [('fl',['spring','fl2','fl3','turkey','xmas']),('ewr',['pa2']),('gua',['gua2']),('ant',['ant2']),('phl',['phl2'])]:
 for target in targets:regions[target]=regions[source]
def basemap(s):
 sf=cairo.ImageSurface.create_from_png(bgname(s));c=cairo.Context(sf);c.translate(100,100)
 for text,lon,lat,*flags in regions.get(s['key'],[]):
  x,y=pos(s,lon,lat);water=bool(flags)
  if 162< x <919 and 515<y<1170:
   typeat(c,x,y,text if water else text.upper(),'sea' if water else 'geo',39 if water else 32,'#173b44' if water else '#543922',2 if water else 4,alpha=.71 if water else .57,angle=-.07 if water else 0,maxw=min(370,2*min(x-60,1020-x)))
 return sf

@lru_cache(None)
def chapter(n):
 sf,c=newsf(W,470)
 # Compass with a ruled margin above the chapter number.
 img(c,compass(),cx,157,1,.79,True)
 for sign in [-1,1]:
  x=cx+sign*106
  line(c,[(x,157),(cx+sign*293,157)],ink,2,.88)
  line(c,[(x,163),(cx+sign*263,163)],ivory,2,.95)
  star(c,cx+sign*307,157,9,ruby)
 typeat(c,cx,292,'JOURNEY  %02d  /  12'%n,'cap',33,ink,5,3,milk)
 typeat(c,cx,389,titles[n-1],'title',91,ink,sw=5,stroke=milk,maxw=836)
 return sf
def arrow(c,x,y):
 line(c,[(x-32,y),(x+22,y)],gold,6)
 poly(c,[(x+10,y-15),(x+35,y),(x+10,y+15),(x+15,y)],gold)
@lru_cache(70)
def ticket(idx):
 l=L[idx];sf,c=newsf(W,410)
 op,kind=details(l)
 a=l['film']['origin_label'];b=l['film']['destination_label']
 if idx in ('nyc-02','nyc-05'):
  a=a.replace('Philadelphia Airport','PHL Airport');b=b.replace('Philadelphia Airport','PHL Airport')
 if idx in ['alaska-05','alaska-06']:
  a=a.replace('Suspension Bridge','Suspension Bridge');b=b.replace('Suspension Bridge','Suspension Bridge')
 if idx=='guatemala-05':a='Pacaya';b='ATV circuit'
 if idx in ['guatemala-04','guatemala-06']:
  a=a.replace('San Vicente Pacaya','San Vicente');b=b.replace('San Vicente Pacaya','San Vicente')
 if kind=='HIGH-SPEED RAIL':kind='RAIL'
 cartouche(c,63,68,888,234,36)
 # raised date tab
 label=day(l)+'  ·  2026'
 tw=txt(label,'date',48,milk,2).get_width()
 half=max(186,tw/2+45)
 a1=cx-half;b1=cx+half
 poly(c,[(a1+18,19),(b1-18,19),(b1,37),(b1,92),(b1-18,110),(a1+18,110),(a1,92),(a1,37)],ruby,milk,3)
 line(c,[(a1+21,27),(b1-21,27),(b1-8,40),(b1-8,89),(b1-21,102),(a1+21,102),(a1+8,89),(a1+8,40)],gold,1.4,1,True)
 typeat(c,cx,65,label,'date',48,milk,2)
 wa,wb=[txt(name,'city',66,milk).get_width() for name in [a,b]]
 scale=min(1,686/(wa+wb))
 left=cx-(scale*(wa+wb)+116)/2
 typeat(c,left,165,a,'city',66,milk,anchor='l',sc=scale)
 arrow(c,left+wa*scale+58,165)
 typeat(c,left+wa*scale+116,165,b,'city',66,milk,anchor='l',sc=scale)
 line(c,[(148,213),(866,213)],gold,1,.5)
 kind=kind.replace('CRUISE','CRUISE').replace('HIGH-SPEED RAIL','RAIL')
 w1=txt(kind,'cap',31,gold,3).get_width()
 w2=txt(op,'it',39,ivory).get_width()
 k=min(1,653/(w1+w2))
 left=cx-(k*(w1+w2)+65)/2
 typeat(c,left,251,kind,'cap',31,gold,3,anchor='l',sc=k)
 star(c,left+w1*k+32,251,8,gold)
 typeat(c,left+w1*k+65,251,op,'it',39,ivory,anchor='l',sc=k)
 return sf
def locs(s,l):
 labels=s['pins'][:]
 if l['id']=='dc-02':labels=['ATL:B','DCA:T']
 if l['id']=='europe-03':labels=['EDI:B','GLA:L','SKY:T']
 return labels
def pointtext(c,s,key,d,act):
 x,y=pointpos(s,key);n=names[key]
 if key=='PHL' and s['key']=='rail':n='PHL Airport'
 if key=='WHP':n='White Pass'
 if key=='SVC':n='San Vicente'
 if key=='YUK':n='Yukon Suspension Bridge'
 if key in ['IAD','DCA']:n='Washington · '+key
 if key=="EDB" and s["key"]=="sky":n="Edinburgh"
 size=50
 w=txt(n,'city',size,milk,0,4).get_width()
 w=min(w,636 if key=='YUK' else 473)
 if d in ['B','T']:
  y+=65 if d=='B' else -65
  x=max(100+w/2,min(908-w/2,x))
 elif d=='L':
  w=min(w,x-138);x-=41+w/2
 elif d=='R':
  w=min(w,900-x-42);x+=41+w/2
 if key=='KGX':x-=22
 if key=="P30":y-=81;x+=58;w=285
 if key=="COR":y-=36;x+=44
 if key=="MCO" and s["key"]=="mx":x-=32;y+=84;w=196
 if key=="BCN":y+=29
 if key=="GUA" and s["key"] in ["ant","ant2"]:y-=119
 if key=="ANT":y-=96
 if key in ["EDI","EDB"] and s["key"]=="sky":y+=51
 if key in ['IAD','DCA']:y-=1
 if key=="YUK":y-=11
 if key=="WHP":y-=18;x-=30
 if key=="ICY":x-=3;y+=7
 typeat(c,x,y,n,'city',size,ruby if act else ink,sw=4,stroke=milk,maxw=w)

def drawleg(c,i,s,k,f,ff,bg,paths):
 l=s['legs'][k];F=s['durs'][k];n=s['num'];r=ff/max(1,sum(s['durs'])-1)
 q=ease((f-1)/(F-6))
 labels=locs(s,l)
 z=1+.038*(sm(r) if i%2 else 1-sm(r))
 _,(xx,yy)=between(paths[k],q)
 c.save()
 c.translate(cx+11*m.sin((r-.5)*2.65)*(-1 if i%3==0 else 1),cy-6*m.sin(r*m.pi))
 c.scale(z,z);c.translate(-cx,-cy)
 img(c,bg,-100,-100)
 for j in range(k):route(c,paths[j][0],False)
 before,pt=between(paths[k],q);route(c,[*paths[k][0][:before+1],pt],True,10)
 act=l['destination_id'] if l['mode']!='atv' else 'PAC'
 for label in labels:
  key,d=label.split(':');pointtext(c,s,key,d,key==act)
 for label in labels:
  key=label.split(':')[0]
  if key=="PAC":
   x,y=pointpos(s,key)
   poly(c,[(x,y-19),(x-18,y+12),(x+18,y+12)],ruby,ivory,3)
  else:pin(c,*pointpos(s,key),ruby if key==act else ink,key==act)
 if f>=F-9:
  v=clip((f-F+9)/9);circle(c,*pt,18+v*41,None,ruby,3,(1-v)*.92)
 alpha=sm((f+1)/4)*sm((F-f-1)/5)
 cart(c,paths[k],q,l['mode'],alpha,i,k)
 c.restore()
 img(c,border())
 img(c,chapter(n),0,-19)
 img(c,ticket(l['id']),0,1222+6*(1-sm(f/3)))
@lru_cache(None)
def bookplate():
 sf,c=newsf(1020,836)
 cartouche(c,60,168,900,584,61)
 for sign in [1,-1]:
  for j in range(3):
   a=510+sign*142;b=510+sign*(365-43*j)
   y=225+j*20
   poly(c,[(a,y),(b,y),(b-15*sign,y+8),(a+2*sign,y+8)],gold)
  star(c,510+sign*338,380,20,gold)
  line(c,[(510+sign*170,654),(510+sign*347,654)],gold,2)
  line(c,[(510+sign*171,661),(510+sign*306,661)],gold,1)
  star(c,510+sign*153,657,10,gold)
 img(c,compass(False),510,170,1,1.40,True)
 for y,ss,sz in [(374,'Jack’s',144),(525,'Travels',164)]:
  typeat(c,514,y+8,ss,'title',sz,'#081c24',maxw=691)
  typeat(c,510,y,ss,'title',sz,milk,maxw=691)
 typeat(c,510,657,'2026','date',101,gold,12)
 return sf
@lru_cache(None)
def flightline():
 pts=np.array([[-178+1490*t,1379-205*m.sin(m.pi*t)+52*m.sin(2.6*m.pi*t)-135*t**4] for t in np.linspace(0,1,160)])
 return pts,np.r_[0,np.linalg.norm(np.diff(pts,axis=0),axis=1).cumsum()]
def opening(c,s,r,bg):
 z=1.13-.11*sm(r)
 c.save();c.translate(W/2,H/2);c.scale(z,z);c.translate(-W/2,-H/2)
 img(c,bg,-100,-100)
 vals=flightline()
 q=.20+.74*r
 j,pt=between(vals,q)
 route(c,[*vals[0][:j+1],pt],True,12)
 c.save();c.translate(*pt);c.scale(1.54,1.54);c.translate(-pt[0],-pt[1])
 cart(c,vals,q,'plane',1,0,0)
 c.restore();c.restore()
 img(c,border())
 img(c,bookplate(),531,610+18*sm(r),1,.93+.050*sm(r),True)
 typeat(c,524,1424,'12 JOURNEYS   •   7 COUNTRIES','cap',40,ink,3,4,milk,maxw=836)

@lru_cache(None)
def capstone():
 sf,c=newsf(W,410)
 cartouche(c,64,50,897,259,41)
 for x,d,ss in [(222,'12','JOURNEYS'),(515,'7','COUNTRIES'),(807,'65','LEGS')]:
  typeat(c,x,156,d,'date',109,gold,2)
  typeat(c,x,246,ss,'cap',31,milk,3,maxw=228)
 for x in [363,664]:
  star(c,x,178,10,gold)
  for d in [1,-1]:line(c,[(x,178+d*25),(x,178+d*77)],gold,1.8)
 return sf
def closing(c,s,r,bg,paths):
 z=1.064-.064*sm(r*1.32)
 c.save();c.translate(cx,cy);c.scale(z,z);c.translate(-cx,-cy)
 img(c,bg,-100,-100)
 c.save()
 for layer in range(2):
  for j,vals in enumerate(paths):
   q=clip((r-.0048*j)/.18)
   if q<=0:continue
   k,pt=between(vals,q);pts=[*vals[0][:k+1],pt]
   if layer==0:line(c,pts,milk,7.8,.98)
   else:
    c.set_dash([9,6]);line(c,pts,'#9b2615',4.4)
 c.restore()
 for key in ['ATL','MCO','SJD','GUA','MEX','VAN','SEA','SKG','KET','JFK','DCA','SVQ','BCN','MAD','GDN','KGX','EDB','SKY']:
  x,y=pointpos(s,key)
  circle(c,x,y,10 if key=='ATL' else 7.2,ink,ivory,2.5);circle(c,x,y,5 if key=='ATL' else 3,red if key=='ATL' else gold)
 for key,ss,dx,dy,anchor in [('ATL','Atlanta',-23,-11,'r'),('MCO','Orlando',37,34,'l'),('MEX','Mexico',-55,63,'c'),('GUA','Guatemala',37,75,'l'),('SKG','Alaska',46,-37,'l'),('VAN','Vancouver',-76,46,'l'),('SKY','Scotland',-12,-55,'c'),('SVQ','Spain',-7,59,'c')]:
  x,y=pointpos(s,key)
  typeat(c,x+dx,y+dy,ss,'city',38,ruby if key=='ATL' else ink,sw=4,stroke=milk,anchor=anchor,alpha=sm((r-.25)/.17))
 c.restore()
 img(c,border())
 img(c,compass(),514,218,1,1.04,True)
 typeat(c,514,405,'Jack’s Travels','title',105,ink,sw=6,stroke=milk,maxw=831)
 typeat(c,514,520,'2026','date',73,ruby,10,4,milk)
 for sign in [1,-1]:
  line(c,[(514+sign*130,520),(514+sign*252,520)],ink,2.7)
  star(c,514+sign*117,520,10,ruby)
 img(c,capstone(),0,1197+45*(1-sm((r-.27)/.18)),sm((r-.27)/.18))
def ctx(s):
 legs=s['legs'] if s['key']!='end' else [l for l in L.values() if l['in_film']]
 return s,basemap(s),[preparepath(s,l) for l in legs]
def frame(g,ff,prev=None):
 s,bg,paths=g
 sf,c=newsf()
 r=ff/max(1,sum(s['durs'])-1)
 if s['key']=='start':opening(c,s,r,bg)
 elif s['key']=='end':closing(c,s,r,bg,paths)
 else:
  f=ff;k=0
  while f>=s['durs'][k]:
   f-=s['durs'][k];k+=1
  drawleg(c,s['shot_index'],s,k,f,ff,bg,paths)
 if prev and ff<6:img(c,prev,0,0,1-sm((ff+1)/7))
 sf.flush()
 return sf
def render(args):
 mode,idx=args
 scenes=edit(mode);s=scenes[idx]
 start=time.monotonic()
 cur=ctx(s)
 prev=None
 if idx:
  old=scenes[idx-1]
  prev=frame(ctx(old),sum(old['durs'])-1)
 dest='work/parts/%s-%02d.mp4'%(mode,idx)
 proc=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgra','-s','1080x1920','-r','30','-i','pipe:0','-an','-filter_threads','1','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-profile:v','high','-level:v','4.1','-threads','2','-preset','fast','-crf','20.5','-maxrate','12M','-bufsize','20M','-g','60','-bf','2','-video_track_timescale','30000',dest],stdin=subprocess.PIPE)
 for ff in range(sum(s['durs'])):
  sf=frame(cur,ff,prev)
  proc.stdin.write(sf.get_data())
 proc.stdin.close()
 if proc.wait():raise RuntimeError('Error encoding '+dest)
 print(mode,idx,s['key'],sum(s['durs']),round(time.monotonic()-start,2),flush=True)
def issue(mode):
 scenes=edit(mode)
 filename={'highlights':'Jacks-Travels-Reel.mp4','full':'Jacks-Travels-Full.mp4'}[mode]
 Path('work/'+mode+'.txt').write_text(''.join("file 'parts/%s-%02d.mp4'\nduration %.9f\n"%(mode,idx,sum(s['durs'])/fps) for idx,s in enumerate(scenes)))
 subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i','work/'+mode+'.txt','-map','0:v:0','-c','copy','-metadata','title=Jack’s Travels • 2026','-metadata','comment=Illustrated travel atlas. Map outlines based on Natural Earth.','-movflags','+faststart','-video_track_timescale','30000',filename],check=True)
def cover():
 s=edit('full')[0]
 sf=frame(ctx(s),31)
 sf.write_to_png('work/cover.png')
 subprocess.run(['ffmpeg','-y','-loglevel','error','-i','work/cover.png','-frames:v','1','-pix_fmt','yuvj444p','-q:v','1','Jacks-Travels-Cover.jpg'],check=True)
if __name__=='__main__':
 Path('work/parts').mkdir(exist_ok=True,parents=True)
 if sys.argv[1:2]==['still']:
  s=edit('full')[int(sys.argv[2])]
  frame(ctx(s),int(sys.argv[3])).write_to_png('still.png')
 elif sys.argv[1:2]==['cover']:cover()
 else:
  modes=[sys.argv[1]] if len(sys.argv)>1 else ['highlights','full']
  cover()
  with mp.Pool(int(os.environ.get('JOBS',4))) as pool:
   for mode in modes:
    ids=list(map(int,sys.argv[2:])) if len(sys.argv)>2 else range(len(edit(mode)))
    pool.map(render,[(mode,i) for i in ids],1)
    issue(mode)
