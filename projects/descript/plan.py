"""The actual visible argument and edit windows. All endpoints are exclusive."""
from common import *

def thought(frame,kind,label,line,role,readable,last,motion,carry,**other):
    return dict(frame=frame,kind=kind,label=label,line=line,role=role,readable=readable,
        read_until=last,motion=motion,carry=carry,**other)
def beat(frame,kind,label,motion,carry,**other):
    return dict(frame=frame,kind=kind,label=label,motion=motion,carry=carry,**other)

EDIT=[
 thought(0,'copy','The moving shot identifies the job','Edit video','purpose',5,59,'aperture','the first lighting cue'),
 thought(59,'effect','The shot opens right along its word','word by word.','promise',132,190,'reflow','the video slot'),
 thought(179,'copy','A selection gives the product name its field','In Descript,','name',193,250,'select','the last word'),
 thought(244,'effect','A recording turns into shaped type','your voice becomes text.','mechanism',326,383,'scan','spoken waveform'),
 thought(379,'copy','Start the rehearsal','Take this count-in.','example',399,603,'open','the text field'),
 beat(438,'result','Play the source video and its live script','track','the count-in',feature='Transcript playback'),
 beat(485,'effect','The canvas takes its place alongside the script','settle','the second shot'),
 beat(520,'action','The active word and playhead step together','follow','speaker text',feature='Synced transcript'),
 thought(598,'copy','The last word becomes the edit','Delete a word','proof',622,712,'select','the last word'),
 beat(673,'action','Select four in the script and locate it below','select','four',feature='Script selection'),
 thought(716,'action','Delete the four-light shot and its audio','and you cut the video.','consequence',774,843,'close','the right trim',feature='Delete text'),
 beat(810,'effect','The reduced strip becomes part of the sentence','interlock','the short strip'),
 thought(848,'copy','Set a different use for the same recording','Now turn that count-in','proposal',892,947,'gather','count-in'),
 beat(918,'effect','Select in at the end of count-in, then ow inside Now','select','in and ow'),
 thought(946,'effect','Exchange the selections around count and land down as a whole','into a countdown.','proposal',981,1057,'exchange','count'),
 beat(991,'effect','Release the highlights to reveal the completed line','release','down'),
 beat(1038,'effect','The five remaining shots emerge from the pools of light, starting at the end','open','the shortened take'),
 thought(1065,'action','Discard the pickup and retain the last group','Keep just three words.','method',1089,1170,'crop','the original transcript',feature='Delete a passage'),
 thought(1181,'copy','Choose the word at the end','Cut and paste a word.','method',1232,1333,'lift','the word three'),
 beat(1246,'action','Cut three and position it before one','cut','three',feature='Cut script'),
 beat(1278,'effect','Return three at the very beginning','insert','three and its media',feature='Paste script'),
 thought(1339,'effect','The image changes place along with the transcript','The shot goes with it.','consequence',1375,1458,'exchange','the blue shot'),
 beat(1386,'action','Move two between three and one','insert','two',feature='Reorder media by moving its word'),
 thought(1447,'effect','Read the actual waveforms in the new order','Sound and all.','detail',1495,1570,'trace','the joined waveform'),
 thought(1565,'action','Choose Captions beside the canvas','Add captions','proof',1589,1712,'prepare','the resulting clip',feature='Captions'),
 beat(1674,'action','Choose a caption style and see the new line','apply','the transcript',feature='Caption style'),
 thought(1723,'copy','The single line of timed captions','that match the new cut.','consequence',1778,1848,'lock','the matching words'),
 beat(1798,'result','Begin a muted preview and cut on the two-light cue','play','the green active word'),
 beat(1846,'effect','Open the first audition with room for its edit label','pan','the two beams'),
 thought(1878,'result','Hear and see the retained source in its first order','Count-in','comparison',1898,2005,'play','the retained words'),
 beat(1974,'effect','Turn the outer frames on the instrumental pickup','turn','the three shots'),
 thought(2002,'result','Hear the identical moments in their new order','Countdown','comparison',2027,2112,'play','the same three shots'),
 beat(2124,'result','The final clip releases into a concert opener','reveal','one spotlight',output='Live tonight',readable=2160,read_until=2225),
 beat(2211,'effect','Five projected stage lights meet in a single sheet','expose','the light pools'),
 thought(2244,'copy','The screen opens into the conclusion','You made a countdown','outcome',2308,2376,'spread','the lit stage'),
 thought(2371,'copy','The last syllable leads the rolling line from the right','without recording one.','benefit',2405,2480,'turn','a spoken phrase'),
 beat(2477,'effect','The last recorded word moves into the center','isolate','one'),
 beat(2521,'effect','Recover the waveform of that exact syllable','sample','the last word'),
 thought(2556,'brand','The complete independent title comes to rest','Descript','signature',2584,2700,'resolve','the waveform'),
]
if __name__=='__main__':
    dump('edit.json',EDIT)
    print(' '.join(t['line'] for t in EDIT if 'line' in t))

