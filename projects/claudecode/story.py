"""Editorial map in zero-based presentation coordinates."""
from replay import *
import approval
import bounds
import opening
import turn

POSTER=709
TITLE="Claude Code · Play it again"
GALLERY="Ask Claude Code for a playhead you can drag."
LANDMARK=2127

def edit():
    beats=[]
    def add(f,kind,label,sample,carry,motion,feature=None,read=None,line=None,role=None):
        row=dict(frame=f,kind=kind,label=label,sample=sample,carry=carry,motion=motion)
        if feature:row.update(feature=feature)
        if read:row.update(readable=read[0],read_until=read[1])
        if line:row.update(line=line,role=role)
        beats.append(row)
    add(0,'product','The name between two banks of the same recording',28,
        'the two signed peaks','converge',read=(0,63),line=LABEL,role='product')
    add(63,'effect','The tips meet and turn through the listening space',77,
        'the paired crests','turn')
    add(89,'copy','The promise appears in the opening',116,
        'the ink between the ridges','open',read=(94,160),line=HEADING,role='promise')
    add(159,'action','Ask Claude to change the waveform player',220,
        'the dark terminal surface','type','Natural language requests',(209,297),ASK,'request')
    add(292,'action','Return turns the caret into the playhead',319,
        'the last typed position','extend','Natural language requests')
    add(340,'result','A first glimpse of the working audio player',369,
        'the playhead and the signed recording','reveal',read=(344,393))
    add(391,'effect','The individual waveform samples become code rows',438,
        'the selected waveform sample','turn')
    add(443,'copy','The program comes into view on either side of the line',476,
        'the space beside the source','separate',read=(449,521),line=READ,role='capability')
    add(520,'action','Claude opens the player source',555,
        'the code rows','read','Read',(532,616))
    add(567,'action','Claude checks the event handler in waveform.js',602,
        'the next Read result','read','Read',(579,613))
    add(605,'product','The handler only previews a time',649,
        'the rule below the file receipt','expose','Read',(635,716))
    add(675,'effect','The recording opens at the insertion point',POSTER,
        'the line below preview(x)','part')
    add(737,'copy','The signal divides at zero to open the review',786,
        'the split in the signed peaks','part',read=(746,831),line=REVIEW,role='control')
    add(840,'action','Claude proposes seeking during a drag',879,
        'the opening under preview(x)','insert','Edit permission',(855,905))
    add(914,'product','The change appears with its permission prompt',960,
        'the green addition on line 17','widen','Edit permission',(940,986))
    add(986,'action','Choose Yes for this edit',1054,
        'the selected permission','cut','Edit permission',(986,1110))
    add(1110,'result','The accepted call returns in the Update result',1140,
        'the same added call','follow','Edit',(1130,1166))
    add(1197,'action','Ask for the edge cases',1274,
        'the next prompt under the change','type','Natural language requests',(1232,1314),CHECK,'follow-up')
    add(1314,'action','Approve the test command',1366,
        'the outline of the submitted prompt','open','Run tests',(1333,1398))
    add(1398,'effect','Six samples unfold from each dash under the command',1422,
        'the command rule','divide')
    add(1443,'result','A drag past the start stops at zero',1485,
        'the left track boundary','seek','Run tests',(1478,1549))
    add(1507,'result','A drag to the middle lands halfway',1557,
        'the pointer and the signed track','seek','Run tests',(1549,1610))
    add(1563,'result','A drag past the far edge stops at the duration',1613,
        'the right track boundary','seek','Run tests',(1610,1641))
    add(1625,'result','The same three checks return to the shell',1652,
        'the test names and check marks','return','Run tests')
    add(1660,'result','The terminal reports the passing tests',1686,
        'the command result','confirm','Run tests',(1665,1721),'3 tests passed.','proof')
    add(1722,'copy','Set up the audible demonstration',1774,
        'the peak rising under the line','emerge',read=(1737,1827),line=PLAY,role='invitation')
    add(1826,'result','The player has the recorded passage ready',1853,
        'the same signed shape','enter',read=(1847,1947))
    add(FIRST,'action','Start playback',1884,
        'the play control','press')
    add(1928,'result','Set a reference at 04.83',2014,
        'the cursor on the waveform','approach',read=(1978,2068))
    add(hit(71),'result','The first vocal pickup reaches the cursor',hit(71),
        'the mark at the midpoint','cross')
    add(DOWN,'action','Drag the playhead back through the same music',LANDMARK,
        'the pressed time marker','scrub',read=(2101,2171))
    add(UP,'result','Release to resume playback',2193,
        'the released time marker','release')
    add(RETURN,'result','The same vocal pickup reaches the waiting cursor again',AGAIN,
        'the same mark at 04.83','cross',read=(2236,2296))
    add(AGAIN+1,'effect','The individual levels connect along the measured peaks',2306,
        'the exact shape of the recording','lift')
    add(2323,'effect','Follow the sound into a single crest',2372,
        'the luminous upper edge','orbit')
    add(2437,'effect','The last crest appears inside the mark',2502,
        'the lit waveform','contract')
    add(2521,'brand','The complete signature settles on the final chord',2640,
        'the same symbol','settle',read=(QUIET,FRAMES),line=LABEL,role='signature')
    for beat,nxt in zip(beats,beats[1:]+[dict(frame=FRAMES)]):
        assert beat['frame']<=beat['sample']<nxt['frame']
        if 'readable' in beat:
            assert beat['frame']<=beat['readable']<nxt['frame']
            assert beat['readable']<beat['read_until']<=FRAMES
        if 'line' in beat:assert all(s in beat for s in ('role','readable','read_until'))
    return beats

def details():
    chosen=[]
    def mark(f,point):
        x,y=map(round,point)
        assert 0<=x<W and 0<=y<H and 0<=f<FRAMES
        chosen.append([f,x,y])
    mark(292,(opening.catch(292.),536.))
    mark(319,(opening.catch(319.),304.))
    mark(440,(585.,676.))
    mark(596,turn.reader(596)(277.,733.))
    mark(POSTER,turn.code_plane(POSTER)(667.,0.))
    mark(855,approval.edit_pose(855)(725.,approval.TOP+341.))
    mark(1109,approval.edit_pose(1109)(approval.LEFT+54.+5.*approval.STEP+18.,approval.TOP+543.))
    mark(1123,(765.,approval.stripe_y(1123.)))
    mark(1394,bounds.bash_pose(1394)(bounds.ORIGIN[0]+54.+5.*approval.STEP+21.,bounds.ORIGIN[1]+282.))
    mark(1472,(160.,446.))
    mark(1604,(1760.,446.))
    mark(FIRST,(960.,881.6))
    mark(LANDMARK,pointer_screen(LANDMARK))
    mark(AGAIN,(960.,289.6))
    mark(2502,(775.,310.))
    return chosen

def make():
    data=edit()
    def compact(path,values):
        lines=',\n  '.join(json.dumps(row,ensure_ascii=False) for row in values)
        Path(path).write_text('[\n  '+lines+'\n]\n',encoding='utf8')
    compact('edit.json',data)
    compact('details.json',details())
    print('Beats',len(data),'detail picks',len(details()))
    print('Script order',[(item['frame'],item['line']) for item in data if 'line' in item])
    print('Poster',POSTER,'detail',details()[4])

if __name__=='__main__':make()

