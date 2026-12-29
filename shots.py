from data import *
import numpy as np
# Native portrait reel. All timeline lengths are in 30p frames.
W,H=1080,1920
fps=30
cx,cy=507,832
shots=[]
def shot(key,n,ids,frames,pins,sz=(664,543),move=(0,0)):
 legs=[data['trips'][n-1]['legs'][i-1] for i in ids]
 assert len(legs)==len(frames)
 pts=np.array([merc(x) for l in legs for x in l['path']])
 ll,ur=pts.min(0),pts.max(0)
 x,y=(ll+ur)/2;dx,dy=ur-ll
 sc=min(sz[0]/max(.01,dx),sz[1]/max(.01,dy))
 shots.append(dict(key=key,num=n,legs=legs,durs=frames,x=x-move[0]/sc,y=y+move[1]/sc,sc=sc,pins=pins.split()))
def title(key,n,dur,lon,lat,sc):
 shots.append(dict(key=key,num=n,legs=[],durs=[dur],x=lon,y=merc([0,lat])[1],sc=sc,pins=[]))
title('start',0,64,-59,42,10.35)
shot('dc',1,[1,2],[46,34],'ATL:B IAD:T')
shot('fl',2,[1,2],[38,32],'ATL:T MCO:B')
shot('jfk',3,[1],[33],'ATL:B JFK:T')
shot('mad',3,[2],[60],'JFK:B MAD:B',(675,510))
shot('sp',3,[3,4,5,6,7],[48,55,35,30,42],'ATO:L BCN:B COR:R SVQ:B',(602,490))
shot('clt',3,[8],[49],'MAD:B CLT:B')
shot('atl',3,[9],[29],'CLT:T ATL:B')
shot('ewr',4,[1],[36],'ATL:B EWR:T')
shot('pa',4,[2,3,4],[34,47,36],'EWR:B EAS:B CAR:T',(600,480))
shot('pa2',4,[5],[32],'ATL:B EWR:T')
shot('spring',5,[1],[40],'ATL:T MCO:B')
shot('mx',6,[1,2],[31,48],'ATL:L MCO:R MEX:B',(600,502),(-20,0))
shot('teo',6,[3,4],[42,30],'CDMX:B TEO:T')
shot('sjd',6,[5],[46],'MEX:B SJD:T',(576,510))
shot('cabo',6,[6,7],[39,30],'SJD:T CSL:B')
shot('mx2',6,[8],[43],'SJD:B ATL:T',(610,505))
shot('fl2',7,[1],[30],'ATL:T MCO:B')
shot('edi',7,[2],[64],'MCO:B EDI:T',(660,500))
shot('sky',7,[3,4,5],[37,50,48],'EDB:B GLA:L SKY:T',(612,480),(34,0))
shot('eng',7,[6,7],[53,49],'EDB:T KGX:L GDN:B')
shot('cdg',7,[8],[57],'CDG:T MCO:B')
shot('fl3',7,[9],[29],'ATL:T MCO:B')
shot('gua',8,[1,2],[29,46],'ATL:L MCO:R GUA:B',(603,501))
shot('ant',8,[3,4],[41,30],'GUA:T ANT:T SVC:B',(602,495))
shot('atv',8,[5],[51],'SVC:T PAC:B',(553,405))
shot('ant2',8,[6,7],[28,30],'GUA:T ANT:T SVC:B',(602,495))
shot('gua2',8,[8,9],[38,28],'ATL:L MCO:R GUA:B',(603,501))
shot('yvr',9,[1],[52],'YVR:T ATL:B')
shot('coast',9,[2],[75],'VAN:B END:T')
shot('skg',9,[3],[51],'SKG:T END:B')
shot('yuk',9,[4,5,6],[37,44,43],'WHP:L YUK:T SKG:B',(615,475))
shot('icy',9,[7,8],[42,49],'SKG:T ICY:L KET:B',(616,493),(68,0))
shot('passage',9,[9],[66],'KET:T VAN:B')
shot('sea',9,[10],[45],'VAN:T SEA:B')
shot('delta',9,[11],[53],'SEA:T ATL:B')
shot('turkey',10,[1,2],[36,31],'ATL:T MCO:B')
shot('phl',11,[1],[35],'ATL:B PHL:T')
shot('rail',11,[2,3,4,5],[29,48,40,28],'PHL:B P30:L NYP:T',(563,480),(51,0))
shot('phl2',11,[6],[32],'ATL:B PHL:T')
shot('xmas',12,[1],[48],'ATL:T MCO:B')
title('end',13,92,-66,42,5.56)
assert [l['id'] for s in shots for l in s['legs']]==[l['id'] for l in L.values() if l['in_film']]
def pos(s,lon,lat):
 a,b=merc([lon,lat])
 return cx+(a-s['x'])*s['sc'],cy-(b-s['y'])*s['sc']
def pointpos(s,k):return pos(s,*xy(k))
def scaledpath(s,l):return [pos(s,*r) for r in l['path']]
def getid(s):return '_'.join('%0.5f'%s[k] for k in ['x','y','sc'])
def bgname(s):return 'work/bg/'+getid(s)+'.png'
def offset(i):
 return sum(sum(t['durs']) for t in shots[:i])
if __name__=='__main__':
 print('length',offset(len(shots)),offset(len(shots))/fps)
 for i,s in enumerate(shots):
  print(i,s['key'],round(s['sc'],2),[(q,*(round(x) for x in pointpos(s,q.split(':')[0]))) for q in s['pins']])
# Two cuts. Every trip remains represented in both cuts.
keyframes=[0,2,4,5,6,7,8,14,15,18,20,21,23,24,28,29,30,31,32,33,37,38,40,45,46,47,48,49,50,51,52,53,54,55,56,58,60,64]
def edit(mode):
 keep=keyframes if mode=='highlights' else range(65)
 timeline=[];idx=0;totalframes=1785 if mode=='highlights' else 2694
 total=0
 for j,s in enumerate(shots):
  legs=[];dur=[]
  for k,l in enumerate(s['legs']):
   if idx in keep:
    legs.append(l);dur.append(s['durs'][k])
   idx+=1
  if not s['legs']:dur=s['durs']
  if dur:
   timeline.append(dict(s,legs=legs,durs=dur,shot_index=j))
   total+=sum(dur)
 ratio=totalframes/total
 time=0
 for s in timeline:
  out=[]
  s['start']=round(time*ratio)
  for d in s['durs']:
   start=round(time*ratio);time+=d;out.append(round(time*ratio)-start)
  s['durs']=out
 assert sum(sum(s['durs']) for s in timeline)==totalframes
 assert len(set(s['num'] for s in timeline))==14
 return timeline
