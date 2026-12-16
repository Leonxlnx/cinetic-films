"""Apply editorial decisions made after the full 60 Hz preview. Run once."""
from pathlib import Path
import os
os.chdir(Path(__file__).parent)
def change(n,*pairs):
    p=Path(n)
    v=p.read_text(encoding="utf-8-sig")
    for a,b in pairs:
        assert v.count(a)==1,(n,a)
        v=v.replace(a,b)
    p.write_text(v,encoding="utf-8",newline="\n")
change('guide.py',
 ("293,'Web search')","293,'Web search',read_until=488)"),
 ("374,'Cited answers')","374,'Cited answers',read_until=495)"),
 ("'expand',524,577,'Supporting sources')","'expand',525,577,'Supporting sources',read_until=648)"),
 ("beat(608,'copy','The cited sentence leaves the page','the highlighted quotation','release',625,632)","beat(608,'effect','The same quotation leaves the page','the highlighted quotation','release',None,632)"),
 ("'drain',744,765)","'drain',744,765,read_until=819)"),
 ("1568,'Inline 3D explanation')","1568,'Inline 3D explanation',read_until=1637)"),
 ("1670,'Generated thickness control')","1670,'Generated thickness control',read_until=1804)"),
 ("1838,'Inline 3D explanation')","1838,'Inline 3D explanation',read_until=1903)"),
 ("'invert',2085,2159)","'invert',2070,2159)")
)
change('film.py',
 ("617,639,.302,4","617,639,.177,5"),
 (" Exposure(777,791,.327,3,'','draw down'),"," Exposure(777,783,.179,5,'','word through meniscus'),\n Exposure(783,791,.327,3,'','draw down'),"),
 (" Exposure(2063,2079,.227,7,'subject','cross dark edge'),"," Exposure(2063,2065,.227,7,'subject','approach dark edge'),\n Exposure(2065,2075,.139,7,'subject','cross dark edge'),\n Exposure(2075,2079,.227,7,'subject','enter dark patch'),")
)
change('monitor.py',("POSTER=24\nALTERNATES=(24,95,210","POSTER=92\nALTERNATES=(24,92,210"))
note=" In that example, the inline citation and the evidence card both omit the final domain suffix. The film follows that convention with "+chr(96)+"pressbooks.online.ucf"+chr(96)+". The full UCF Pressbooks address is linked below."
change('credits.md',('evidence and citation inspection.','evidence and citation inspection.'+note))
change('README.md',('Clean native frame decoded from that MP4.','Frame 92 decoded from that MP4.'),('fully stationary frame for the ending.','fully stationary frame for the ending. When a reading continues into the next beat, '+chr(96)+'read_until'+chr(96)+' gives the first excluded frame.'))
