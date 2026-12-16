"""Traceable zero-based cue sheet for Aperture.

Separate from the direct recording matches. Some actions in this sheet
are silent. All sound observations remain in matches.json.
"""
from pathlib import Path
import math,sys,os,json,argparse
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent));sys.path.insert(0,str(P/'studio'))
import guard
guard.gentle()
import direction as D
from render import entry

# These captions identify the intended visible event, not alternate
# technical names for recordings. Sources with two close contacts still
# have two separately measured checks in the direct comparison file.
EDITORIAL={
 0:'Blender 5.2 LTS opens on the selected factory cube',
 29:'Pull back into the Layout workspace',
 43:'Confirm the selected cube',
 49:'Enter Edit Mode on the housing',
 52:'Scale along the X axis',
 66:'Reduce the Y depth',
 81:'Raise the Z height',
 92:'Open the Bevel modifier',
 122:'Reach a 0.2 m bevel radius',
 125:'Move to the Segments control',
 156:'Finish the twelfth bevel segment',
 166:'Return to the complete beveled housing',
 171:'Fit the grip and seal',
 187:'Select the first rib',
 207:'Open the Array modifier in Line mode',
 256:'Seat the twelfth rib',
 268:'Continue the profile around the grip',
 289:'Move into the Add menu',
 313:'Open the Mesh submenu',
 349:'Choose Cylinder',
 350:'Add a 32-vertex cylinder at the cursor',
 371:'Select the front face in Edit Mode',
 381:'Begin the inset',
 406:'Confirm the inset',
 412:'Extrude along the face normal',
 432:'Follow the selected edge into the mount',
 452:'Turn to the side of the mount',
 455:'Catch the fluted focus ring',
 462:'Fit the outer sleeve',
 469:'Fit the front cell',
 479:'Follow the baffle as the sleeves retract',
 488:'Seat the inner baffle',
 493:'Fit iris leaf 1',
 518:'Fit iris leaf 9',
 534:'Match the round aperture to the aperture selector',
 555:'Seat the hot shoe',
 575:'Inspect the camera in Solid mode',
 616:'Open the viewport Shading pie',
 657:'Apply Material Preview',
 698:'Select the grip',
 739:'Find the Principled BSDF node in the Shader Editor',
 780:'Open the Base Color control',
 806:'Take the perceptual HSV selector',
 882:'Release Base Color on tangerine',
 902:'Move to the Roughness input',
 948:'Inspect a glossier surface',
 963:'Set Roughness to 0.430',
 984:'Inspect the satin finish on the grip',
 1025:'Locate the Bump node',
 1036:'Take the Normal output',
 1065:'Connect Normal to the Principled shader',
 1066:'Inspect the new texture on the grip',
 1107:'Match the ribs to the milled selector',
 1148:'Frame the Area light and its target',
 1189:'Move to viewport shading',
 1209:'Select Rendered shading',
 1230:'Open the lamp settings',
 1293:'Set Area power to 790 W',
 1312:'Rotate the dial on its Z axis',
 1332:'Seat the aperture setting',
 1352:'Rotate the focus ring',
 1393:'Find the front cell in the Timeline',
 1455:'Look through the curved element at the iris',
 1496:'Take the playhead at scene frame 47',
 1513:'Reach scene frame 56 with the iris open',
 1531:'Take the Y Rotation field of Iris.01',
 1562:'Set a local angle of −31.5°',
 1577:'Insert the key for all nine leaves',
 1618:'Open the Y Euler Rotation curve in the Graph Editor',
 1663:'Select the return key at scene frame 80',
 1693:'Place the return key at scene frame 72',
 1721:'Return to the Timeline and the scene camera',
 1762:'Play all 96 scene frames at 60 fps',
 1817:'Preview the shutter at scene frame 56',
 1833:'Check the open pose at scene frame 72',
 1858:'Pause on frame 1 of the next loop',
 1885:'Frame the glass in the rendered viewport',
 1905:'Open the Render menu',
 1963:'Choose Render Animation',
 1966:'Match the viewport and studio views along the lens axis',
 1978:'Roll the reflected light over glass and metal',
 2048:'Pull focus from the index to the aperture setting',
 2089:'Cut to the pilot light',
 2110:'Follow the motor from the side',
 2151:'Seat the outer sleeve',
 2161:'Rack focus to the front of the second sleeve',
 2185:'Stop the front cell',
 2212:'Follow the reflection into the aperture',
 2293:'Reveal the complete P28 on the graphite table',
 2457:'Face the camera squarely',
 2539:'Approach the ceramic shutter release',
 2588:'Half-press the release',
 2597:'Reach the end of the button throw',
 2598:'Look into the diaphragm',
 2613:'Close the nine leaves on the first shutter contact',
 2621:'Release the shutter on the second contact',
 2636:'Hold the Made with Blender 5.2 LTS credit'}
def collect(checks):
    D.load()
    timeline={f:scene.action for f,scene in D.REGISTRY.items()}
    for m in checks:timeline[m['frame']]=m['action']
    timeline.update(EDITORIAL)
    if not all(type(v)==int and 0<=v<2700 for v in timeline):raise ValueError('Invalid cue')
    return [dict(frame=f,action=timeline[f]) for f in sorted(timeline)]
def build(trial=None):
    base=P if not trial else P/'proofs'/entry(trial)
    recorded=json.loads((base/'matches.json').read_text(encoding='utf-8-sig'))
    rows=collect(recorded)
    path=base/'cues.json'
    path.write_text(json.dumps(rows,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(len(rows),'visible and audible cues. Recording checks',len(recorded),path)
if __name__=='__main__':build(sys.argv[1] if len(sys.argv)>1 else None)

