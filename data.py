import math as m, json, os, datetime
from pathlib import Path
from collections import Counter
data=json.load(open('Atlas-2026.json',encoding='utf-8'))
p=data['places']
titles=[t['film_title'] for t in data['trips']]
L={l['id']:l for t in data['trips'] for l in t['legs']}
geo={(l['origin_id'],l['destination_id']):l['path'] for l in L.values() if l['in_film']}
def xy(k):return [p[k]['lon'],p[k]['lat']]
def merc(a):
 x,y=a
 return x,m.degrees(m.asinh(m.tan(m.radians(min(85,max(-85,y))))))
def unmerc(a):return (a[0],m.degrees(m.atan(m.sinh(m.radians(a[1])))))
def air(a,b):
 # great-circle interpolation
 def v(point):
  x,y=map(m.radians,point)
  return m.cos(x)*m.cos(y),m.sin(x)*m.cos(y),m.sin(y)
 va,vb=v(a),v(b)
 ang=m.acos(sum(x*y for x,y in zip(va,vb)))
 r=[]
 for i in range(81):
  t=i/80
  x,y,z=[(u*m.sin((1-t)*ang)+w*m.sin(t*ang))/m.sin(ang) for u,w in zip(va,vb)]
  lon=m.degrees(m.atan2(y,x));lat=m.degrees(m.atan2(z,m.hypot(x,y)))
  d0,d1=merc(a),merc(b)
  dx=d1[0]-d0[0];dy=d1[1]-d0[1]
  bump=max(0,1-m.hypot(dx,dy)/40)*.135*m.sin(t*m.pi)
  r.append(unmerc((lon-dy*bump,merc([lon,lat])[1]+dx*bump)))
 return [a]+r[1:-1]+[b]
