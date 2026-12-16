"""Compact plan mapping editorial language to legibility, zero-based frames."""
from desk import *
PLAN=[]
def beat(frame,kind,label,sample=None,feature=None,copy=None,carry=None):
    item=dict(frame=frame,kind=kind,label=label)
    if sample is not None:item.update(sample=sample)
    if feature:item.update(feature=feature)
    if copy:
        line,role,start,stop=copy
        item.update(line=line,role=role,readable=start,read_until=stop)
    if carry:item['carry']=carry
    PLAN.append(item)
def design():
    PLAN.clear()
    beat(0,'effect','One control opens at its crease',24,carry='the play triangle')
    beat(41,'copy','The sign finds a smaller home in one letter',95,
         copy=('What if play listened back?','question',70,136),carry='the aperture in the p')
    beat(133,'effect','A name inside the aperture',191,
         copy=('In Rive,','product',161,223),carry='the incoming folded edge')
    beat(209,'copy','A curved edge opens the interactive promise',268,
         copy=('design interactive animation','purpose',257,325),carry='the word interactive')
    beat(279,'effect','The pointer finds the split between inter and active',331,carry='the split moves apart')
    beat(334,'copy','The destination appears inside the split',374,
         copy=('for your app.','purpose',346,399),carry='a change in scale')
    beat(395,'product','The play shape is two paths',441,'Edit Vertices',
         ('Start with a play button.','example',415,496))
    beat(455,'action','The control point pulls the tip outward',473,'Edit Vertices')
    beat(493,'product','Two paths have distinct keyframes',540,'Timeline',
         ('Animate the hover.','proof',524,634))
    beat(558,'action','Scrub the timeline to separate the two faces',591,'Timeline')
    beat(631,'copy','Words open on either side of the control',679,
         copy=('Give the press a little punch.','response',662,742),carry='the press target')
    beat(686,'action','Press turns the seam into two pause bars',709,'Button states')
    beat(744,'effect','Both bars become state nodes',788,
         copy=('Connect the states','proof',768,809),carry='the edge crossing Connect')
    beat(809,'action','The pointer pulls the letters into a transition',838,'State Machine')
    beat(847,'product','The connection registers and the condition enters',892,'State Machine',
         ('in Rive’s State Machine.','feature',867,1016),carry='the blue chevron')
    beat(923,'result','Hover opens the two faces',963,'State Machine')
    beat(982,'result','Press changes the live pose',1018,'State Machine',carry='the two stems')
    beat(1036,'effect','The surfaces fill the frame',1096,
         copy=('Now let the song','invitation',1062,1127),carry='the two colored stems')
    beat(1122,'copy','Two stems turn into two letters',1178,
         copy=('play the button.','payoff',1155,1198),carry='play and the two stems in button')
    beat(1194,'product','Play briefly joins the two stems as the inspector enters',1254,'Data Binding',
         ('With Data Binding,','feature',1215,1273))
    beat(1274,'action','Open the app property list',1313,'Data Binding',
         ('your app supplies the audio levels.','source',1290,1380))
    beat(1329,'result','The selected property starts feeding the bound value',1349,'Data Binding')
    beat(1391,'result','The low band drives width at the outer edges',1454,'Data Binding',
         ('The bass pushes out.','proof',1431,1543))
    beat(1471,'effect','A warm surface crosses the ink',1540,carry='the moving silhouette')
    beat(1553,'result','The high band opens an inward notch',1588,'Data Binding',
         ('The highs pinch in.','proof',1573,1709))
    beat(1627,'effect','The notch frames the phrase',1675,carry='the waist of each bar')
    beat(1718,'copy','Return to the working control',1761,
         copy=('And when you hit pause?','question',1758,1954),carry='the moving pause faces')
    beat(1792,'action','Approach the moving button',1873,'Button states')
    beat(1911,'result','One bar of real silence',1941,'Button states')
    beat(1952,'effect','The h becomes an uppercase H while three letters stay',1987,
         copy=('Hit play.','invitation',1974,2040),carry='the solid play sign')
    beat(1998,'result','Audio resumes and shapes the control again',2010,'Data Binding')
    beat(2073,'effect','The left face opens to a warm field',2132,
         copy=('Your animation','benefit',2102,2291),carry='the left face')
    beat(2147,'effect','A curved transition links the two states',2215,
         copy=('and its logic','benefit',2188,2289),carry='the right edge')
    beat(2269,'effect','The full design folds into the extension',2322,carry='the stem of the lowercase r')
    beat(2330,'copy','One lowercase extension holds both parts',2358,
         copy=('ship in one .riv file.','delivery',2349,2499),carry='the lowercase extension')
    beat(2364,'effect','The two pause surfaces pinch the r and i on the treble',2369,carry='the shoulders of the two stems')
    beat(2400,'effect','The bass opens the stems and pushes the words apart',2440,carry='the spacing around .riv')
    beat(2476,'effect','A last pinch resolves into the original letter outlines',2488,carry='the shared i and v')
    beat(2491,'effect','The file extension opens on the last chord',2519,carry='the i and v')
    beat(2555,'brand','The shared letters settle on the editorial name',2631,
         copy=('Rive','signature',2603,2700))
    save(D/'edit.json',PLAN)
    # Native coordinates at the questions a frame inspection should answer.
    save(D/'details.json',[
      [64,656,541],[151,950,541],[328,829,541],[472,1193,689],[589,1299,729],
      [697,1032,562],[827,769,541],[864,1559,583],[1153,1311,514],[1349,1640,478],
      [1540,1025,542],[1918,995,642],[1964,991,158],[2440,1230,516],[2575,1010,530]])
    return PLAN
if __name__=='__main__':design()
