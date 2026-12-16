"""Editorial beat labels, pointer registration and decoded-picture inspection points."""
from camera import *
import opening,lift,lookup,pair,capture,lower,buttons,entry
HOME='New Tab shortcuts'
PIP='Picture-in-Picture'
SIDE_TABS='Vertical tabs'
GROUP='Tab groups'
LANG='Translations'
SPLIT='Split View'
SHOT='Firefox Screenshots'
# Authored picture beats. Context includes the task on the web itself.
spans=[
 (0,'product','Firefox on a custom New Tab',HOME,23),
 (47,'action','The pointer reaches Dive films',HOME,80),
 (88,'product','The shortcut icon becomes the live tab icon',HOME,97),
 (110,'result','Name this jelly in a film from the Marianas',HOME,159),
 (218,'context','A closer look at the two lengths of tentacles','',247),
 (298,'product','The angle changes while the video control appears',PIP,320),
 (333,'action','Pop out this video',PIP,375),
 (384,'action','The playing area leaves the page',PIP,414),
 (433,'result','An independent player remains live',PIP,450),
 (465,'action','Right-click the toolbar',SIDE_TABS,490),
 (516,'action','Turn on Vertical Tabs',SIDE_TABS,559),
 (573,'action','Move the same favicons and pages around the corner',SIDE_TABS,617),
 (645,'result','The row becomes a sidebar',SIDE_TABS,655),
 (666,'action','Expand Field guides',GROUP,681),
 (708,'action','Choose Ocean zones',GROUP,730),
 (749,'context','Descend into the water column','',778),
 (782,'result','3,700 metres lies in the midnight zone',PIP,823),
 (863,'action','Rule out the colonial siphonophore',GROUP,882),
 (917,'action','A different red jelly appears beside the film',GROUP,961),
 (970,'action','Choose a French reference plate',GROUP,1016),
 (1047,'action','Reach the address bar translation action',LANG,1118),
 (1134,'product','Choose French to English',LANG,1184),
 (1210,'action','Translate the current page',LANG,1252),
 (1262,'product','Return to the French heading',LANG,1278),
 (1284,'effect','Replace only the ink of the headline','',1290),
 (1296,'result','Read the English labels and title',LANG,1324),
 (1351,'action','Back to tab',PIP,1419),
 (1429,'result','The real bell returns beneath the player',PIP,1438),
 (1460,'action','Collapse the sidebar',SIDE_TABS,1494),
 (1519,'action','Open the tab menu',SPLIT,1559),
 (1573,'action','Add Split View',SPLIT,1618),
 (1627,'action','Open the tab picker in the second pane',SPLIT,1663),
 (1689,'action','Choose the translated field guide',SPLIT,1706),
 (1722,'result','The two sites share one window',SPLIT,1749),
 (1757,'action','Drag the divider and release it',SPLIT,1789),
 (1800,'context','Focus on the live bell','',1827),
 (1830,'context','The guide identifies red canals and yellow spots','',1842),
 (1883,'result','Compare the crooked tips at equal scale',SPLIT,1902),
 (1927,'action','Pause the film in the left pane',SPLIT,1938),
 (1958,'action','Follow the pointer between the crooked tentacles',SPLIT,1981),
 (1991,'action','Ask the right page to reveal the genus',SPLIT,2014),
 (2023,'result','The answer is Crossota',SPLIT,2050),
 (2096,'action','Frame the field plate for capture',SHOT,2107),
 (2114,'action','Choose the toolbar camera',SHOT,2150),
 (2155,'product','Firefox offers a visible area or a full page',SHOT,2174),
 (2181,'action','Position the crosshair for a custom area',SHOT,2193),
 (2202,'action','Drag diagonally to select the plate',SHOT,2237),
 (2265,'result','A square selection surrounds the entire plate',SHOT,2274),
 (2284,'action','Copy the selection to the clipboard',SHOT,2355),
 (2367,'action','Open the Dive log tab',SIDE_TABS,2396),
 (2406,'context','Find the actual dive on the chart','',2424),
 (2446,'action','Put the insertion point in a field note',SHOT,2460),
 (2475,'action','Paste the capture into the entry',SHOT,2482),
 (2489,'result','The same plate sits at the end of the dive track',SHOT,2545),
 (2616,'brand','Firefox','',2648)]
def timeline():
    data=[dict(frame=f,kind=k,label=text,feature=p,sample=s) for f,k,text,p,s in spans]
    (ROOT/'edit.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
def where(rail,f,point):
    s,c=canvas(2,2)
    if rail is not None:mount(c,rail(f))
    x,y=project(c,*point)
    return [int(f),int(round(x)),int(round(y))]
def inspect_points():
    return [
     where(opening.favicon,90,(27,23)),
     where(lift.eye,380,lift.MOUSE_CONTACT),
     where(lift.eye,415,(866,446)),
     where(lift.eye,567,lift.SELECT),
     where(lift.turn,615,(127,113)),
     where(lift.survey,802,(533,417)),
     where(lookup.tabs,1128,lookup.TRANS_CTL),
     where(lookup.paper_rafter,1290,(969,268)),
     where(lookup.mezzanine,1426,(31,31)),
     where(pair.restored,1620,pair.ROW),
     where(pair.real,1789,(LEFT_DIVIDER(1789),376)),
     [1830,972,484],
     where(lower.track,2018,pair.REVEAL),
     where(capture.drag,2361,capture.CMD),
     where(entry.route_cam,2485,(910,322)),
    ]
def LEFT_DIVIDER(t):return pair.LEFT+pair.divider(t)+pair.GAP/2
def record():
    timeline()
    pts=inspect_points()
    (ROOT/'details.json').write_text(json.dumps(pts),encoding='utf-8')
    print(pts)
if __name__=='__main__':record()

