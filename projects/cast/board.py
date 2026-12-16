"""Small still boards for visual review. Never an animated file or a frame sequence."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))

from atlas import Sheet
from PIL import Image,ImageDraw
import time,math
from opening import opening


def board(name,positions,draw,cols=3,width=464,native=()):
    if len(positions)>24: raise ValueError("Keep the board small")
    guard.budget(ROOT,10)
    path=ROOT/"review"
    path.mkdir(exist_ok=True)
    hh=int(width*9/16)
    gutter=8
    stride=hh+24
    out=Image.new("RGB",(cols*width+(cols+1)*gutter,math.ceil(len(positions)/cols)*stride+gutter),(53,53,54))
    labels=ImageDraw.Draw(out)
    s=Sheet(width,hh)
    times=[]
    for i,f in enumerate(positions):
        c=s.start()
        start=time.perf_counter()
        draw(c,f)
        pic=s.image()
        times.append(round(1000*(time.perf_counter()-start),1))
        x,y=gutter+(i%cols)*(width+gutter),gutter+stride*(i//cols)
        out.paste(pic,(x,y))
        labels.text((x+1,y+hh+2),f"{f}  ·  {f/60:.2f}",fill=(200,201,204))
    out.save(path/(name+".jpg"),quality=94,subsampling=0)
    print(name,len(positions),"ms",times,flush=True)
    if native:
        s=Sheet()
        for f in native:
            c=s.start()
            start=time.perf_counter()
            draw(c,f)
            s.finish()
            print("native",f,round(1000*(time.perf_counter()-start),1),flush=True)
            s.save("review/"+name+"-"+str(f)+".png")


if __name__=="__main__":
    if sys.argv[1]=="opening":
        board("open1",[0,9,24,53,87,94,99,104,116,128,142,148,151,157,191,236,255,276],opening,native=[18,105,193])
    elif sys.argv[1]=="shorten":
        from shorten import start
        board("open2",[79,85,89,92,94,96,98,101,104,108,116,132,142,148,151,154,158,177,236,241,247],start,native=[92,99])
    elif sys.argv[1]=="controls":
        from ray import study
        from shorten import start
        board("open3",[84,89,92,95,101,108,119,150,248],start,3,384)
        board("controls",range(6),study,2,720,native=[1,5])
    elif sys.argv[1]=="commands":
        from commands import scene
        board("actions1",[291,308,318,330,341,352,374,396,406,423,452,484,516,552,582,604,626,647,663,677,711,739,767,851],scene,4,392,native=[372,564,648,734])
    elif sys.argv[1]=="voices":
        from stringvoice import tone
        from ink import label,UI_CAPTION
        def collection(c,f):
            for i,option in enumerate(("chord","line","fold")):
                k=1.65
                c.save()
                c.scale(k,1)
                tone(c,195,180+360*i,1,f,option=option)
                c.restore()
                label(c,option,48,70,180+360*i,0xCECECE,UI_CAPTION)
        board("voices",[670,688,699,704,714,723,733,746,761,798,818,837],collection,3,436)
    elif sys.argv[1]=="memory":
        from memory import memory
        board("memory1",[670,710,724,807,852,881,902,919,933,954,977,1001,1020,1046,1054,1114,1145,1156,1166,1191,1214,1226,1237,1269],memory,4,392,native=[721,928,979,1171])
    elif sys.argv[1]=="editor":
        from editor import assignment
        board("editor1",[1145,1157,1164,1171,1287,1300,1325,1348,1371,1387,1418,1428,1445,1469,1484,1499],assignment,4,392,native=[1325,1444,1499])
        board("editor2",[1360,1370,1379,1387,1418,1438,1453,1499],lambda c,t:assignment(c,t,"B"),4,392)
    elif sys.argv[1]=="detach":
        from editor import assignment
        board("editor3",[1296,1320,1353,1359,1367,1371,1375,1379,1384,1390,1419,1437,1448,1455,1459,1463,1468,1476,1498,1505],assignment,4,392,native=[1374,1441,1498])
        board("editor4",[1446,1457,1463,1475,1498,1505],lambda c,t:assignment(c,t,"D"),3,392)
    elif sys.argv[1]=="holes":
        from plates import blank
        board("blank1",[1498,1503,1509,1514,1523,1558,1579,1587,1595,1604,1612,1622,1632,1642,1652,1662,1669,1685,1700,1722],blank,4,392,native=[1558,1642,1700])
        board("blank2",[1482,1506,1525,1631,1641,1651,1661,1671,1681,1691,1701,1711],lambda c,t:blank(c,t,"B","D"),4,392,native=[1651])
    elif sys.argv[1]=="ink":
        from flow import study
        span=[1912,1922,1925,1927,1929,1931,1932,1933,1935,1937,1940,1945]
        for j,tech in enumerate(("grid","column","rake")):
            board("ink"+str(j+1),span if not j else [1927,1929,1931,1932,1934,1936],lambda c,t:study(c,t,False,tech),3,454,native=[1930,1934] if not j else [1930])
    elif sys.argv[1]=="counter":
        from counter import study
        span=[1922,1924,1926,1927,1928,1929,1930,1931,1932,1933,1935,1937,1940,1944,2388]
        board("counter1",span,lambda c,t:study(c,t,t>2200),3,436,native=[1928,1931,1933,1935])
        board("counter2",[1928,1930,1931,1932,1934,1936],lambda c,t:study(c,t,False,"print"),3,436)
    elif sys.argv[1]=="bend":
        from counter import study
        span=[1926,1927,1928,1929,1930,1931,1932,1933,1934,1935,1936,1937,1939,2368,2373,2378]
        board("bend1",span,lambda c,t:study(c,t,t>2200,"bend"),4,392,native=[1929,1932,1934,1936])
        board("bend2",[1928,1929,1930,1931,1932,1933,1935,1937],lambda c,t:study(c,t,False,"unroll"),4,392,native=[1933,1935])
    elif sys.argv[1]=="gel":
        from flow import study
        span=[1922,1924,1926,1927,1928,1929,1930,1931,1932,1933,1934,1935,1936,1937,1939,1943]
        board("gel1",span,lambda c,t:study(c,t,False,"smear"),4,392,native=[1930,1933,1935])
        board("gel2",[1926,1928,1929,1930,1932,1933,1935,1937],lambda c,t:study(c,t,False,"pool"),4,392,native=[1933])
    elif sys.argv[1]=="press":
        from counter import study
        span=[1922,1925,1927,1928,1929,1930,1931,1932,1933,1934,1935,1937,1942,2368,2373,2379]
        board("press1",span,lambda c,t:study(c,t,t>2200,"pressed"),4,392,native=[1929,1931,1933,1935])
        board("press2",[1928,1929,1930,1931,1932,1933,1935,1937],lambda c,t:study(c,t,False,"ink"),4,392,native=[1933])
        board("press3",[1928,1929,1930,1931,1932,1933,1935,1937],lambda c,t:study(c,t,False,"curve"),4,392,native=[1933])
    elif sys.argv[1]=="answer":
        from invite import opening_answer
        span=[1726,1739,1748,1752,1757,1764,1778,1822,1840,1844,1849,1856,1864,1870,1874,1878,1882,1896,1903,1912,1922,1928,1933,1947]
        board("answer1",span,lambda c,t:opening_answer(c,t,"soft"),4,392,native=[1754,1846,1874,1928,1933,1947])
    elif sys.argv[1]=="reuse":
        from again import reuse
        span=[2035,2053,2063,2064,2072,2081,2102,2147,2166,2197,2227,2246,2251,2257,2263,2270,2288,2297,2318,2339,2357,2367,2380,2445]
        board("reuse1",span,reuse,4,392,native=[2063,2166,2256,2267,2357,2445])
    elif sys.argv[1]=="end":
        from last import signature_film
        board("end1",[2050,2055,2064,2242,2246,2249,2253,2256,2258,2261,2265,2275,2476,2491,2497,2502,2509,2519,2529,2554],signature_film,4,392,native=[2054,2254,2509])
        span=[2560,2566,2570,2572,2574,2576,2578,2580,2583,2586,2589,2590]
        board("turn1",span,signature_film,4,392,native=[2576,2589,2590])
        board("turn2",span,lambda c,t:signature_film(c,t,end="slip"),4,392)
    elif sys.argv[1]=="endings":
        from last import signature_film
        span=[2560,2569,2572,2574,2575,2576,2577,2578,2580,2583,2588,2590]
        for j,opt in enumerate(("reveal","drop","exchange")):
            board("turn"+str(3+j),span,lambda c,t:signature_film(c,t,end=opt),4,344)
    elif sys.argv[1]=="phrases":
        from last import signature_film
        span=[0,24,80,87,108,124,154,166,224,234,244,258,292,319,331,339,346,363,379,398,405,416,436,473]
        board("speech1",span,signature_film,4,352)
        span=[493,521,552,578,604,625,647,681,745,767,813,878,910,940,978,1018,1032,1053,1080,1135,1175,1218,1239,1275]
        board("speech2",span,signature_film,4,352)
    elif sys.argv[1]=="proofread":
        from last import signature_film
        board("speech3",[322,327,331,335,339,343,346,349,352,355,369,391,392,396,400,407,1214,1226,1235,1239,1242,1245,1248,1254],signature_film,4,392,native=[343,351,398,1239,1246])
    elif sys.argv[1]=="paper":
        from plates import paper
        span=[1580,1593,1604,1612,1619,1625,1629,1632,1635,1640,1644,1648,1654,1662,1667,1671,1680,1695,1706,1720]
        board("paper1",span,lambda c,t:paper(c,t,"A","C"),4,392,native=[1629,1635,1642,1654,1663])
    elif sys.argv[1]=="cuts":
        from cuts import triple
        from testink import Proof
        from last import signature_film
        for key in ("light","punch","plain"):
            board("cuts-"+key,[78,84,88,91,94,97,100,103,106,109,113,116,119,122,126],lambda c,t:triple(c,t,key),5,288,native=[92,100] if key=="light" else [])
        board("flowing",[342,345,347,950,960,971,995,998,1000,1003,1009,1146,1149,1152,1156,1159,1163,1165,1168,1174],signature_film,5,320)
        print(Proof().test([(330,355),(991,1015),(1146,1180)]),flush=True)
    elif sys.argv[1]=="register":
        from compare_controls import compare
        from last import signature_film
        compare()
        board("register",[346,350,358,403,405,1268,1340,1371,1383,1443,1450,1460,1473,1491,
                         1498,1503,1510,1524,1539,1572,1590,1600,1644,1668],
              lambda c,t:signature_film(c,t,mode="leaflet"),4,336,[1371,1383,1503])
    else:
        raise ValueError(sys.argv[1])
