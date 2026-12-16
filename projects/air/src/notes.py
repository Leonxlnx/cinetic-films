from common import *
import deck
import open_air as initial
import gallery_motion as still
import trim as edit
import cut_motion as action
import release
import audio
def array(path,items):
 path.write_text(json.dumps(items,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def events():
 scene=[
 (0,'A moving studio card crosses the mark on sky blue aluminum'),
 (27,'The lid starts its rotation above MagSafe 3 and the two Thunderbolt ports'),
 (53,'The lift of the display opens the first pair of blue forewings'),
 (82,'The 13-inch Air comes into full view'),
 (124,'Approach the physical Spotlight key'),(149,'Press F4'),(150,'Match its magnifying glass to the Spotlight search field'),
 *[(t,'Enter '+repr('Morpho'[:i+1])+' in Spotlight') for i,t in enumerate(initial.TYPE)],
 (232,'Spotlight resolves the Morpho folder in Movies'),(281,'Press the Morpho result'),(291,'Second click'),
 (299,'Finder opens Morpho in Gallery view'),(356,'Select Pearl.mov'),(383,'Select Detail.mov'),(411,'Choose Azure.mov'),
 (436,'Move down to the physical spacebar'),(451,'Press Space'),(454,'Open Azure.mov in Quick Look'),(460,'The seven-second clip begins to play'),
 *edit.EVENTS,*action.EVENTS,*release.RETURN_EVENTS]
 cues,winds=audio.session()
 rows={f:dict(frame=f,action=desc) for f,desc in scene}
 for row in cues:
  f=row['frame']
  item=rows.setdefault(f,dict(frame=f,action=row['action']))
  item.update(recording=audio.MAP[row['name']][0],take=row['name'],gain_db=row['gain'],speed=row['speed'],subframe=row['sub'])
  if row['reverse']:item['reverse']=True
 for f,dur,gain,pan,tone in winds:
  item=rows.setdefault(f,dict(frame=f,action='Soft air pass under the movement'))
  item['air']=dict(length_s=dur,gain_db=gain,pan=pan,filter_position=tone)
 return [rows[k] for k in sorted(rows)]
def points():
 coords=[]
 def at(f,xy):
  coords.append([f,int(round(xy[0])),int(round(xy[1]))])
 def key(f,pose,name,delta=0.):
  x,z=deck.layout[name]
  at(f,pose.project((x,-pose.press,z+delta))[0])
 p=initial.key_pose(149)
 x,z=deck.layout['F4']
 at(149,p.project((x-.27,.02-p.press,z-2.75))[0])
 at(245,initial.search_view(245).project(558.,358.))
 at(383,still.gallery_view(383).project(*still.gallery_motion(383)[:2]))
 key(451,still.space(451),'space')
 for f in [625,743]:
  at(f,edit.framing(f).project(*edit.trim_cursor(f)[:2]))
 key(939,action.switch_pose(939),'command-L')
 for f,call in [(961,action.switch_pose),(1527,action.chord_pose)]:
  p=call(f)
  x,z=deck.layout[p.other]
  at(f,p.project((x,-p.depth,z))[0])
 key(1510,action.chord_pose(1510),'command-L')
 for f in [1034,1387,1607,1796]:
  s=action.drive(f)
  at(f,action.shot(f,s).project(*s.pointer[:2]))
 key(1199,action.chord_pose(1199),'Q')
 for f,x,y in coords:
  if x<0 or y<0 or x>1920 or y>1080:raise ValueError((f,x,y))
 return sorted(coords)
def sources():
 def source(key,folder='ref'):
  name=proj/folder/(key+'.source.json')
  doc=json.loads(name.read_text(encoding='utf-8'))
  return dict(url=doc['source'],sha256=doc['hash'],bytes=doc['length'])
 def sound(key,page,author,license,changes):
  return dict(author=author,release=source(page),recording=source(key,'private'),license=license,changes=changes)
 sources={
  'music':{'title':'Too Fly','released':'2025-04-13',
   'credit':'Music by Ketsa.uk','artist':source('artist'),'attribution_guidance':source('artist-credit'),
   **sound('too-fly.mp3','too-fly','Ketsa','https://creativecommons.org/licenses/by/4.0/',
     'Six passages, crossfades, level changes, 16/15 playback rate and synchronization'),
   'source_bars_zero_based_half_open':[[0,1],[5,8],[12,16],[28,32],[56,60],[68,70]],'bpm':96},
  'effects':[dict(id=k,title=t,**sound(k+'.wav',p,'Joseph SARDIN','https://creativecommons.org/publicdomain/zero/1.0/','Edited, filtered, retimed and mixed'))
    for k,t,p in [('1727','Slow MacBook keyboard #2','kbdFX'),('1738','MacBook Pro trackpad, single click','1738'),('2891','Flight Bird #1','2891')]],
  'visual_references_only':{k:source(k) for k in ['air','news','guide2','air.usdz','kbd','keyboard.jpg','spot','spot.png','fullspot','fullspot1.png','search-ref.jpg','icon','icon1.png','finderbar','quick','quick.png','quick7.png','fcmain','fcmain0.png','fcconnect','fcconnect1.png','fcadd','fcwheel','fcwheel0.png','fcwheel3.png','fcplay','fcimport','fctimeline','jst','dorsal.jpg']},
  'physical_mark':dict(source='Cinetic logo collection',owner='Apple Inc.',file='apple.svg'),
  'lettering':dict(source='https://rsms.me/inter/',creator='Rasmus Andersson',license='https://github.com/rsms/inter/blob/master/LICENSE.txt'),
  'common_files':{k:hashlib.sha256((proj.parent/'assets'/k).read_bytes()).hexdigest() for k in ['apple.svg','Text.ttf','Book.ttf','Display.ttf']}
 }
 return sources
def directors_pass():
 """Precise strip centers and intended visual cuts. All indices are zero-based."""
 focused={149,451,625,939,961,1034,1199,1387,1510,1527,1607,1796}
 picked=[r for r in points() if r[0] in focused]
 assert len(picked)==12
 sections=[
    ('Lid and F4',[0,27,53,124]),
    ('Search',[150]),
    ('Gallery and Space',[299,345,359,375,393,406,414,436]),
    ('Quick Look and return',[454,571,608,773,807,838]),
    ('Shortcut and handoff',[930,948,968,1053]),
    ('Connect two ranges',[1126,1178,1200,1230,1262,1294,1410,1467]),
    ('Color and playback controls',[1498,1529,1558,1598,1716,1777]),
    ('Full screen and return',[1800,1875,2175,2250,2368])]
 changes=[
   ([356,359,411,414],'Hold the clicked files for three frames before the new Gallery view.'),
   ([454,460],'Cue the first frame in Quick Look, then start playback.'),
   ([550,608,659,712,773],'Continuous moves into Trim and between the first and last handles.'),
   ([968,1013,1034,1053],'Carry Azure over the existing Detail and show their full join.'),
   ([1137,1256,1262],'Track the range continuously and show the next playhead set before cutting to the two colors.'),
   ([1355,1387,1442],'Carry Pearl to the timeline and let the playhead reveal all three layers.'),
   ([1498,1510,1527,1529],'Follow focus from Command to 6, then cut to the inspector.'),
   ([1598,1672,1716],'Complete the grade before moving to playback.'),
   ([2035,2175],'No cut at 2035. The film and the departing display share one plane.'),
   ([2368,2400,2418,2456,2496,2545],'Resolve the guitar to the three wing strokes. The only super fades in over 49 frames, leaving 155 for the settled view.')]
 return dict(fps=60,canvas=[1920,1080],poster=94,native_centers=picked,
             shot_starts=[dict(passage=label,frames=frames) for label,frames in sections],
             new_or_continuous=[dict(frames=frames,action=desc) for frames,desc in changes])
if __name__=='__main__':
 array(proj/'cues.json',events())
 array(proj/'sources.json',sources())
 array(proof/'points.json',points())
 array(proof/'director.json',directors_pass())
 print(len(events()),'events')
 print(points())
