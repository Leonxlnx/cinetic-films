"""Compare only the private ordering passage. Never write into the approved edition."""
from pathlib import Path
import sys
EX=Path(__file__).resolve().parent
PROJECT=EX.parent/"earlier" if (EX.parent/"earlier"/"FROZEN.json").exists() else EX.parent
sys.path.insert(0,str(EX.parent.parent))
import guard
guard.gentle()
sys.path.insert(0,str(PROJECT))
sys.path.insert(0,str(EX))

from order import draw,PAIRS
from atlas import Sheet
from PIL import Image,ImageDraw,ImageFont
import json

VARIANTS=("approved","margin","couplet","copied","first")
SAMPLES=(1583,1595,1608,1637,1667,1693,1720,1749)
PROBES=(1573,1578,1581,1584,1586,1589,1591,1593,1595,1597,1599,1601,1604,1611,1616,1626)
TRANSPORT=(1628,1630,1632,1634,1636,1638,1640,1642,1644,1646,1648,1650,1652,1654,1656,1663)
SALUTE=(1653,1657,1660,1661,1663,1664,1665,1666,1667,1668,1670,1672,1674,1676,1678,1680)


def sheet(title,rows,width=328,start=0,stop=1080,native=False):
    guard.budget(EX,10)
    r=1920 if native else 960
    camera=Sheet(r,r*9//16)
    xmul=r/1920
    height=round(width*(stop-start)/1920)
    bg=(51,51,54)
    label=(245,244,241)
    col=max(len(row) for row in rows)
    panel=Image.new("RGB",((width+7)*col+7,(height+29)*len(rows)+7),bg)
    letters=ImageDraw.Draw(panel)
    font=ImageFont.truetype(str(PROJECT/"assets"/"Inter.ttf"),14)
    for i,row in enumerate(rows):
        guard.budget(EX,10)
        for j,(key,f) in enumerate(row):
            a=camera.start()
            draw(a,f,key)
            image=camera.image().crop((0,round(start*xmul),r,round(stop*xmul)))
            pic=image.resize((width,height),Image.Resampling.LANCZOS)
            x,y=7+j*(width+7),7+i*(height+29)
            panel.paste(pic,(x,y))
            letters.text((x+4,y+height+3),f"{key}    {f}",font=font,fill=label)
    panel.save(EX/(title+".png"))
    print(title,len(rows)*col,"positions",flush=True)


def pose(key,frames,n=4):
    return [[(key,k) for k in frames[i:i+n]] for i in range(0,len(frames),n)]


def initial():
    sheet("types",[[(key,k) for k in (1609,1637,1679,1720)] for key in VARIANTS],408)
    sheet("salute",pose("first",SALUTE),382,0,694)
    sheet("twins",pose("couplet",PROBES),388,337,996)
    sheet("order",pose("margin",PROBES),388,337,996)
    sheet("curl",pose("couplet",TRANSPORT),378)


if __name__=="__main__":
    initial()
