"""Generate a frame-accurate cue sheet for either vertical edit."""
from shots import *
def cues(mode):
 def code(f):
  mm,left=divmod(f,1800)
  ss,ff=divmod(left,30)
  return f'{mm:02d}:{ss:02d}:{ff:02d}'
 cl=[]
 timeline=edit(mode)
 for i,s in enumerate(timeline):
  start=s['start']
  for j,d in enumerate(s['durs']):
   row={'title':('Opening' if i==0 else 'Year in review') if not s['legs'] else titles[s['num']-1],'shot':i,'start':code(start),'start_frame':start,'end_frame':start+d}
   if s['legs']:
    l=s['legs'][j]
    row.update(leg=l['id'],date=l['film']['date_caption'],from_id=l['origin_id'],to_id=l['destination_id'],mode=l['mode'])
   cl.append(row);start+=d
 assert all(a['end_frame']==b['start_frame'] for a,b in zip(cl,cl[1:]))
 return dict(cut=mode,resolution=[W,H],fps=fps,timecode='MM:SS:FF at 30 fps, exclusive end frames',duration_seconds=cl[-1]['end_frame']/fps,legs=len(cl)-2,cues=cl)
if __name__=='__main__':
 for mode in ['highlights','full']:
  out=cues(mode)
  Path('timing-'+mode+'.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
  print(mode,out['legs'],out['duration_seconds'])
