"""Editorial beat map and absolute pixel contacts. Keep this with the picture."""
from pathlib import Path
import math,sys,json
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
import guard
guard.gentle()
from opening import TARGET,submit_pose
from experience import pointer_orbit,layout
from studio import SCALE,DETAIL_Z,PUBLISH_Z,PUBLISH_X
from transport import mechanism
from motion import LENGTH,STILL

def beat(frame,kind,label,carry,motion,arrival,sample,feature=None):
    item=dict(frame=frame,kind=kind,label=label,carry=carry,motion=motion,sample=sample)
    if arrival is not None:item['readable']=arrival
    if feature:item['feature']=feature
    return item

EDIT=[
    beat(0,'effect','Two wet petals part','The diagonal between two blades','part',2,9),
    beat(26,'copy','Can a website bloom?','The drop at the question mark','punctuate',49,74),
    beat(113,'copy','A question becomes a request','The same dot and the words “a website” and “bloom”','make room',151,172),
    beat(197,'product','The line enters the v0 prompt','The baseline of the full sentence','register',240,286,'Prompt'),
    beat(327,'action','Send the prompt','The lower right of the composer','submit',335,362,'Prompt'),
    beat(376,'product','Find openLotus in Code','The same request and its new source','scroll',402,417,'Code'),
    beat(431,'effect','The function settles onto a curved petal','openLotus and its call to setValue','unroll',462,486),
    beat(506,'effect','The ink gives way to veins','The line of code on the midrib','develop',535,545),
    beat(553,'effect','The petal takes its place in a bud','The point and the base','pivot',600,620),
    beat(643,'product','The printed bud develops in Preview','The same closed form and stem','fill',700,737,'Preview'),
    beat(778,'action','Play the first version','The button below the bud','press',794,802,'Preview'),
    beat(824,'result','A ring of petals opens','The rising tip of each petal','open',876,887,'Preview'),
    beat(916,'action','Enter Edit and select Play','The original Play control','select',997,1004,'Edit'),
    beat(1009,'product','Inspect the selected button','The blue selection and button tag','isolate',1010,1032,'Design mode'),
    beat(1057,'action','Request a pink slider instead','The selected Play control','write',1094,1116,'Instructions'),
    beat(1144,'action','Apply the change','The completed instruction','apply',1158,1182,'Apply'),
    beat(1192,'copy','Bud to bloom','The open flower now printed at the right','pair',1232,1253),
    beat(1274,'effect','The t and o become a track and grip','The crossbar and round counter','stretch',1305,1308),
    beat(1316,'result','The grip opens a window onto the revision','The moving pink circle','reveal',1358,1364,'Interactive control'),
    beat(1365,'action','Test the new range in Preview','The position of the moving handle','drag',1427,1471,'Preview'),
    beat(1498,'result','Reverse the drag and close the flower','The changing petals above the range','reverse',1567,1578,'Preview'),
    beat(1608,'action','Open the project’s publishing controls','The Publish button at the top right','open',1653,1667,'Publish'),
    beat(1694,'action','Publish Changes in the staged project','The production deployment card','confirm',1702,1709,'Publish Changes'),
    beat(1738,'product','Building changes to Ready','The status dot and updated image','update',1796,1811,'Production Deployment'),
    beat(1821,'action','Choose Visit Site','The lower left of the same card','visit',1835,1855,'Visit Site'),
    beat(1859,'effect','The production thumbnail opens into portrait','The bud inside the same green rectangle','extend',1877,1872),
    beat(1884,'result','The working page in a narrow viewport','The same flower and slider','reframe',1885,1905,'Live site'),
    beat(1927,'action','Open the lotus past the edge of the page','The visitor moves the handle','blossom',1992,2013,'Live interaction'),
    beat(2042,'effect','The waterline reaches the wide layout','The stem and the vertical green edges','spread',2117,2079),
    beat(2118,'action','Close the flower and open it again','The range and the original bud','scrub',2184,2193,'Live interaction'),
    beat(2265,'action','Drag the bloom to see it from above','The center of the flower','orbit',2328,2343,'Live interaction'),
    beat(2353,'effect','The botanical print returns','The exact overhead contour','impress',2354,2368),
    beat(2381,'effect','The two semicircles unwind along a diagonal','The radial order of every petal','unwind',2420,2447),
    beat(2470,'brand','The original petal edges uncover v0','The diagonal and the stroke in the zero','part',STILL,2634),
]

def point(f,x,y):
    if not 0<=f<LENGTH or not 0<=x<1920 or not 0<=y<1080:raise ValueError((f,x,y))
    return [int(f),round(x),round(y)]

def contacts():
    width,_,_=layout(1990)
    return [
        point(61,*TARGET),
        point(146,1050,540),
        point(362,*submit_pose(362)),
        point(517,912,542),
        point(801,888*SCALE,745*SCALE),
        point(948,371*SCALE,74*SCALE),
        point(994,885*SCALE,747*SCALE),
        point(1182,261*DETAIL_Z,381*DETAIL_Z),
        point(1316,*mechanism(1316)[2:4]),
        point(1365,*mechanism(1365)[2:4]),
        point(1710,PUBLISH_X+1326*PUBLISH_Z,359*PUBLISH_Z),
        point(1796,PUBLISH_X+(1042+136)*PUBLISH_Z,(44+105)*PUBLISH_Z),
        point(1990,960-width*.5,482),
        point(2307,*pointer_orbit(2307)),
        point(2526,1026,540),
    ]

def write(name,items):
    strings=[json.dumps(item,ensure_ascii=False,separators=(',',':')) for item in items]
    (P/name).write_text('[\n  '+',\n  '.join(strings)+'\n]\n',encoding='utf8')

def record():
    assert EDIT[0]['frame']==0 and EDIT[-1]['readable']==STILL
    for item,next_item in zip(EDIT,EDIT[1:]+[dict(frame=LENGTH)]):
        a,b=item['frame'],next_item['frame']
        assert a<b and a<=item['sample']<b and a<=item.get('readable',a)<b
    write('edit.json',EDIT)
    write('details.json',contacts())
    from foley import write_cues
    cues=write_cues()
    print(len(EDIT),'beats',len(cues),'direct sounds',len(contacts()),'native details')
    print(contacts())
if __name__=='__main__':record()
