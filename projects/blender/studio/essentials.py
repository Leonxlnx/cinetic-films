"""Inspect the factory Array asset's documented inputs and real placement."""
from pathlib import Path
import bpy, json, os
P=Path(__file__).resolve().parents[1]
src=Path(bpy.app.binary_path).parent/'5.2'/'datafiles'/'assets'/'nodes'/'geometry_nodes_essentials.blend'
print(src)
with bpy.data.libraries.load(str(src),link=False,assets_only=True) as (data,live):
    print([x for x in data.node_groups if 'rray' in x])
    live.node_groups=[x for x in data.node_groups if x=='Array']
doc=[]
for g in live.node_groups:
    print(g.name)
    for x in g.interface.items_tree:
        item=[x.item_type,x.name,getattr(x,'identifier',''),getattr(x,'in_out',''),getattr(x,'socket_type',''),str(getattr(x,'default_value',None)),getattr(x,'hide_in_modifier',False)]
        doc.append(item)
        print(item)
(P/'refs'/'essential-array.json').write_text(json.dumps(doc,indent=2))

