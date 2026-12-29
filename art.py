from shots import *
import cairo
from PIL import Image,ImageFont,ImageDraw,ImageFilter,ImageChops
from functools import lru_cache
import io
ink='#142f31'; dark='#102831'; gold='#ecbf70'; ivory='#ffefca'; red='#b02c1e'; ruby='#91241c'; milk='#fff5d8'
def rgb(color):
 if type(color)!=str:return color
 return tuple(int(color[i:i+2],16)/255 for i in (1,3,5))
def fill(c,v,alpha=1):c.set_source_rgba(*rgb(v),alpha)
def line(c,coords,col,width=1,alpha=1,close=False):
 c.new_path()
 for u in coords:c.line_to(*u)
 if close:c.close_path()
 fill(c,col,alpha);c.set_line_width(width);c.stroke()
def poly(c,coords,col,edge=None,width=1,alpha=1):
 c.new_path()
 for u in coords:c.line_to(*u)
 c.close_path();fill(c,col,alpha);c.fill_preserve()
 if edge:fill(c,edge);c.set_line_width(width);c.stroke()
 else:c.new_path()
def circle(c,x,y,r,f=None,st=None,w=1,a=1):
 c.new_path();c.arc(x,y,r,0,6.2832)
 if f:fill(c,f,a);c.fill_preserve()
 if st:fill(c,st,a);c.set_line_width(w);c.stroke()
 else:c.new_path()
def rect(c,x,y,w,h,col,a=1):
 c.rectangle(x,y,w,h);fill(c,col,a);c.fill()
def box(c,x,y,w,h,col,sw=1,a=1):
 c.rectangle(x,y,w,h);fill(c,col,a);c.set_line_width(sw);c.stroke()
def newsf(w=W,h=H):
 sf=cairo.ImageSurface(cairo.FORMAT_ARGB32,w,h);c=cairo.Context(sf);c.set_line_join(cairo.LINE_JOIN_ROUND);c.set_line_cap(cairo.LINE_CAP_ROUND)
 return sf,c
def pil(sf):
 sf.flush();return Image.frombuffer('RGBa',(sf.get_width(),sf.get_height()),sf.get_data(),'raw','BGRa',0,1).convert('RGBA')
def surface(im):
 b=io.BytesIO();im.save(b,format='PNG',compress_level=1);b.seek(0)
 return cairo.ImageSurface.create_from_png(b)
def img(c,sf,x=0,y=0,a=1,scale=1,center=False,ang=0):
 if a<.001:return
 c.save();c.translate(x,y)
 if ang:c.rotate(ang)
 if scale!=1:c.scale(scale,scale)
 if center:c.translate(-sf.get_width()/2,-sf.get_height()/2)
 c.set_source_surface(sf,0,0)
 if a>=.999:c.paint()
 else:c.paint_with_alpha(a)
 c.restore()
root='fonts/'
F={'title':'playfair-display/PlayfairDisplay_700Bold_Italic','city':'lora/Lora_700Bold','sea':'cormorant-garamond/CormorantGaramond_700Bold_Italic','geo':'cormorant-garamond/CormorantGaramond_700Bold','cap':'jost/Jost_700Bold','sans':'jost/Jost_400Regular','date':'barlow-condensed/BarlowCondensed_700Bold','hero':'playfair-display/PlayfairDisplay_700Bold','mono':'dm-mono/DMMono_400Regular','it':'lora/Lora_400Regular_Italic'}
@lru_cache(None)
def ft(name,n):return ImageFont.truetype(root+F[name]+'.ttf',n)
@lru_cache(maxsize=650)
def txt(s,name,size,col,space=0,sw=0,stroke=ivory):
 f=ft(name,size);length=int(f.getlength(s)+len(s)*(space+2))
 im=Image.new('RGBA',(int(length+size*2),int(size*2.8)))
 d=ImageDraw.Draw(im)
 x=size
 if space:
  for ch in s:d.text((x,1.65*size),ch,font=f,fill=col,anchor='ls',stroke_width=sw,stroke_fill=stroke);x+=f.getlength(ch)+space
 else:d.text((x,1.65*size),s,font=f,fill=col,anchor='ls',stroke_width=sw,stroke_fill=stroke)
 im=im.crop(im.getbbox())
 return surface(im)
def typeat(c,x,y,s,name,size,col,space=0,sw=0,stroke=ivory,alpha=1,anchor='c',maxw=None,angle=0,sc=1):
 o=txt(s,name,size,col,space,sw,stroke)
 w=o.get_width()
 if maxw:sc=min(sc,maxw/w)
 xx=x+(w*sc/2 if anchor=='l' else -w*sc/2 if anchor=='r' else 0)
 img(c,o,xx,y,alpha,sc,True,angle)
 return w*sc
def star(c,x,y,r,color):
 poly(c,[(x+m.cos(j*m.pi/4)*(r if j%2==0 else r*.29),y+m.sin(j*m.pi/4)*(r if j%2==0 else r*.29)) for j in range(8)],color)
@lru_cache(None)
def compass(marked=True):
 sf,c=newsf(238,238);c.translate(119,119)
 circle(c,0,0,84,'#f4dfaf',ink,2,.78)
 for r,wd in [(80,1),(74,2),(61,1),(50,1)]:circle(c,0,0,r,None,ink,wd,.8)
 for i in range(120):
  c.rotate(m.pi/60);line(c,[(0,73),(0,62 if i%5==4 else 68)],ink,1.4 if i%5==4 else .85)
 for ang,n,len0,wd in [(m.pi/8,8,52,6),(m.pi/4,4,71,9),(0,4,91,12)]:
  c.save();c.rotate(ang)
  for i in range(n):
   poly(c,[(0,0),(-wd,-wd),(0,-len0)],red if i==0 and ang==0 else ink,ink,1.4)
   poly(c,[(0,0),(wd,-wd),(0,-len0)],ivory,ink,1.5);c.rotate(2*m.pi/n)
  c.restore()
 circle(c,0,0,12,gold,ink,2);circle(c,0,0,6,ink)
 if not marked:return sf
 for (x,y),l in zip([(0,-104),(104,0),(0,104),(-104,0)],'NESW'):
  typeat(c,x,y,l,'geo',26,ink,0,2,ivory)
 return sf
def decoration(c,w,h,x=0,y=0):
 box(c,x,y,w,h,ink,3,.92);box(c,x+6,y+6,w-12,h-12,ivory,1.5,.9)
 for i in range(4):
  c.save();c.translate(x+(w if i in [1,2] else 0),y+(h if i>1 else 0));c.rotate(i*m.pi/2)
  poly(c,[(0,0),(72,0),(50,8),(20,8),(8,20),(8,50),(0,72)],ink)
  poly(c,[(2,2),(34,2),(6,6),(2,34)],gold)
  c.restore()
@lru_cache(None)
def border():
 sf,c=newsf()
 grad=cairo.RadialGradient(510,815,365,540,888,1160)
 grad.add_color_stop_rgba(0,.175,.095,.035,0);grad.add_color_stop_rgba(.61,.175,.095,.035,.08);grad.add_color_stop_rgba(1,.1,.05,.022,.42)
 c.set_source(grad);c.paint()
 for i in range(4):
  c.save();c.translate(W if i in [1,2] else 0,H if i>1 else 0);c.rotate(i*m.pi/2)
  length=H if i%2 else W
  rect(c,0,0,length,12,ink,.91);rect(c,12,12,length-24,16,'#ddbd85',.72)
  for j in range(16,length-16,24):
   rect(c,j,17,min(24,length-j-16),6,ink if j%48==16 else ivory,.85)
  for yy in (16,23,27):line(c,[(13,yy),(length-13,yy)],ink,1.2)
  c.restore()
 decoration(c,W-56,H-56,28,28)
 return sf
def vehicle(mode):
 # Plane viewed overhead, road, rail and steamship in profile. All shapes in 120-unit artwork.
 sf,c=newsf(540,540);c.translate(270,270);c.scale(3.6,3.6)
 def P(pts,f=ink,edge=ink,w=2):poly(c,pts,f,edge,w)
 def R(x,y,w,h,f):rect(c,x,y,w,h,f)
 def O(x,y,r,f=ivory,ed=ink,wd=2):circle(c,x,y,r,f,ed,wd)
 def L(pts,f=ink,w=2):line(c,pts,f,w)
 def wheels(xs,y=14,r=9):
  for x in xs:O(x,y,r,ink,ivory,1.3);O(x,y,r*.46,gold,ink,1);O(x,y,r*.16,ink,None)
 if mode=='plane':
  for d in (-1,1):
   c.save();c.scale(1,d)
   P([(-24,4),(9,3),(-6,56),(-11,62),(-18,62),(-17,50)],ivory,ink,3.8)
   P([(-12,42),(-6,49),(-7,55),(-15,53)],red,None)
   P([(-49,1),(-37,2),(-43,24),(-51,23)],ink)
   P([(-9,20),(-6,16),(11,16),(14,19),(14,23),(10,25),(-6,25)],ink)
   L([(12,12),(12,29)],ink,2.4)
   L([(0,18),(8,18)],gold,1.5)
   L([(-12,13),(-15,39)],ink,1.5)
   c.restore()
  P([(-57,0),(-45,-4),(-12,-8),(28,-9),(43,-6),(51,-2),(51,2),(43,6),(28,9),(-12,8),(-45,4)],ivory,ink,3.6)
  P([(25,-7),(36,-6),(41,0),(36,6),(25,7),(29,0)])
  L([(-41,0),(20,0)],red,3.7);L([(-56,0),(-36,0)],ink,4.5)
  for a in range(-9,25,6): L([(a,-5),(a+1,-5)],ink,2.3)
 elif mode=='cruise_ship':
  P([(-60,3),(-2,5),(57,0),(48,18),(41,23),(-48,23)],ink,ink,2)
  P([(-53,16),(49,16),(43,22),(-47,22)],red,None)
  P([(-48,3),(-46,-11),(34,-12),(42,2)],ivory,ink,2.7)
  P([(-39,-11),(-35,-19),(26,-19),(31,-11)],ivory)
  for x in [-24,10]:
   P([(x,-19),(x-3,-34),(x+7,-34),(x+10,-19)],red);L([(x-2,-32),(x+6,-32)],ink,4)
  for x in range(-43,36,6):R(x,-8,3,5,ink)
  for x in range(-31,26,6):R(x,-16,3,3,ink)
  for x in range(-44,44,8):O(x,10,1.4,ivory,None)
  L([(40,-2),(39,-30)],ink,2);L([(14,-17),(39,-27),(54,-2)],ink,1)
  for i in range(2):L([(-58+13*i,27+5*i),(-37,27+5*i),(34,27+5*i),(57-i*14,27+5*i)],ink,1.9)
 elif mode=='train':
  P([(-61,14),(-61,-17),(-57,-21),(21,-21),(33,-17),(50,-3),(60,8),(57,14)],ivory,ink,3)
  P([(-60,-14),(31,-14),(46,-2),(-60,-2)],ink)
  for x in range(-50,20,10):R(x,-12,6,8,'#b8d7cf')
  P([(26,-12),(31,-12),(40,-4),(26,-4)],gold,None)
  P([(-60,2),(47,2),(54,8),(-60,8)],red,None)
  L([(-59,13),(56,13)],ink,5);L([(-30,-21),(-18,-31),(-36,-36)],ink,2.3);L([(-44,-36),(-29,-36)],ink,2.5)
  wheels([-46,-32,21,34],16,6)
  L([(-64,23),(64,23)],ink,2.8)
 elif mode=='atv':
  P([(-49,-3),(-30,-6),(6,-3),(22,-16),(43,-11),(50,1),(35,6),(12,17),(-30,12)],red,ink,3.7)
  wheels([-32,33],14,17);L([(-45,-8),(-20,-8)],ink,6)
  L([(24,-10),(20,-22),(12,-23)],ink,4)
  O(-6,-37,9,gold,ink,3)
  L([(-8,-28),(-17,-12),(2,-5),(10,11)],ink,9);L([(-8,-26),(4,-17),(19,-22)],ink,5)
 elif mode in ['bus','minibus','unknown']:
  l=-55 if mode=='bus' else -44
  P([(l,15),(l,-19),(l+6,-24),(26,-24),(34,-19),(45,1),(49,5),(49,15)],ivory,ink,3.3)
  P([(l+3,-16),(32,-16),(39,-2),(l+3,-2)],ink)
  for x in range(l+14,30,11): R(x,-17,2,17,ivory)
  R(l+2,1,90 if mode=='bus' else 81,6,red if mode=='bus' else '#be7b29');R(l+3,-22,69,3,gold)
  wheels([l+17,30])
 else:
  cc=gold if mode=='taxi' else ivory
  P([(-49,12),(-49,-3),(-26,-9),(-13,-22),(13,-22),(28,-8),(46,-6),(52,3),(51,12)],cc,ink,3.5)
  P([(-22,-8),(-10,-19),(11,-19),(24,-8)],ink);R(-1,-20,3,14,cc)
  if mode=='taxi':
   R(-6,-29,14,7,ink)
   for j in range(13):R(j*4-25,-3+(j%2)*3,4,3,ink)
  else:R(-26,-3,55,4,red)
  wheels([-30,32],12,11);R(44,0,6,5,ivory)
 art=pil(sf);mask=art.getchannel('A');matte=mask.filter(ImageFilter.MaxFilter(19))
 padded=Image.new('RGBA',art.size,ivory);padded.putalpha(matte)
 padded.alpha_composite(art)
 shadow=Image.new('RGBA',art.size,'#170c04');shadow.putalpha(matte.filter(ImageFilter.GaussianBlur(9)).point(lambda q:int(q*.49)))
 return surface(padded),surface(shadow)
vehicle=lru_cache(None)(vehicle)
