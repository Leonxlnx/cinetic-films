"""Microsoft's Codicons as supplied, with the editor foreground color."""
from letter import *
@lru_cache(120)
def graphic(name,ink):
    svg=(SRC/'codicons'/(name+'.svg')).read_text('utf-8-sig')
    svg=svg.replace('currentColor','#%06x'%ink)
    return sk.SVGDOM.MakeFromStream(sk.MemoryStream(svg.encode('utf8')))
def codicon(c,name,x,y,size,ink=0xCCCCCC,alpha=1.):
    if alpha<=.001:return
    xf(c,x,y,size/16.)
    c.translate(-8.,-8.)
    layer(c,alpha)
    graphic(name,ink).render(c)
    c.restore()
    c.restore()
