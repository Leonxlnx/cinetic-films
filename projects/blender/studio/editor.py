"""Measured, animated Blender 5.2 Layout components. No captured interface.
Coordinates in each editor are their own native UI pixels before the edit."""
from __future__ import annotations
from dataclasses import dataclass, replace
from pathlib import Path
from functools import lru_cache
import math, re, json, colorsys
import skia as sk
import numpy as np
from letters import ROOT,DATA,S,draw as txt,width,ink,color
from optics import Pose

ACTIVE='4772B3'
PRIMARY='E6E6E6'
GREY='303030'
PANEL='3D3D3D'
DARK='1D1D1D'
LIGHT='D5D5D5'
ORANGE='FFA028'
OBJECT='DF9945'
MESH='42D0AD'
SELECT='FF8500'
NUMBER='545454'
TRIM='181818'
COOL='6396F5'
YELLOW='FFB825'

def rect(x,y,w,h):return sk.Rect.MakeXYWH(x,y,w,h)
def rr(x,y,w,h,r=3):return sk.RRect.MakeRectXY(rect(x,y,w,h),r,r)
@lru_cache(maxsize=600)
def paint(col):return ink(col)
@lru_cache(maxsize=400)
def line_paint(col,w=1):
    return sk.Paint(AntiAlias=True,Color=color(col),Style=sk.Paint.kStroke_Style,StrokeWidth=w,
                    StrokeCap=sk.Paint.kRound_Cap,StrokeJoin=sk.Paint.kRound_Join)
def box(c,x,y,w,h,col,r=0,border=None,bw=1):
    if w<.001 or h<.001:return
    q=rect(x,y,w,h)
    if col is not None:
        if r:c.drawRoundRect(q,r,r,paint(col))
        else:c.drawRect(q,paint(col))
    if border is not None:
        if r:c.drawRoundRect(q,r,r,line_paint(border,bw))
        else:c.drawRect(q,line_paint(border,bw))
def dot(c,x,y,r,col,border=None,w=1):
    if col is not None:c.drawCircle(float(x),float(y),max(0,r),paint(col))
    if border:c.drawCircle(float(x),float(y),max(0,r),line_paint(border,w))
def line(c,x,y,a,b,col,w=1):
    c.drawLine(float(x),float(y),float(a),float(b),line_paint(col,w))
def poly(c,points,col,border=None,w=1):
    points=list(points)
    p=sk.Path().moveTo(*points[0])
    for q in points[1:]:p.lineTo(*q)
    p.close()
    if col:c.drawPath(p,paint(col))
    if border:c.drawPath(p,line_paint(border,w))
def path(c,points,col,w=1):
    p=sk.Path().moveTo(*points[0])
    for q in points[1:]:p.lineTo(*q)
    c.drawPath(p,line_paint(col,w))
def down(c,x,y,d=3,col=LIGHT,angle=0,w=1.15):
    c.save();c.translate(x,y);c.rotate(angle)
    path(c,[(-d,-.44*d),(0,.48*d),(d,-.44*d)],col,w)
    c.restore()
def tiny(c,x,y,k=2.7,col='CACACA',angle=0):
    c.save();c.translate(x,y);c.rotate(angle)
    poly(c,[(-k,-k*.68),(k,-k*.68),(0,k*.73)],col)
    c.restore()
def panel(c,x,y,w,h,body=PANEL,r=4,edge='484848'):
    box(c,x,y,w,h,body,r,edge,.75)
def inset(c,x,y,w,h,body='282828',r=3):
    box(c,x,y+.55,w,h,'2AFFFFFF',r)
    box(c,x,y,w,h,body,r,'353535',.88)
def dist(a,b):return math.hypot(a[0]-b[0],a[1]-b[1])
def start(c,x=0,y=0,z=1):
    c.save();c.translate(x,y);c.scale(z,z)
def finish(c):c.restore()
def clip(c,x,y,w,h,r=0):
    c.save()
    if r:c.clipRRect(rr(x,y,w,h,r),doAntiAlias=True)
    else:c.clipRect(rect(x,y,w,h))
def shadow(c,x,y,w,h,r=4,blur=4,col='6C000000',dy=3):
    p=ink(col);p.setMaskFilter(sk.MaskFilter.MakeBlur(sk.kNormal_BlurStyle,blur))
    c.drawRoundRect(rect(x,y+dy,w,h),r,r,p)
def search(c,x,y,w=100,word='Search'):
    inset(c,x,y,w,19,DARK)
    dot(c,x+9,y+8.1,4.7,None,'CACACA',1.2)
    line(c,x+5.4,y+11.5,x+1.6,y+15.3,'CACACA',1.1)
    txt(c,word,x+23,y+9.4,11.3,'919191')
def label(c,x,y,t,h=11.6,col=PRIMARY,align=0):
    return txt(c,t,x,y,h,col,410,align)
def row(c,x,y,items,sz=11.6,pad=14,col=PRIMARY):
    for t in items:
        x+=label(c,x,y,t,sz,col)+pad
    return x

@lru_cache(maxsize=380)
def symbol(key,col):
    svg=(S/'icons'/(key+'.svg')).read_text(encoding='utf-8-sig')
    svg=svg.replace('fill="fff"','fill="#fff"')
    if col and col.lower()!='ffffff':
        svg=re.sub(r'#(?:ffffff|fff)\b','#'+col,svg,flags=re.I)
    dom=sk.SVGDOM.MakeFromStream(sk.MemoryStream(svg.encode()))
    if dom is None:
        # Some compressed SVG path grammar in the upstream collection
        # needs explicit separators for Skia's older path parser.
        from fontTools.svgLib.path import parse_path
        from fontTools.pens.svgPathPen import SVGPathPen
        def expand(m):
            pen=SVGPathPen(None)
            parse_path(m.group(1),pen)
            return ' d="'+pen.getCommands()+'"'
        svg=re.sub(r'\sd="([^"]+)"',expand,svg)
        dom=sk.SVGDOM.MakeFromStream(sk.MemoryStream(svg.encode()))
    if dom is None:raise ValueError(key)
    size=dom.containerSize()
    return dom,size.width(),size.height()

def icon(c,key,x,y,size=16,col=LIGHT):
    dom,w,h=symbol(key,col)
    sc=size/max(w,h)
    start(c,x-w*.5*sc,y-h*.5*sc,sc)
    dom.render(c)
    finish(c)

@lru_cache(maxsize=60)
def tool_pic(key):
    raw=(DATA/'icons'/('ops.'+key+'.dat')).read_bytes()
    if raw[:3]!=b'VCO':raise ValueError(key)
    data=np.frombuffer(raw[8:],dtype='u1')
    v=data[:len(data)//3].reshape(-1,2).astype('f')
    rgba=data[len(data)//3:].reshape(-1,4).astype('u4')
    colors=rgba[:,3]*2**24+rgba[:,0]*2**16+rgba[:,1]*256+rgba[:,2]
    v[:,1]=255-v[:,1]
    vertex=sk.Vertices.MakeCopy(sk.Vertices.kTriangles_VertexMode,[sk.Point(*q) for q in v],None,colors.tolist())
    surf=sk.Surface(192,192)
    cc=surf.getCanvas()
    cc.clear(0);cc.scale(192/255,192/255)
    cc.drawVertices(vertex,paint('FFFFFF'),sk.BlendMode.kDst)
    return surf.makeImageSnapshot().withDefaultMipmaps()

def tool(c,key,x,y,w=31):
    image=tool_pic(key)
    c.drawImageRect(image,rect(x-w*.5,y-w*.5,w,w),
                    sk.SamplingOptions(sk.FilterMode.kLinear,sk.MipmapMode.kLinear))

def btn(c,x,y,key,w=22,arrow=False,on=False,col=None,size=16,h=19):
    inset(c,x,y,w,h,ACTIVE if on else '282828',3)
    icon(c,key,x+(w-(11 if arrow else 0))*.5,y+h*.5,size,col or ('FFFFFF' if on else LIGHT))
    if arrow:down(c,x+w-6,y+h*.5,2.4)

def name_btn(c,x,y,w,word,key=None,on=False):
    inset(c,x,y,w,19,ACTIVE if on else '282828')
    if key:icon(c,key,x+10.6,y+9.5,15)
    label(c,x+(21 if key else 6),y+9.5,word)
    down(c,x+w-7.5,y+9.3,2.65)

def toggle(c,x,y,items,active=0,w=18,h=19,bg='282828'):
    inset(c,x,y,w*len(items),h,bg,3)
    for i,k in enumerate(items):
        if i==active:box(c,x+i*w,y,w,h,ACTIVE,2.2)
        elif i:line(c,x+i*w,y+2,x+i*w,y+h-2,'373737',.7)
        icon(c,k,x+i*w+w*.5,y+h*.5,min(16,w-1),'FFFFFF' if i==active else 'B0B0B0')
def badge(c,x,y,w,txt_,on=False):
    inset(c,x,y,w,18,ACTIVE if on else NUMBER,2.6)
    label(c,x+w*.5,y+9,txt_,11.5,'FFFFFF' if on else PRIMARY,.5)

def number(c,x,y,w,value,key='',fraction=None,active=False,hover=False,h=19,col=None,edge=True,anim=False):
    base=col or ('222222' if active else ('606060' if hover else NUMBER))
    if edge:inset(c,x,y,w,h,base,3.0)
    else:box(c,x,y,w,h,base,1.9)
    if fraction is not None:
        clip(c,x,y,w,h,2.9)
        box(c,x,y,max(0.,w*fraction),h,'537DBE' if hover else ACTIVE)
        finish(c)
    if hover and not active and not key:
        tiny(c,x+6,y+h*.5,2.5,'E1E1E1',90)
        tiny(c,x+w-6,y+h*.5,2.5,'E1E1E1',-90)
    if key:
        label(c,x+9,y+h*.5,key,11.35)
        label(c,x+w-9,y+h*.5,value,11.35,PRIMARY,1)
    else:
        label(c,x+w*.5,y+h*.5,str(value),11.65,'FFFFFF' if active else PRIMARY,.5)
    if anim:dot(c,x+w+10.5,y+h*.5,1.56,'CFCFCF')

def pointer(c,x,y,scale=1,press=0,mode='arrow',angle=0):
    """Tip sits at the sampled hit point even through a zoom or press."""
    start(c,x,y,scale*(1-.055*press));c.rotate(angle)
    if mode=='arrow':
        points=[(0,0),(.04,19.5),(4.85,14.9),(8.64,23.05),(12.48,21.32),(8.78,13.43),(15.73,13.44)]
        p=sk.Path().moveTo(*points[0])
        for a,b in points[1:]:p.lineTo(a,b)
        p.close()
        layer=ink('77000000')
        layer.setMaskFilter(sk.MaskFilter.MakeBlur(sk.BlurStyle.kNormal_BlurStyle,1.15))
        c.save();c.translate(.3,1.35);c.drawPath(p,layer);c.restore()
        c.drawPath(p,paint('FFFFFF'));c.drawPath(p,line_paint('171717',1.20))
    elif mode=='slide':
        for s in (-1,1):
            poly(c,[(s*10.4,0),(s*4,-5.7),(s*4,-1.9),(0,-1.9),(0,1.9),(s*4,1.9),(s*4,5.7)],
                 'FFFFFF','181818',1.0)
    elif mode=='cross':
        line(c,-7,0,7,0,'191919',2.4);line(c,0,-7,0,7,'191919',2.4)
        line(c,-7,0,7,0,'FFFFFF',1.1);line(c,0,-7,0,7,'FFFFFF',1.1)
    elif mode=='dot':
        dot(c,0,0,4.45,'F9F9F9','1B1B1B',.95)
    finish(c)

def gizmo(c,x,y,p,r=32):
    ex,ey,ez=p.axes
    table=[('X','FF3352'),('Y','8BDC00'),('Z','2890FF')]
    axes=[]
    for i,(tag,col) in enumerate(table):
        for s in [-1,1]:axes.append((s*ez[i],s,i,tag,col))
    for depth,sign,i,tag,col in sorted(axes):
        dx=ex[i]*sign*r;dy=-ey[i]*sign*r
        if sign>0:
            line(c,x,y,x+dx,y+dy,col,1.45)
            dot(c,x+dx,y+dy,8.35,col)
            txt(c,tag,x+dx,y+dy,10.8,'212121',510,.5)
        else:
            dot(c,x+dx,y+dy,6.6,'383838',col,.95)
def cursor3d(c,x,y,scale=1):
    start(c,x,y,scale)
    line(c,-15.4,0,15.4,0,'181818',1.3)
    line(c,0,-15.4,0,15.4,'181818',1.3)
    for a in range(-16,17,5):
        line(c,a,0,a+1.83,0,'EBEBEB',.85)
        line(c,0,a,0,a+1.83,'EBEBEB',.85)
    dot(c,0,0,10.05,None,'171717',2.36)
    for i in range(12):
        c.drawArc(rect(-10.,-10.,20.,20.),i*30,30,False,line_paint('F7F7F7' if i%2 else 'E85B54',1.35))
    dot(c,0,0,2.51,ORANGE,'242424',1.)
    finish(c)

def toolstrip(c,x,y,edit=False,selected=0):
    start(c,x,y)
    tools=['generic.select_box','generic.cursor',None,'transform.translate','transform.rotate',
           'transform.resize','transform.transform',None,'gpencil.draw','view3d.ruler',None]
    tools+=['mesh.extrude_region_move','mesh.inset','mesh.bevel'] if edit else ['mesh.primitive_cube_add_gizmo']
    top=0
    for i,t in enumerate(tools):
        if t is None:
            line(c,5,top+3.45,34,top+3.45,'474747',.8);top+=8;continue
        box(c,0,top,38.,33.2,'4772B3' if i==selected else '262626',2.)
        tool(c,t,19,top+16.5,32)
        if i in (0,5,8,11):poly(c,[(33,top+32),(37,top+32),(37,top+28)],'ACAFAF')
        top+=33.2
    finish(c)


def topbar(c,w=1920,space="Layout",highlight="",sub=1):
    box(c,0,0,w,25,'1A1A1A')
    icon(c,'blender',17.5,12.4,16.9)
    x=34
    for word in ('File','Edit','Render','Window','Help'):
        ww=width(word,11.7)
        if highlight==word:box(c,x-7,1,ww+14,21,'545454',3)
        label(c,x,12.6,word,11.7)
        x+=ww+16
    line(c,254,5,254,20,'393939')
    x=263
    for item in ('Layout','Modeling','Sculpting','UV Editing','Texture Paint','Shading','Animation',
                 'Rendering','Compositing','Geometry Nodes','Scripting'):
        ww=width(item,11.6)+19
        if x+ww>w-325:break
        on=space==item
        box(c,x,3,ww-1,21,GREY if on else DARK,2)
        label(c,x+9,13.2,item,11.6,'F3F3F3' if on else '999999');x+=ww
    if x<w-365:icon(c,'add',x+11,13,13,'BDBDBD')
    for xx,key,word in [(w-327,'scene','Scene'),(w-165,'renderlayers','ViewLayer')]:
        inset(c,xx,3,154,19,DARK)
        icon(c,key,xx+11.5,12.4,15)
        down(c,xx+22,12.4,2.4)
        label(c,xx+35,12.4,word,11.4)
        icon(c,'x',xx+143,12.4,13,'7A7A7A')
        icon(c,'unpinned',xx+124,12.4,14,'969696')

def shadebar(c,x,y,selected=1,hover=-1,overlays=True):
    btn(c,x,y,'hide_off',32,True)
    btn(c,x+37,y,'gizmo',33,True,True)
    btn(c,x+75,y,'overlay',33,True,overlays)
    btn(c,x+118,y,'xray',20,False,False,'B6B6B6')
    toggle(c,x+143,y,['shading_wire','shading_solid','shading_texture','shading_rendered'],selected,19)
    if hover>=0:
        xx=x+143+hover*19
        box(c,xx,y,19,19,'33FFFFFF',2)
    inset(c,x+219,y,17,19)
    down(c,x+227.4,y+9.4,3.3)

def viewhead(c,w,edit=False,selected=1,hover=-1,overlays=True):
    box(c,0,0,w,28,'353535')
    btn(c,9,4,'view3d',31,True)
    name_btn(c,47,4,110 if not edit else 98,'Edit Mode' if edit else 'Object Mode',
             'editmode_hlt' if edit else 'object_datamode')
    if edit:
        toggle(c,150,4,['vertexsel','edgesel','facesel'],2)
        row(c,215,13.3,['View','Select','Add','Mesh','Vertex','Edge','Face','UV'],11.6,15)
    else:row(c,169,13.3,['View','Select','Add','Object'],11.6,15)
    x=max(579 if edit else 385,w/2-113)
    if x+230<w-247:
        name_btn(c,x,4,79,'Global','orientation_global')
        btn(c,x+84,4,'pivot_median',30,True)
        btn(c,x+121,4,'snap_off',18)
        btn(c,x+139,4,'snap_increment',28,True)
        btn(c,x+175,4,'prop_off',19)
        btn(c,x+194,4,'smoothcurve',29,True)
    shadebar(c,w-246,4,selected,hover,overlays)
    box(c,0,28,w,23,'57363636')
    toggle(c,9,31,['select_set','select_extend','select_subtract','select_difference','select_intersect'],0,19)
    name_btn(c,w-74,31,66,'Options')
    if edit:name_btn(c,w-181,31,100,'Transform')

def viewport(c,p,w,h,edit=False,hover=-1,overlays=True,caption='Cube',tools=True,frm=1,ortho=False,axes=True):
    mode=1 if p.shade<.5 else (2 if p.shade<1.5 else 3)
    clip(c,0,0,w,h,5)
    viewhead(c,w,edit,mode,hover,overlays)
    if edit and caption=='Cube':toggle(c,150,4,['vertexsel','edgesel','facesel'],0)
    if tools:toolstrip(c,9,61,edit)
    x=65 if tools else 14
    if overlays:
        for i,t in enumerate(('Front Orthographic' if ortho else 'User Perspective',f'({frm}) Collection | {caption}')):
            txt(c,t,x+.55,69.5+i*17+.9,11.8,'111111',510)
            txt(c,t,x,69.5+i*17,11.8,'F1F1F1',510)
    if axes:gizmo(c,w-53,103,p)
    for i,k in enumerate(['zoom_in','view_pan','view_camera','view_ortho' if ortho else 'view_perspective']):
        dot(c,w-23,158+29*i,13,'73212121')
        icon(c,k,w-23,158+29*i,16,'C6C6C6')
    down(c,w-5,85,2.45,'DADADA',90)
    finish(c)
    box(c,0,0,w,h,None,5,'171717',1.8)

def outliner(c,x,y,w,h,caption='Cube',selected=True):
    start(c,x,y)
    clip(c,0,0,w,h,5)
    box(c,0,0,w,h,'252525')
    box(c,0,0,w,24,GREY)
    btn(c,9,3,'properties',29,True)
    btn(c,46,3,'renderlayers',29,True)
    search(c,109,3,min(w-179,118))
    btn(c,w-52,3,'filter',28,True)
    btn(c,w-22,3,'collection_new',19)
    names=[('camera','Camera'),('mesh',caption),('light','Light')]
    for j in range(10):
        if j%2==0:box(c,0,25+j*20,w,20,'292929')
    icon(c,'outliner_collection',30,35,16,'E0E0E0')
    label(c,44,35,'Scene Collection',11.5)
    down(c,29,55,3.)
    icon(c,'outliner_collection',49,55,16,'D8D8D8')
    label(c,64,55,'Collection',11.5)
    icon(c,'checkbox_hlt',w-59,55,15)
    icon(c,'hide_off',w-39,55,15)
    icon(c,'restrict_render_off',w-18,55,15)
    if selected:box(c,0,85,w,20,'344E78')
    line(c,29,69,29,137,'747474',.78)
    for i,(tag,name) in enumerate(names):
        yy=75+i*20
        down(c,50,yy,2.8,'CACACA',-90)
        if selected and i==1:box(c,59,yy-9,19,18,'7084A5',5)
        icon(c,'outliner_ob_'+tag,69,yy,16,'E19658')
        wid=label(c,84,yy,name,11.45,ORANGE if i==1 else 'CACACA')
        icon(c,'outliner_data_'+tag,105+wid,yy,16,'00D4A3')
        icon(c,'hide_off',w-39,yy,15)
        icon(c,'restrict_render_off',w-18,yy,15)
    finish(c);box(c,0,0,w,h,None,5,'171717',1.75);finish(c)

def collection_tabs(c,h,active='object_data'):
    tabs=[('options','B9B9B9'),None,('render_result','CBCBCB'),('output','CBCBCB'),
          ('renderlayers','CBCBCB'),('scene_data','CBCBCB'),('world','CC6670'),None,
          ('outliner_collection','CBCBCB'),None,('object_data','E19658'),('modifier','74A2FF'),
          ('physics','74A2FF'),('constraint','74A2FF'),('mesh_data','00D4A3'),
          ('material_data','CC6670'),None,('texture','CC6670')]
    y=44
    for item in tabs:
        if not item:
            line(c,6,y-9,23,y-9,'333333');y+=10;continue
        if y>h:break
        if item[0]==active:box(c,3,y-13,28,26,GREY,3)
        icon(c,item[0],15.5,y,16,item[1])
        y+=28

def transform(c,x,y,w,h,name='Cube',axis='Y',values=(0,0,0),size=(1.,1.,1.),on=0,
              angle=None,key_state='anim',is_dragging=False,over_key=False):
    start(c,x,y);clip(c,0,0,w,h,4)
    box(c,0,0,w,h,GREY)
    btn(c,8,3,'properties',29,True)
    search(c,101,3,min(w-145,120))
    down(c,w-17,12,2.6)
    box(c,0,24,29,h-24,'1A1A1A')
    collection_tabs(c,h)
    icon(c,'object_data',47,44,16)
    label(c,63,44,name,11.5)
    icon(c,'unpinned',w-17,44,16,'888888')
    inset(c,37,70,w-45,19,DARK)
    icon(c,'object_data',47,79,16)
    down(c,61,79,2.5)
    label(c,73,79,name,11.6)
    panel(c,37,99,w-45,280)
    down(c,50,111,3)
    label(c,60,111,'Transform',11.7)
    field=150;ww=w-field-54;yy=143
    for group,after in [(0,'Location'),(1,'Rotation'),(2,'Scale')]:
        if group==2:
            label(c,field-10,yy,'Mode',11.5,PRIMARY,1)
            name_btn(c,field,yy-9,ww,'XYZ Euler')
            yy+=24
        for i,a in enumerate('XYZ'):
            label(c,field-10,yy,(after+' ' if not i else '')+a,11.55,PRIMARY,1)
            val=(f'{values[i]:g} m' if group==0 else '0°' if group==1 else f'{size[i]:.3f}')
            animated=(angle is not None and group==1 and i==1)
            if animated:
                val=f'{angle:.1f}'.rstrip('0').rstrip('.')+'°' if abs(angle)>.049 else '0°'
                # The factory state-colors blend at 0.5 into the number field.
                bg={'anim':'548141','key':'848145','changed':'906542'}[key_state]
                if is_dragging:bg='803F0D'
                number(c,field,yy-9.4,ww,val,edge=False,h=18.7,col=bg,active=is_dragging)
            else:number(c,field,yy-9.4,ww,val,edge=False,h=18.7)
            if (S/'icons'/'decorate_unlocked.svg').exists():
                icon(c,'decorate_unlocked',w-39.,yy,13.,'AAAAAA')
            else:
                box(c,w-43,yy-1,7.8,6.8,None,1.,'9F9F9F',.83)
                c.drawArc(rect(w-41.6,yy-6.7,6.3,6.6),172,194,False,line_paint('9F9F9F',.84))
            if animated:
                if over_key:box(c,w-30.5,yy-8.5,17,17,'626262',2.2)
                icon(c,'decorate_keyframe' if key_state=='key' else 'decorate_animate',
                     w-22.,yy,14.7,'FFFFFF' if over_key else 'DCDCDC')
            else:dot(c,w-23,yy,1.71,'DEDEDE')
            yy+=19.45
        yy+=5.5
    down(c,62,366,2.7,'CCCCCC',-90);label(c,73,366,'Delta Transform',11.3)
    for i,t in enumerate(('Relations','Collections','Instancing','Motion Paths','Shading','Visibility','Viewport Display','Line Art','Animation','Custom Properties')):
        yy=383+27*i
        if yy>h:break
        panel(c,37,yy,w-45,24)
        down(c,50,yy+12,3,'C7C7C7',-90)
        label(c,60,yy+12,t,11.4)
    finish(c)
    box(c,0,0,w,h,None,5,'171717',1.75)
    finish(c)

def playhead(c,x,y,h,n,scale=1):
    line(c,x,y+14,x,y+h,'4772B3',1.75*scale)
    w=max(22,width(str(n),11.7)+9)
    box(c,x-w/2,y,w,16.2,ACTIVE,3)
    txt(c,str(n),x,y+8.1,11.7,'FFFFFF',410,.5)
def playcontrols(c,x,y,playing=False,rec=False,hover=False):
    btn(c,x,y,'record_on' if rec else 'record_off',19,False,rec)
    inset(c,x+19.5,y,17,19)
    down(c,x+28,y+9.5,2.7)
    x+=42
    items=[('rew',19),('prev_keyframe',19)]
    if playing:items.append(('pause',38))
    else:items.extend([('play_reverse',19),('play',19)])
    items.extend([('next_keyframe',19),('ff',19)])
    for k,w in items:
        hot=k==hover if isinstance(hover,str) else hover and k in ('play','pause')
        inset(c,x,y,w-.2,19,'6A6A6A' if hot else '525252',2)
        icon(c,k,x+w*.5,y+9.5,16,'FFFFFF' if k=='play' else 'D0D0D0')
        x+=w
def mini_time(c,x,y,w,h,n=1,last=250,playing=False,hover=False):
    start(c,x,y);clip(c,0,0,w,h,4)
    box(c,0,0,w,h,GREY)
    btn(c,7,3,'time',30,True)
    label(c,51,13,'View');label(c,94,13,'Marker')
    name_btn(c,144,3,72,'Playback')
    name_btn(c,219,3,59,'Keying')
    playcontrols(c,w*.503-74,3,playing,False,hover)
    number(c,w-281,3,74,str(n))
    btn(c,w-202,3,'preview_range',20)
    number(c,w-182,3,89,'1','Start')
    number(c,w-93,3,85,str(last),'End')
    box(c,0,25,w,21,'202020')
    line(c,0,46,w,46,'151515')
    scale=(w-82)/last
    for frame in range(0,last+10,20 if last>150 else 10):
        xx=41+frame*scale
        label(c,xx,36,str(frame),11.2,'A2A2A2',.5)
        line(c,xx,46,xx,h,'272727',.7)
    box(c,4,h-7,w-12,5,'5F5F5F',2)
    playhead(c,41+n*scale,28,h-28,n)
    finish(c);box(c,0,0,w,h,None,5,'171717',1.75);finish(c)

def scene_helpers(c,p,width_,height_,live=.0):
    """Project the actual factory scene's camera frustrum and point source."""
    def project(x):return p.project(np.array(x)*32)
    camera=np.array((7.358891,-6.925791,4.958309))
    light=np.array((4.076245,1.005454,5.903862))
    aim=-camera/np.linalg.norm(camera)
    right=np.cross(aim,(0.,0.,1.));right/=np.linalg.norm(right)
    up=np.cross(right,aim)
    center=camera+aim*1.35
    corners=[project(center+right*x*.51+up*y*.287) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    q=project(camera)
    if abs(q[0])<8000 and p.depth(camera*32)>2.:
        poly(c,corners,None,'181818',.99)
        for t in corners:line(c,*q,*t,'151515',.88)
        poly(c,[project(center+right*x+up*y) for x,y in [(-.20,.36),(0,.62),(.20,.36)]],'131313')
    q=project(light)
    base=project(light*np.array((1.,1.,0.)))
    if abs(q[0])<8000:
        line(c,*q,*base,'66313131',.95)
        dot(c,*q,2.6,'272727','181818',.84)
        for r in [6.9,11.9]:
            for i in range(12):
                a=i*math.pi/6
                line(c,q[0]+math.cos(a)*r,q[1]+math.sin(a)*r,
                     q[0]+math.cos(a+.215)*r,q[1]+math.sin(a+.215)*r,'141414',.75)
        dot(c,*base,1.7,'292929')
def layout(c,p,offset=(0,0),mag=1,edit=False,selected=True,helpers=True,caption='Cube',mode='Layout',hover=-1,cur=True,frame=1):
    start(c,*offset,mag)
    view=replace(p,dest=tuple((np.asarray(p.dest)-np.asarray(offset))/mag),span=p.span*mag)
    clip(c,2,25,1574,954,5)
    if helpers:scene_helpers(c,view,1574,954)
    if cur:cursor3d(c,*view.project((0,0,0)))
    finish(c)
    start(c,2,25);viewport(c,p,1574,954,edit,hover,True,caption,True,frame);finish(c)
    topbar(c,1920,mode)
    outliner(c,1579,25,339,189,caption,selected)
    transform(c,1579,217,339,839,caption)
    mini_time(c,2,982,1574,74,frame)
    box(c,0,1057,1920,23,'1B1B1B')
    label(c,1904,1068,'5.2.3 LTS',11,'A8A8A8',1)
    finish(c)


def edge_tabs(c,x,y,selected='modifier'):
    start(c,x,y)
    box(c,0,0,29,850,'1D1D1D')
    collection_tabs(c,850,selected)
    finish(c)

def mod_header(c,x,y,w,name,kind,enabled=True):
    box(c,x,y,w,25,'303030',3.3)
    tiny(c,x+10.5,y+12.5,3.8,'B1B1B1')
    icon(c,kind,x+29,y+12.5,16,'D0D0D0')
    v=x+w-126
    inset(c,x+44,y+2.7,w-170,19.5,DARK,3.1)
    label(c,x+52,y+12.4,name,11.85,'F1F1F1')
    for i,k in enumerate(['edgesel','restrict_view_off','restrict_render_off']):
        xx=v+i*20
        inset(c,xx,y+2.7,19.7,19.5,ACTIVE if enabled else '292929',.8)
        icon(c,k,xx+9.9,y+12.45,15.2,'F9F9F9' if enabled else 'A0A0A0')
    inset(c,v+60.2,y+2.65,19.2,19.5,'282828',2.4)
    down(c,v+70,y+12.5,3.4)
    icon(c,'x',v+91,y+12.6,14.4)
    for i in range(4):
        for j in range(2):dot(c,x+w-16+i*3.2,y+10+j*3.2,.52,'777777')
def modfield(c,y,name,word,x=140,w=143,kind='value',hover=False,drag=False):
    label(c,x-10,y,name,11.7,PRIMARY,1)
    if kind=='menu':
        name_btn(c,x,y-9.5,w,str(word))
        dot(c,x+w+10.5,y,1.58,LIGHT)
    elif kind=='check':
        icon(c,'checkbox_hlt',x+6,y,15,'C6C6C6')
        label(c,x+16,y,str(word))
    elif kind=='entry':
        inset(c,x,y-9.5,w,19,'1A1A1A')
        label(c,x+7,y,str(word),11.7,'F0F0F0')
        line(c,x+9+width(str(word),11.7),y-6.3,x+9+width(str(word),11.7),y+6.3,'71A8FF',1.)
        dot(c,x+w+10.5,y,1.58,LIGHT)
    else:number(c,x,y-9.5,w,word,hover=hover,active=drag,anim=True)
def properties(c,x,y,scale=2.45,kind='Bevel',amount=.2,segments=12,count=12,hover=False,drag=False,
               name=None,entry=None,power=750,size=2.4,active='Amount'):
    """The live 339 px Properties editor. Returns its current action point."""
    start(c,x,y,scale)
    is_light=kind=='Area'
    key='light_area' if is_light else 'modifier'
    w=339
    h=1280
    box(c,-3,-5,w+8,h+10,'151515')
    box(c,0,0,w,h,GREY,4)
    btn(c,8,3,'properties',29,True)
    search(c,109,3,118)
    down(c,w-17,12,2.6)
    edge_tabs(c,0,24,key)
    icon(c,'object_data',47,44,16)
    name=name or ('Cube' if kind=='Bevel' else ('Area' if is_light else 'Rib'))
    lw=label(c,63,44,name,11.6)
    down(c,74+lw,44,2.65,'9A9A9A',-90)
    icon(c,key,91+lw,44,15,'D5D5D5')
    label(c,106+lw,44,kind if is_light else 'Modifiers',11.4,'D5D5D5')
    icon(c,'unpinned',320,44,16,'969696')
    left=37
    if not is_light:
        name_btn(c,left,69,294,'Add Modifier')
        panel(c,left,99,294,357 if kind=='Bevel' else 361,'363636')
        mod_header(c,left,99,294,kind,'mod_bevel' if kind=='Bevel' else 'geometry_nodes')
    if kind=='Bevel':
        badge(c,46,133,138,'Vertices')
        badge(c,184.5,133,137,'Edges',True)
        modfield(c,169,'Width Type','Offset',148,153,'menu')
        val=entry if entry is not None else f'{amount:.3f}'.rstrip('0').rstrip('.')+' m'
        modfield(c,192.5,'Amount',val,148,153,'entry' if entry is not None else 'value',
                 hover and active=='Amount',drag and active=='Amount')
        modfield(c,216,'Segments',str(segments),148,153,'value',hover and active=='Segments',drag and active=='Segments')
        modfield(c,252,'Limit Method','Angle',148,153,'menu')
        modfield(c,275,'Angle','30°',148,153)
        for j,title in enumerate(['Profile','Geometry','Shading']):
            yp=299+29*j
            box(c,38,yp,292,27,'353535')
            tiny(c,61,yp+13.5,3.45,'A0A0A0',-90)
            label(c,72,yp+13.5,title,11.8)
        box(c,35,388,298,h-388,GREY)
        point=(233.,192.5 if active=='Amount' else 216.)
    elif kind=='Array':
        modfield(c,150,'Shape','Line',147,153,'menu')
        modfield(c,174,'Count',entry if entry is not None else str(int(count)),147,153,
                 'entry' if entry is not None else 'value',hover,drag)
        modfield(c,198,'Offset Method','Relative',147,153,'menu')
        label(c,137,231,'Offset',11.7,PRIMARY,1)
        for i,k in enumerate('XYZ'):
            number(c,147,221+i*20,153,'1.483' if i==0 else '0.000',k,edge=False,anim=True)
        for j,t in enumerate(['Rotation','Scale']):
            yy=302+j*70
            label(c,137,yy,t,11.7,PRIMARY,1)
            for i,k in enumerate('XYZ'):
                number(c,147,yy-9.5+i*20,153,'0°' if j==0 else '1.000',k,edge=False,anim=True)
        icon(c,'checkbox_hlt',153,441,15,'B2B2B2')
        label(c,166,441,'Realize Instances')
        box(c,35,460,298,h-460,GREY)
        point=(232.,174.)
    elif is_light:
        inset(c,37,69,294,19,DARK)
        icon(c,'light_area',47,78.5,16)
        label(c,73,78.5,name,11.6)
        panel(c,37,99,294,296)
        down(c,50,112,3)
        label(c,60,112,'Light',11.7)
        for i,t in enumerate(('Point','Sun','Spot','Area')):
            badge(c,48+68*i,132,67.5,t,i==3)
        label(c,137,168,'Temperature',11.7,PRIMARY,1)
        icon(c,'checkbox_dehlt',153,168,15,'A5A5A5')
        inset(c,164,158.7,136.,19,'434343')
        label(c,232,168,'6500 K',11.65,'898989',.5)
        dot(c,310.5,168,1.58,'9B9B9B')
        label(c,137,191.5,'Color',11.7,PRIMARY,1)
        inset(c,147,182.,153,19,'FFFAF5')
        dot(c,310.5,191.5,1.58,LIGHT)
        modfield(c,225.5,'Power',f'{power:g} W',147,153,'value',hover,drag)
        modfield(c,249,'Exposure','0.000',147,153)
        modfield(c,272.5,'','Normalize',147,153,'check')
        modfield(c,307,'Shape','Square',147,153,'menu')
        modfield(c,330.5,'Size',f'{size:g} m',147,153)
        box(c,36,350.,298,h-350,GREY)
        for i,k in enumerate(['Settings','Beam Shape','Influence','Animation']):
            y_=353.+i*28.
            panel(c,37,y_,294.,26.)
            tiny(c,50,y_+13.,3.55,'AAAAAA',-90)
            label(c,63,y_+13.,k,11.7)
        point=(229.,225.5)
    else:raise KeyError(kind)
    finish(c)
    return (x+point[0]*scale,y+point[1]*scale)

def socket(c,x,y,col,r=4.4):
    dot(c,x,y,r,col,'252525',.83)
def wire(c,a,b,width_=2.5,col='9EC88D',dot_end=False):
    dx=max(23,abs(a[0]-b[0])*.48)
    p=sk.Path().moveTo(*a)
    p.cubicTo(a[0]+dx,a[1],b[0]-dx,b[1],b[0],b[1])
    c.drawPath(p,line_paint('171717',width_+1.15))
    c.drawPath(p,line_paint(col,width_))
    if dot_end:dot(c,*b,width_*1.55,col,'333333',.68)
def node_frame(c,x,y,w,h,title,socket_title,col,active=True):
    shadow(c,x,y,w,h,4.2,6,'8F000000',3)
    box(c,x,y,w,h,'303030',4.2)
    clip(c,x,y,w,h,4.2)
    box(c,x,y,w,20,col)
    down(c,x+16,y+10,3.75)
    label(c,x+26,y+10,title,11.3,'F2F2F2')
    finish(c)
    box(c,x,y,w,h,None,4.2,'EAEAEA' if active else '515151',.74)
    if socket_title:
        label(c,x+w-12,y+36,socket_title,11.5,PRIMARY,1)
        socket(c,x+w,y+36,'7ABD69')
def shader_node(c,x,y,scale,rgb,metal=.04,rough=.43,hover='',drag='',dest=None):
    """Scale from the 5.2 manual's 363 px reference, 1.5 px per UI point."""
    start(c,x,y,scale)
    w=242
    node_frame(c,0,0,w,364,'Principled BSDF','BSDF','35652F')
    def inp(Y,col):socket(c,0,Y,col)
    inp(57,'CEC750')
    label(c,11.6,57,'Base Color',11.45)
    inset(c,105,47.7,126,18.6,rgb)
    if hover=='color':box(c,105,47.7,126,18.6,None,3,'FFFFFF',.9)
    for i,(tag,value,fraction) in enumerate([('Metallic',metal,metal),('Roughness',rough,rough),('IOR',1.50,None),('Alpha',1.,1.)]):
        yy=79+i*22
        inp(yy,'A1A1A1')
        number(c,11.3,yy-9.1,219.4,f'{value:.3f}',tag,fraction,hover==tag and drag==tag,hover==tag,h=18.2)
    inp(167,'C6A7CF')
    inset(c,11.6,160.2,13.4,13.4,NUMBER,1.7)
    label(c,30,167,'Thin Wall',11.6)
    inp(189,'6262B5')
    label(c,11.5,189,'Normal',11.6)
    for j,t in enumerate(('Diffuse','Subsurface','Specular','Transmission','Coat','Sheen','Emission','Thin Film')):
        yy=211+j*20.2
        down(c,18,yy,3.7,'DEDEDE',-90)
        label(c,28.5,yy,t,11.55)
    if dest is not None:
        wire(c,(w,36),((dest[0]-x)/scale,(dest[1]-y)/scale))
    finish(c)
    return x+w*scale,y+36*scale

def material_output(c,x,y,scale):
    start(c,x,y,scale)
    node_frame(c,0,0,166,128,'Material Output',None,'66323E',False)
    name_btn(c,11,26,144,'All')
    for i,(t,col) in enumerate([('Surface','7BBD68'),('Volume','7BBD68'),('Displacement','6161B2')]):
        yy=61+i*24
        label(c,12,yy,t,11.8)
        socket(c,0,yy,col)
    finish(c)
    return x,y+61*scale

def shader_ground(c,x,y,w,h,step=22,dx=0.,dy=0.):
    clip(c,x,y,w,h,4)
    box(c,x,y,w,h,'1A1A1A')
    xx=x+(dx%step)
    yy=y+(dy%step)
    a=np.arange(xx,x+w,step)
    b=np.arange(yy,y+h,step)
    pts=[sk.Point(float(i),float(j)) for j in b for i in a]
    if pts:c.drawPoints(sk.Canvas.kPoints_PointMode,pts,line_paint('343434',max(1.45,step*.065)))
    finish(c)

@lru_cache(maxsize=1)
def wheel_image():
    size=800
    y,x=np.mgrid[0:size,0:size].astype('f4')+.5
    x=x/(size/2)-1;y=y/(size/2)-1
    h=np.mod(np.arctan2(-x,y)/(2*np.pi),1.)
    s=np.minimum(1.,np.sqrt(x*x+y*y))
    channels=[]
    for i in [5,3,1]:
        k=np.mod(i+h*6,6)
        channels.append(1.-s*np.maximum(0,np.minimum(np.minimum(k,4-k),1)))
    rgba=np.stack((*channels,np.ones_like(h)),axis=-1)
    return sk.Image.fromarray(np.uint8(np.clip(rgba*255+.5,0,255)),colorType=sk.ColorType.kRGBA_8888_ColorType)
def wheel_pos(h,s):return (85.-math.sin(h*2*math.pi)*78.5*s,85.+math.cos(h*2*math.pi)*78.5*s)
def hexcol(rgb):
    return ''.join(f'{max(0,min(255,round(v*255))):02X}' for v in rgb)
def picker(c,x,y,scale,hue,sat,value,focus='HSV'):
    start(c,x,y,scale)
    shadow(c,0,0,193,344,4,5.25,'94000000',3.5)
    box(c,0,0,193,344,'1B1B1B',4,'101010',.65)
    c.save()
    c.clipPath(sk.Path().addCircle(85,85,78.5),doAntiAlias=True)
    c.drawImageRect(wheel_image(),rect(6.5,6.5,157,157),sk.SamplingOptions(sk.FilterMode.kLinear))
    if value<1:box(c,5,5,160,160,(round((1.-value)*255)<<24))
    c.restore()
    dot(c,85,85,78.5,None,'303030',.76)
    px,py=wheel_pos(hue,sat)
    dot(c,px,py,5.15,None,'202020',1.5)
    dot(c,px,py,4.95,None,'F0F0F0',.79)
    gr=sk.GradientShader.MakeLinear([(179,6),(179,164)],[sk.ColorWHITE,sk.ColorBLACK])
    c.drawRect(rect(172,6,14,158),sk.Paint(Shader=gr))
    box(c,171.5,5+(1.-value)*153,15,8.5,'FFFFFF',.65,'242424',1)
    badge(c,6,174,90,'Linear')
    badge(c,96.6,174,89.5,'Perceptual',True)
    badge(c,6,204.5,90,'RGB')
    badge(c,96.6,204.5,89.5,'HSV',True)
    for i,(t,v) in enumerate((('Hue',hue),('Saturation',sat),('Value',value),('Alpha',1.))):
        number(c,6,226+i*20,180,f'{v:.3f}',t,v,edge=False,h=19.4)
    label(c,8,325.5,'Hex',11.55,'AAAAAA')
    inset(c,33,316,128,19,DARK)
    txt(c,'#'+hexcol(colorsys.hsv_to_rgb(hue,sat,value))+'FF',40,325.5,11.4,PRIMARY,410)
    btn(c,166,316,'eyedropper',20)
    finish(c)
    return x+px*scale,y+py*scale


def filmstrip(c,x,y,width_,zoom,frame=37,keys=(1,18,37),end=96,active=2,play=False,hover=False,drag=None,
              name='Front cell',animate=False,summary=False,channel=None):
    """Timeline summary, visible keyframe stack and blue current-frame axis."""
    start(c,x,y,zoom)
    w=width_/zoom;h=254.;sidebar=190 if not summary else 0
    clip(c,0,0,w,h,4)
    box(c,0,0,w,h,'2F2F2F')
    box(c,0,0,w,25,'303030')
    btn(c,6,3,'time',31,True)
    name_btn(c,43,3,68,'Playback')
    name_btn(c,114,3,64,'Keying')
    if w>=675:
        label(c,188,12.7,'View')
        label(c,230,12.7,'Marker')
    anchor=w*.50-78 if w>=825 else max(185,w*.50-97)
    playcontrols(c,anchor,3,play,animate,hover)
    if w>=795:
        number(c,w-281,3,74,str(frame))
        btn(c,w-202,3,'preview_range',20)
        number(c,w-182,3,89,'1','Start')
        number(c,w-93,3,85,str(end),'End')
    elif w>=600:
        number(c,w-200,3,54,str(frame))
        btn(c,w-143,3,'preview_range',20)
        number(c,w-121,3,111,str(end),'End')
    else:number(c,w-84,3,76,str(frame))
    box(c,0,25,w,21,'222222')
    left=sidebar+18
    pitch=(w-left-30)/end
    def at(f):return left+pitch*f
    if sidebar:
        search(c,4,26,sidebar-8)
        box(c,0,46,sidebar,18,'4D2B2A')
        down(c,8,55,3.8);label(c,20,55,'Summary',11.6)
        box(c,0,65,sidebar,18,'194E7E')
        down(c,8,74,3.7)
        icon(c,'mesh_data',24,74,14,'A5C0D4')
        label(c,37,74,name,11.3,ORANGE)
        box(c,5,84,sidebar-5,18,'152941')
        down(c,20,93,3.5)
        icon(c,'graph',34,93,14,'B6B6B6')
        label(c,47,93,name+'Action',11.3,'B7C7DA')
        box(c,11,103,sidebar-11,18,'172E28')
        down(c,29,112,3.5)
        icon(c,'object_data',42,112,14,'A0B1AE')
        label(c,54,112,'Object Transforms',11.1,'C4D0CD')
        label(c,24,131,channel or ('Y Rotation' if name.startswith('Iris.') else 'Y Location'),11.2,ORANGE)
        icon(c,'modifier',sidebar-42,131,13,'EEEEEE')
        icon(c,'checkbox_hlt',sidebar-25,131,13,'BBBBBB')
        line(c,sidebar,25,sidebar,h,'191919',1.25)
    for i in range(0,end+3,5):
        xp=at(i)
        if i%10==0 or pitch>8.3:
            label(c,xp,35.8,str(i),11,'AAAAAA',.5)
        line(c,xp,46,xp,h,'222222' if i%10==0 else '292929',.63)
    if not summary:
        box(c,sidebar,120,w-sidebar,21,'22FFFFFF')
        if len(keys)>1:
            for a,b in zip(keys,keys[1:]):
                box(c,at(a),126.3,max(.1,at(b)-at(a)),9.9,'9A601A' if a==keys[-2] else '4C4C4C')
    for index,f in enumerate(keys):
        for j in range(1 if summary else 5):
            xp=at(f);yp=55+j*19
            r=5.1 if j!=4 else 4.65
            fill=YELLOW if index==active or active==-1 else 'A4A4A4'
            poly(c,[(xp-r,yp),(xp,yp-r),(xp+r,yp),(xp,yp+r)],fill,'121212',.9)
    playhead(c,at(frame),27,h-27,frame)
    finish(c)
    box(c,0,0,w,h,None,4,'181818',1.5)
    finish(c)
    return (x+zoom*(anchor+108.5),y+zoom*12.7),(x+zoom*at(frame),y+zoom*35)

def on_image(arr):
    """Wrap a writable video raster, keeping Skia in RGBA byte order."""
    h,w=arr.shape[:2]
    info=sk.ImageInfo.Make(w,h,sk.ColorType.kRGBA_8888_ColorType,sk.AlphaType.kPremul_AlphaType)
    surface=sk.Surface.MakeRasterDirect(info,arr,arr.strides[0])
    c=surface.getCanvas();c.scale(w/1920,h/1080)
    return surface,c


PIE=[('Wireframe','shading_wire',4,(-1,0),124),('Solid','shading_solid',6,(1,0),92),
     ('Material Preview','shading_texture',2,(0,1),156),
     ('Rendered','shading_rendered',8,(0,-1),119)]
def shading_pie(c,x,y,scale,selected=1,hover=-1,amount=1.,angle=None):
    """The factory Z menu. The radial gesture determines the active state."""
    start(c,x,y,scale)
    if amount<.998:
        c.saveLayerAlpha(None,round(255*min(1.,amount)))
    r=amount*105.
    center=rect(-16,-16,32,32)
    dot(c,0,0,16,None,'DE191919',7.9)
    if hover>=0:
        ang=math.degrees(math.atan2(*reversed(PIE[hover][3]))) if angle is None else angle
        c.drawArc(center,ang-30.,60.,False,sk.Paint(AntiAlias=True,Color=color('5D8DCE'),
                    Style=sk.Paint.kStroke_Style,StrokeWidth=7.6,StrokeCap=sk.Paint.kButt_Cap))
    txt(c,'Shading',.8,-32.+.8,11.3,'B4141414',510,.5)
    txt(c,'Shading',0,-32.,11.3,'AAECECEC',410,.5)
    for i,(tag,key,number_,(dx,dy),w) in enumerate(PIE):
        u=(r+.5*w)*dx-.5*w
        v=(r+15)*dy-15.
        on=i==selected
        bg=ACTIVE if on else '191919'
        if i==hover:bg='6591DA' if on else '405E91'
        box(c,u,v,w,30,bg,4.,'601B1B1B',.8)
        icon(c,key,u+18.,v+15.,16.3,'FFFFFF' if on else 'CECECE')
        label(c,u+33,v+15,tag,11.73,'FAFAFA' if on else PRIMARY)
        line(c,u+34,v+22.7,u+32+width(tag[0],11.7),v+22.7,'CECECE',.7)
        label(c,u+w-5.8,v+15.,str(number_),11.55,'ADBDCC' if on else '969696',1.)
    if amount<.998:c.restore()
    finish(c)

def shader_header(c,x,y,w,z=1,title='Tangerine'):
    """5.2 Shader Editor header. Material slots and selected object context."""
    start(c,x,y,z)
    q=w/z
    box(c,0,-2,q,31,'1A1A1A')
    box(c,0,0,q,27,'353535',3.3)
    btn(c,8,4,'node_material',31,True)
    name_btn(c,45.,4,88,'Object','object_data')
    row(c,146,13.3,['View','Select','Add','Node'],11.6,15)
    xx=max(312.,q*.504-41.)
    name_btn(c,xx,4,80,'Slot 1')
    inset(c,xx+86,4,186,19,DARK)
    icon(c,'material',xx+96.6,13.4,15)
    down(c,xx+109,13.3,2.4)
    label(c,xx+119,13.2,title)
    icon(c,'x',xx+261,13.4,13,'828282')
    btn(c,xx+277,4,'unpinned',20,False,False,'B2B2B2')
    if q>xx+373:
        btn(c,q-55,4,'overlay',32,True,True)
        btn(c,q-21,4,'options',18,False,False,'CCCCCC')
    finish(c)

def bump(c,x,y,z,strength=.145,distance=.0004,active=True):
    start(c,x,y,z)
    node_frame(c,0,0,157,190,'Bump',None,'435472',active)
    label(c,144,36,'Normal',11.5,PRIMARY,1)
    socket(c,157,36,'6769B9')
    inset(c,11.6,50.,13.4,13.4,NUMBER,1.8)
    label(c,30,57,'Invert',11.6)
    for i,(tag,value,fraction) in enumerate([('Strength',f'{strength:.3f}',strength),
                                              ('Distance',f'{distance:.4f}',None),
                                              ('Filter Width','0.100',None)]):
        yy=79+i*22
        if i<2:socket(c,0,yy,'A1A1A1')
        number(c,11,yy-9.2,135,value,tag,fraction,h=18.4)
    for j,(tag,col) in enumerate([('Height','A1A1A1'),('Normal','6769B9')]):
        yy=146+j*22
        label(c,12,yy,tag,11.5)
        socket(c,0,yy,col)
    finish(c)
    return x+157*z,y+36*z


# Retain a handful of native raster layers when an editor is locked. The
# underlying view, gizmo, dials, bars and pointer continue on their own clocks.
# Only used at full-screen scale. Any edit zoom reprojects the original vectors.
_PLATES={}
def plate(c,key,fn):
    sz=c.getBaseLayerSize()
    ident=(sz.width(),sz.height(),key)
    image=_PLATES.get(ident)
    if image is None:
        surface=sk.Surface(*ident[:2])
        layer=surface.getCanvas()
        layer.clear(0);layer.scale(ident[0]/1920.,ident[1]/1080.)
        fn(layer)
        image=surface.makeImageSnapshot()
        if len(_PLATES)>=4:_PLATES.pop(next(iter(_PLATES)))
        _PLATES[ident]=image
    c.save();c.resetMatrix();c.drawImage(image,0,0);c.restore()

def full_view(c,p,caption='Cube',edit=False,overlays=True,tools=True,frm=1,hover=-1):
    w=1920/p.ui;h=1080/p.ui
    def draw(cc):
        start(cc,0,0,p.ui)
        viewport(cc,p,w,h,edit,hover,overlays,caption,tools,frm,False,False)
        finish(cc)
    plate(c,('viewport',p.ui,p.shade,caption,edit,overlays,tools,frm,hover),draw)
    start(c,0,0,p.ui)
    gizmo(c,w-53,103,p)
    finish(c)

