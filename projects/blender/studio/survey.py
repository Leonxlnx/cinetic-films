"""Record only factory defaults used to rebuild a faithful Layout viewport."""
import bpy, json
from pathlib import Path
P=Path(__file__).resolve().parents[1]
def inspect(o):
    d={}
    for prop in o.bl_rna.properties:
        k=prop.identifier
        if k.startswith('_') or k=='rna_type':continue
        v=getattr(o,k)
        if isinstance(v,(str,float,int)):d[k]=v
        elif prop.type in {'FLOAT','INT','BOOLEAN'}:
            d[k]=list(v)
    return d
d={'version':bpy.app.version_string,'build_hash':bpy.app.build_hash.decode(),'build_date':bpy.app.build_date.decode(),'areas':[],'objects':[]}
print('Blender',d['version'],d['build_hash'],d['build_date'])
for x in bpy.data.objects:
    d['objects'].append(dict(name=x.name,loc=list(x.location),rot=list(x.rotation_euler),scale=list(x.scale)))
for x in bpy.data.screens['Layout'].areas:
    d['areas'].append(dict(type=x.type,x=x.x,y=x.y,w=x.width,h=x.height))
    if x.type=='VIEW_3D':
        s=x.spaces.active
        reg=s.region_3d
        d['view']=dict(rot=list(reg.view_rotation),distance=reg.view_distance,location=list(reg.view_location),lens=s.lens,shading=inspect(s.shading))
        print(d['view'])
print(d['areas'])
t=bpy.context.preferences.themes[0]
for k in ['view_3d','dopesheet_editor','properties','topbar','outliner','node_editor','graph_editor','image_editor','user_interface']:
    obj=getattr(t,k,None)
    if not obj:continue
    d[k]=inspect(obj)
    for prop in obj.bl_rna.properties:
        if prop.type=='POINTER' and prop.identifier!='rna_type':
            sub=getattr(obj,prop.identifier,None)
            if sub is not None:d[k][prop.identifier]=inspect(sub)
(P/'refs'/'factory.json').write_text(json.dumps(d,indent=2))

