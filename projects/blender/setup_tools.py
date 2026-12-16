"""Read the installed geometry evaluations and public source SVGs for Add."""
from pathlib import Path
import sys,subprocess
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
import guard
guard.gentle()
import reference as refs
keys=('mesh_uvsphere mesh_icosphere mesh_cone mesh_torus mesh_grid mesh_monkey viewzoom '
      'outliner_ob_curve outliner_ob_surface outliner_ob_meta outliner_ob_font outliner_ob_pointcloud '
      'outliner_ob_volume outliner_ob_greasepencil outliner_ob_armature outliner_ob_lattice '
      'outliner_ob_empty outliner_ob_image outliner_ob_lightprobe outliner_ob_speaker '
      'outliner_ob_force_field outliner_ob_group_instance light_area node_material render_animation '
      'locked unlocked decorate_unlocked decorate_locked ipo_bezier handle_aligned handle_auto handle_autoclamped handle_free normalize_fcurves snap_on snap_time snap_frame '
      'driver keyframe type_boolean').split()
if __name__=='__main__':
    guard.budget(P,10)
    if '--assets' not in sys.argv:
        subprocess.run([sys.executable,str(P/'native.py'),'evaluations.py'],check=True,cwd=P)
    text=(P/'refs'/'UI_icons.hh').read_text(encoding='utf-8-sig')
    for k in keys:
        if k.upper() in text:refs.icon(k)
    for page in ['modeling/meshes/editing/face/inset_faces','modeling/meshes/primitives',
                 'scene_layout/object/editing/transform/scale',
                 'animation/keyframes/introduction','render/shader_nodes/displacement/bump',
                 'editors/graph_editor/fcurves/editing']:
        refs.page(page)

