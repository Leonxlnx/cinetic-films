"""Contact prints of selected single exposures. No animation and no loop output."""
from ink import *
def sheet(name,fn,frames,cols=3,width=424,quality=95,overlay=True):
    gated()
    gap=5
    header=25 if overlay else 0
    h=round(width*H/W)
    rows=ceil(len(frames)/cols)
    canvas=sk.Surface((width+gap)*cols+gap,(h+header+gap)*rows+gap)
    paintout=canvas.getCanvas()
    paintout.clear(color(0x25251F))
    for k,item in enumerate(frames):
        if k%4==0:pulse()
        f=item[0] if isinstance(item,tuple) else item
        tag=item[1] if isinstance(item,tuple) else str(f)
        temp=Board(width)
        fn(temp.c,f)
        picture=temp.surface.makeImageSnapshot()
        x=(k%cols)*(width+gap)+gap
        y=(k//cols)*(h+header+gap)+gap
        paintout.drawImage(picture,x,y)
        if overlay:label(paintout,tag,13.,x+3.,y+h+14.,LITE)
    dest='proofs/'+name+'.jpg'
    canvas.makeImageSnapshot().save(dest,sk.kJPEG,quality)
    print(pulse(),dest,flush=True)
def intro_sheet():
    from intro import intro
    sheet('pull-a',intro,[0,4,8,12,24,41,46,49,53,56,61,65,71,81,91,97,102,111,118,127,136,140,144,148],4,405)
    sheet('pull-b',intro,[151,154,158,166,174,181,189,196,199,204,208,211,216,222,228,234,258,268,274,279,282,287,290,295],4,405)
def impact_sheet():
    from wetland import wet
    sheet('pressure-a',wet,[2020,2031,2034,2035,2036,2037,2038,2040,2044,2048,2056,2067,2075,2085,2093,2100],4,428)
def request_sheet():
    from request import ask
    sheet('ask-a',ask,[296,302,306,309,313,316,320,324,329,334,336,353,371,386,393,401,409,417,451,479,483,489,494,498],4,405)
def gather_sheet():
    from intro import intro
    from source import first
    sheet('cut-open',intro,[0,3,7,12,35,41,46,49,51,54,57,59,61,64,69,151],4,310)
    sheet('cut-ask',first,[296,306,313,319,324,329,353,371,386,393,401,409,417,451,479,483,489,494,498,503],4,310)
    sheet('cut-files',first,[508,513,518,524,533,541,557,570,582,590,593,599,604,611,620,633,649,660,667,674,681,689,700,716],4,340)
    sheet('cut-jump',first,[721,734,746,761,770,788,804,820,834,849,865,883],3,414)
def question_sheet():
    from question import ask_height
    sheet('cut-height',ask_height,[903,907,912,918,923,931,940,952,960,973,997,1010,1019,1020,1025,1026,1033,1044,1054,1064],4,326)
    sheet('cut-tab',ask_height,[1073,1087,1094,1104,1114,1128,1136,1140,1148,1155,1160,1177,1214,1236,1237,1249,1259,1260,1268,1281,1297,1306,1308,1309],4,321)
def design_sheet():
    from design import present
    sheet('cut-eye',present,[1311,1316,1320,1325,1330,1344,1356,1370,1383,1398,1411,1427,1438,1440,1448,1457,1463,1477,1494,1503],4,323)
    sheet('cut-element',present,[1509,1518,1531,1540,1548,1556,1558,1567,1578,1582,1591,1601,1628,1631,1638,1648],4,341)
    sheet('cut-paint-request',present,[1655,1660,1664,1670,1682,1711,1740,1749,1756,1763,1770,1778,1785,1793,1815,1832,1835,1839,1841,1845],4,328)
def conditional_sheet():
    from conditional import volume
    sheet('cut-branch',volume,[1846,1850,1854,1857,1862,1867,1872,1881,1888,1898,1904,1920,1945,1946,1956,1965,1967,1971,1978,1984],4,337)
    sheet('cut-contact',volume,[1989,1995,1999,2003,2009,2013,2015,2018,2020,2027,2031,2033,2034,2035,2036,2037,2038,2042,2055,2075],4,337)
def keep_sheet():
    from keep import review
    sheet('cut-strip',review,[2076,2084,2093,2098,2102,2107,2109,2111,2114,2118,2120,2124,2128,2132,2133,2138],4,346)
    sheet('cut-approval',review,[2142,2153,2159,2165,2176,2191,2225,2259,2263,2265,2276,2316,2348,2351,2357,2371],4,331)
def sign_sheet():
    from sign import signed
    sheet('cut-next',signed,[2376,2381,2386,2391,2394,2399,2403,2407,2414,2422,2430,2444,2458,2476,2491,2508],4,332)
    sheet('cut-mark',signed,[2511,2515,2518,2521,2525,2529,2534,2538,2540,2542,2545,2551,2559,2565,2571,2577,2583,2587,2591,2592],4,337)
def glaze_sheet():
    import wet
    wet.main('glaze')
    import wetland
    base=wetland.sheetmesh
    wetland.sheetmesh=lambda c,t:base(c,t,'wet-glaze')
    b=Board(1460)
    wetland.wet(b.c,2056)
    b.save('proofs/impact-glaze.jpg')
    impact_sheet()
if __name__=="__main__":
    for cue in sys.argv[1:] or ['intro']:globals()[cue+'_sheet']()
