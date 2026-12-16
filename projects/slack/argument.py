"""Editorial argument. Frames refer to 60 fps, starting at zero."""
from pathlib import Path
import json
D=Path(__file__).resolve().parent
FPS=60
LENGTH=2700
beats=[]
def cue(frame,kind,label,*,line='',role='',readable=None,until=None,feature='',sample=None,carry=''):
    r={'frame':frame,'kind':kind,'label':label}
    for k,v in [('line',line),('role',role),('readable',readable),('read_until',until),('feature',feature),('sample',sample),('carry',carry)]:
        if v!='' and v is not None:r[k]=v
    beats.append(r)

def copy(frame,first,last,label,line,role,**extras):
    cue(frame,'copy',label,line=line,role=role,readable=first,until=last,**extras)

copy(0,52,119,'A caret acquires a speaking voice','Talk where you type.','hook',carry='the last insertion point')
cue(98,'effect','The last stroke opens space for the name',sample=116)
copy(119,147,205,'The feature name appears','Start a Slack huddle.','instruction',carry='the last stroke of type')
copy(210,226,282,'The editors come out of the letters','It’s a live call','purpose')
copy(280,295,372,'The channel header takes over','right in your channel.','place',carry='the a in call and the last two downstrokes')
cue(314,'product','The headphone control in the channel header',feature='Huddles',sample=332,readable=330)
cue(350,'action','The designer clicks the headphones',feature='Huddles',sample=360,readable=350)
cue(374,'result','A second editor joins the audio discussion',feature='Huddles',readable=391,sample=401)
copy(410,432,491,'The huddle has an optional notes control','Turn on AI notes.','capability')
cue(456,'action','Open the AI notes menu',feature='AI notes',sample=480,readable=472)
cue(490,'action','Choose Start AI notes',feature='AI notes',sample=496,readable=490)
cue(501,'action','Mae confirms that everyone is ready for notes',feature='AI notes',sample=526,readable=513)
cue(551,'result','The visible status changes to active',feature='AI notes',sample=586,readable=571)
copy(607,648,775,'A time limit arrives in type','The cover goes to print at noon.','example')
cue(690,'effect','The two voices roll into the cover art',sample=724,carry='the two colors')
copy(787,805,880,'Both covers are ready for a choice','Which one?','question')
copy(884,907,969,'The two covers pass into the shared area','Share your screen.','capability')
cue(962,'product','The designer shows both covers to a colleague',feature='Screen sharing',readable=989,sample=1001)
cue(1020,'action','The colleague selects the drawing pencil',feature='Draw on a screen',readable=1044,sample=1048)
copy(1051,1083,1182,'The mark travels with the actual pencil tip','Draw right on it.','action')
cue(1124,'result','A drawn mark singles out the blue cover',feature='Draw on a screen',readable=1179,sample=1184)
copy(1201,1225,1325,'The two editors agree on blue','Pick a cover together.','benefit')
cue(1229,'effect','The chosen design fills the word the two editors say',line='Blue',role='spoken answer',readable=1236,until=1322,sample=1264)
cue(1306,'effect','Two voices leave the same impression',sample=1327)
copy(1340,1369,1470,'Other voices leave the line','When the huddle ends,','condition')
cue(1430,'action','The last participant leaves',feature='Huddles',readable=1468,sample=1468)
copy(1485,1512,1629,'One clear word survives','the decision stays.','payoff',carry='blue ink on the note')
copy(1631,1650,1719,'Spoken information goes into writing','Slack AI posts the notes','result')
copy(1761,1798,1900,'The notes land beside the call','and next steps in the thread.','result')
cue(1881,'product','The huddle thread contains a canvas',feature='AI notes',sample=1917,readable=1905)
cue(1949,'action','A channel member opens the posted canvas',feature='AI notes',sample=1957,readable=1950)
cue(1973,'result','The selected color and deadline have come through',feature='AI notes',readable=1991,sample=2036)
copy(2089,2111,2191,'One colleague was away','So the teammate','consequence')
cue(2133,'effect','An amber stroke from the live choice circles blue cover',sample=2184)
copy(2197,2216,2286,'The absent colleague returns to the choice','who missed the call','consequence')
cue(2254,'effect','Blue ink leaves the written choice and follows the opening loop',sample=2281)
cue(2295,'effect','The ink meets the dot of the i in print and spreads through the letters',sample=2300)
copy(2334,2362,2486,'Kit has the decision and the deadline','knows exactly what to print.','payoff')
cue(2386,'effect','The four process inks meet the page',sample=2420)
cue(2486,'result','The chosen cover clears the press',sample=2540)
cue(2567,'brand','The printed h becomes the h in huddles',line='Slack huddles',role='signature',readable=2583,until=2700,sample=2640)

links={
0:('speak','the insertion point'),
98:('wipe','the blade of blue ink'),
119:('open','the two lowercase d counters'),
210:('split','the two speakers and the letter a'),
280:('recompose','the two faces enter the same channel'),
314:('dock','the same profile pictures'),
350:('press','headphone control'),
374:('join','the two-person huddle'),
410:('focus','AI notes status'),
456:('press','AI notes menu'),
490:('choose','selection in the open menu'),
501:('arc','confirmation beneath the pointer'),
551:('magnify','the red status light'),
607:('imprint','the T and the two acoustic colors'),
690:('wind','each wave becomes its cover'),
787:('open','the two covers'),
884:('nest','the original pair side by side'),
962:('reveal','shared screen toolbar'),
1020:('press','the pencil replacing the cursor'),
1051:('write','the pencil and a stroke of gold'),
1124:('circle','the blue cover inside the loop'),
1201:('reshape','the blue cover surface'),
1229:('transfer','each editor’s acoustic impression'),
1306:('respond','the two speakers'),
1340:('return','the question’s two editors'),
1430:('depart','the word the'),
1485:('print','ink from the chosen cover'),
1631:('turn','the three printed edges'),
1761:('unfold','the strokes in notes and next steps'),
1881:('post','the title of the notes'),
1949:('open','the same title at a larger size'),
1973:('read','the task in the canvas'),
2089:('pass','the open action and its owner'),
2133:('circle','the amber editorial loop around blue cover'),
2197:('receive','the word print in the action'),
2254:('unwind','the end of the loop carries blue ink'),
2295:('transfer','the dot of the i in print'),
2334:('align','the same word in a new sentence'),
2386:('press','the original blue folds'),
2486:('release','the h in the printed masthead'),
2567:('register','the h in huddles')
}
for r in beats:r['motion'],r['carry']=links[r['frame']]

def save(target):
    assert [r['frame'] for r in beats]==sorted(set(r['frame'] for r in beats))
    for i,r in enumerate(beats):
        end=beats[i+1]['frame'] if i<len(beats)-1 else LENGTH
        assert r['frame']<=r.get('sample',r['frame'])<end
        if 'line' in r:assert r['frame']<=r['readable']<r['read_until']<=LENGTH
    target.write_text(json.dumps(beats,ensure_ascii=False,indent=2)+'\n','utf8')

if __name__=='__main__':save(D/'edit.json')
