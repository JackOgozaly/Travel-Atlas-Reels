from shots import *

from PIL import Image,ImageDraw,ImageFont,ImageFilter
import cairo, random, multiprocessing as mp
from scipy.ndimage import gaussian_filter, distance_transform_edt, zoom
B=100; w=W+2*B;h=H+2*B
def layer(name):
 with np.load('boundaries.npz',allow_pickle=False) as archive:
  coords=archive[name];indices=archive[name+'_parts']
 pts=np.split(coords,np.cumsum(indices[:,1])[:-1])
 return [(u[:,0].min(),u[:,1].min(),u[:,0].max(),u[:,1].max(),int(a[0]),u) for a,u in zip(indices,pts)]
land=layer('countries');states=layer('states_provinces')
def asarr(sf):
 sf.flush();return np.frombuffer(sf.get_data(),np.uint8).reshape(h,w)
def mask():
 sf=cairo.ImageSurface(cairo.FORMAT_A8,w,h)
 c=cairo.Context(sf);c.set_line_join(cairo.LINE_JOIN_ROUND);c.set_line_cap(cairo.LINE_CAP_ROUND);c.set_source_rgba(1,1,1,1)
 return sf,c
def noise(r,sz):
 small=r.standard_normal((int(h/sz)+2,int(w/sz)+2),dtype=np.float32)
 return zoom(small,(h/small.shape[0],w/small.shape[1]),order=1,prefilter=False)
def emboss(s,r):
 # Major mountain chains, hand positioned. Engraved illustrative relief
 chains=[
 (1.65,'-155 63 -140 61 -136 59.3 -132 56.9 -129 54.8 -126 51.6 -123 50 -121 47 -121.5 44 -120 39 -117 35'),
 (2.9,'-140 66 -130 60 -124 56 -118 51 -114 47 -111 45 -106 40 -106 36 -107 33 -107 30 -105 24 -103 21'),
 (1.6,'-114 30 -111 26 -110 23'),(2.2,'-103 29 -99 25 -98 19 -94 17 -91 15 -88 14 -84 10'),
 (1.4,'-88 33 -85 34 -83 35.4 -81 36.5 -79.6 38 -78.2 40 -75.6 41.6 -73.9 43 -70 45'),
 (.65,'-8.1 42.6 -5.5 43 -3.1 42.9 -.7 42.7 1.9 42.57 2.95 42.53'),
 (.53,'-7.6 40.3 -5.5 40.57 -4.04 40.85 -2 41.9 -1 40.4 -.22 39.7'),
 (.65,'-5.45 36.67 -3.26 37.07 -2.44 37.58 -.47 38.6'),
 (.67,'-6.1 58 -4.56 57.6 -5.28 56.79 -4.45 56.42 -3.5 56.88 -2.71 56.97'),
 (.39,'-3.11 55.58 -2.63 54.6 -2.04 53.1'),(.45,'-4.11 53.07 -3.48 52.4 -3.62 51.94'),
 (1.4,'5.8 44.7 7 45.8 9 46.53 12 47 15.8 47.56'),
 (1.22,'-9 30 -6 31 -4 32 0 34.3 7.7 36'),
 (2.3,'5.6 59.29 8.53 62.32 13.24 65.8 19 69.2'),
 (.14,'-90.91 14.46 -90.874 14.5 -90.74 14.465 -90.60 14.38 -90.5 14.27'),
 (.136,'-99.32 19.25 -99.28 19.52 -99.15 19.65 -99 19.75'),(.115,'-98.74 19.17 -98.739 19.5 -98.728 19.739')]
 sf,c=mask()
 for width,pts in chains:
  arr=np.array(list(map(float,pts.split()))).reshape(-1,2)
  if s['sc']>400 and width>.8:continue
  c.set_line_width(min(width*s['sc']*1.39,460))
  for x,y in arr:
   a,b=pos(s,x,y);c.line_to(a+B,b+B)
  c.stroke()
 ridge=asarr(sf).astype('f')/255
 ridge=zoom(gaussian_filter(ridge[::6,::6],7),(h/len(ridge[::6]),w/len(ridge[0,::6])),order=1)
 if s['sc']>400:ridge=np.maximum(ridge,.51)
 def field(n):
  g=noise(r,n)
  return np.abs(g)
 n0=field(103);n1=field(54);n2=field(25);n3=field(11);n4=field(5)
 relief=1.25-n0*.58-n1*.32-n2*.22-n3*.14-n4*.085-field(2.7)*.04
 grad=(relief-np.roll(relief,1,axis=(0,1)))
 shading=(grad*178-8*relief)*(ridge*1.55+.28)
 return shading,ridge*relief
def project(s):
 x,y,F=s['x'],s['y'],s['sc'];ox=B+cx-x*F;oy=B+cy+y*F
 def xy0(a,b):return a*F+ox,-b*F+oy
 def draw(c,polys,fill=False,cols=0):
  last=-1
  for x0,y0,x1,y1,i,pts in polys:
   if x0*F+ox>w+1 or x1*F+ox<-1 or oy-y0*F<0 or oy-y1*F>h:continue
   if max(x1-x0,y1-y0)*F<1:continue
   if last!=i and last!=-1:
    if fill:c.fill()
    else:c.stroke()
   if cols:c.set_source_rgba(1,1,1,.1+((i*29)%17)/22)
   last=i
   c.new_sub_path()
   for a,b in pts:c.line_to(*xy0(a,b))
   c.close_path()
  if fill:c.fill()
  else:c.stroke()
 sf,c=mask();c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD);draw(c,land,True)
 def lin(c,pts):
  for lon,lat in pts:
   a,b=pos(s,lon,lat);c.line_to(a+B,b+B)
  c.stroke()
 c.set_operator(cairo.OPERATOR_CLEAR)
 # narrow channels may be absent from a generalized coastline
 if x<-110 and unmerc((x,y))[1]>42 and F>=30:
  for k in [('VAN','END'),('END','SKG'),('SKG','ICY'),('ICY','KET'),('KET','VAN')]:
   c.set_line_width(min(15,max(3.8,F*.047)))
   lin(c,geo[k])
 ls=asarr(sf).copy()
 sf1,c1=mask();c1.set_line_width(1.8);draw(c1,land)
 sf2,c2=mask();c2.set_line_width(1.1);c2.set_dash([5,3])
 if F>18:draw(c2,states)
 sf3,c3=mask();c3.set_fill_rule(cairo.FILL_RULE_EVEN_ODD);draw(c3,states if F>21 else land,True,1)
 return ls,asarr(sf1).copy(),asarr(sf2).copy(),asarr(sf3).copy()
def atlas(s):
 path=bgname(s)
 if os.path.isfile(path):return
 scale=s['sc'];r=np.random.default_rng(414)
 landraw,country,bdr,cols=project(s)
 L0=landraw>=110
 dist=distance_transform_edt(~L0).astype('f') if L0.any() and not L0.all() else np.zeros_like(landraw,'f')
 inland=distance_transform_edt(L0).astype('f') if not L0.all() else np.full_like(dist,100)
 wave=noise(r,91);wide=noise(r,235); med=noise(r,23);fine=noise(r,5);grain=r.standard_normal((h,w),dtype='f')
 shade,ridges=emboss(s,r)
 tint=cols.astype('f')/255-.435
 glint=wave*3.6+wide*4.2+med*2.2+fine*2.5+grain*5.6
 y,x=np.ogrid[:h,:w]
 offset=1.3*wave+.4*med+.2*fine
 d=dist+offset*.78
 ripples=np.where(dist>1.5,np.maximum(0,np.cos((d-.5)*1.24))**3*40*np.exp(-d/23),0)
 salt=22*np.exp(-d/44)-ripples+glint+np.sin(y*1.25+wave*2)*2
 topo=shade+glint-23*np.exp(-inland*.15)
 mountains=np.maximum(0,ridges-.24)
 line=country.astype('f')/255*.69+bdr.astype('f')/255*.35
 line=np.clip(line+np.where((dist<1.6)&(dist>0),.64,0),0,.9)
 rgb=np.empty((h,w,3),np.uint8)
 for i,(landcol,seacol,edge) in enumerate(zip((235,211,162),(119,164,163),(61,64,51))):
  landtone=landcol+topo+tint*[14,21,23][i]-mountains*[36,32,17][i]-np.maximum(0,med)*[1,1,2][i]
  sea=seacol+salt*[1.4,1,.88][i]+wide*[2,3,4][i]
  c=np.where(L0,landtone,sea)
  rgb[:,:,i]=np.clip(c*(1-line)+edge*line,0,255)
 im=Image.fromarray(rgb)
 draw=ImageDraw.Draw(im,'RGBA')
 # Survey grid & place names
 gap=min([.05,.1,.2,.25,.5,1,2,2.5,5,10,15,20,30,40],key=lambda z:abs(z*scale-225))
 for a in np.arange(-180,181,gap):
  xx=round(pos(s,a,0)[0]+B)
  if 0<=xx<w:
   draw.line((xx,0,xx,h),fill=(59,55,36,46))
   for b in np.arange(-80,81,gap):
    yy=round(pos(s,0,b)[1]+B)
    if 0<yy<h:
     draw.line((xx-4,yy,xx+4,yy),fill=(55,48,30,95));draw.line((xx,yy-4,xx,yy+4),fill=(55,48,30,95))
 for b in np.arange(-80,81,gap):
  yy=round(pos(s,0,b)[1]+B)
  if 0<yy<h:draw.line((0,yy,w,yy),fill=(59,55,36,46))
 # fine riverwork
 rivers=['-95.17 47.2 -93.2 44.9 -91.19 43.81 -90.23 41.9 -91.41 40 -90.23 38.65 -89.27 37.1 -89.98 35.23 -90.41 33.55 -91.45 31.81 -91.16 30.44 -90.07 29.96 -89.36 29.0',
 '-81.73 34.75 -82.18 34.0 -81.94 33.48 -81.51 32.95 -81.1 32.09 -80.9 31.97','-83.86 34.64 -84.4 33.83 -85.05 32.47 -85.05 31 -85.04 30.69 -84.97 29.74',
 '-75.34 41.98 -75.02 41.51 -74.81 41.375 -75.142 41.03 -75.07 40.96 -75.21 40.69 -75.06 40.56 -74.75 40.22 -74.87 40.045 -75.13 39.966 -75.19 39.89 -75.57 39.72 -75.57 39.49 -75.25 39.16','-74.00 41.99 -73.933 41.48 -73.90 41.13 -73.96 40.83 -74.02 40.701',
 '-1.19 43.0 -1.6 42.2 -.87 41.65 .5 41.14 .82 40.72','-2.48 38 -3.8 37.97 -4.78 37.89 -5.6 37.63 -5.99 37.38 -6.35 36.8','-1.74 51.7 -1.27 51.75 -.97 51.46 -.53 51.45 -.12 51.5 .34 51.46 .8 51.47','4.43 47.5 3.29 48.42 2.35 48.85 1.58 49.09 1.08 49.44 .2 49.45']
 for a in rivers:
  pts=np.array(a.split(),float).reshape(-1,2)
  arr=[tuple(round(v+B) for v in pos(s,*q)) for q in pts]
  draw.line(arr,fill=(43,87,88,112),width=2 if scale>50 else 1,joint='curve')
 im.save(path,compress_level=1)
 print('map',round(scale,2),flush=1)
if __name__=='__main__':
 import sys
 ss=list({getid(s):s for s in shots}.values())
 Path("work/bg").mkdir(parents=True,exist_ok=True)
 with mp.Pool(int(os.environ.get("JOBS",4))) as pool:pool.map(atlas,ss,chunksize=1)
