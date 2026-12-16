"""Compare geometric registers for the three impressions."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from journal import *
PRESS=0xE42A0B
layouts=[
    [(117,83,387,910),(555,84,1193,326),(564,450,1223,546)],
    [(150,75,349,929),(552,71,1208,341),(545,441,1217,562)],
    [(154,78,349,919),(635,80,1133,326),(614,430,1169,573)],
    [(108,95,278,899),(466,95,1156,316),(719,478,1106,522)],
    [(161,76,290,926),(515,81,1264,329),(526,439,1202,572)],
    [(150,76,371,924),(571,66,1197,332),(569,424,1182,565)],
]
def drawing(c,i):
    c.clear(color(CREAM if i!=3 else 0xFB360B))
    xy=layouts[i]
    colors=[(RUST,RUST,RUST),(SOOT,SOOT,VERMILION),(SOOT,SOOT,SOOT),(CREAM,CREAM,CREAM),(SOOT,VERMILION,SOOT),(RUST,SOOT,SOOT)][i]
    fit(c,mast()[1] if i!=4 else 'I',*xy[0],colors[0])
    fit(c,'came',*xy[1],colors[1],'Roman' if i in (0,5) else 'Italic',-.017)
    fit(c,'here',*xy[2],colors[2],'Italic' if i in (0,3,5) else 'Roman',-.017)
if __name__=='__main__':
    tiles=[]
    for i in range(6):
        surf,c=sheet(512)
        drawing(c,i)
        tiles.append(pixels(surf))
    out=np.full((3*298,2*522,3),23,np.uint8)
    for i,v in enumerate(tiles):
        x=i%2*522;y=i//2*298
        out[y:y+288,x:x+512]=v
    encode(S/'print-set.jpg',out)
