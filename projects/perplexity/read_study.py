from machine import *
p=P/'bridge_read.py'
x=p.read_text(encoding="utf-8-sig")
if 'read-first' not in x:
    x=x.replace("SAMPLE=[",'''SAMPLE=[
 Window('read-first',254,718,1280,152,(520,522,523,524,525,526,527,528,529,530,532,538),2,775),
 Window('read-move',156,434,1612,420,(606,609,613,617,619,621,624,625,629,634),2,784),
 Window('read-last',125,437,1670,180,(638,640,641,642,643,644,645,646,647,648,649,650),2,810),
 Window('watch-inversion',558,148,950,380,tuple(range(2063,2075)),2,662),
 Window('watch-arrival',472,358,974,272,(2075,2079,2084,2088,2093,2107,2120,2198),2,648),''')
    p.write_text(x,encoding="utf-8")
p=P/'guide.py'
x=p.read_text(encoding="utf-8-sig")
if 'read_until' not in x:
    x=x.replace('motion,readable,sample,feature=None):','motion,readable,sample,feature=None,read_until=None):')
    x=x.replace("    if feature:data['feature']=feature","""    if feature:data['feature']=feature
    if readable is None:data.pop('readable')
    if read_until is not None:
        assert readable is not None and readable<read_until<=2700
        data['read_until']=read_until""")
    x=x.replace("        assert b['frame']<=b['readable']<end,b","""        if 'readable' in b:
            assert b['frame']<=b['readable']<end,b
            assert b['readable']<b.get('read_until',end)<=2700,b""")
    p.write_text(x,encoding='utf-8')
