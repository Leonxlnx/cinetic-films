# Source notes for Aperture

This is the private production record. The shorter [credit sheet](credits.md) accompanies the film. Public sources were reviewed on 12 December 2026.

## Product and interface

The studio used [Blender 5.2 LTS](https://www.blender.org/releases/5-2/) and the installed 5.2.3 maintenance build `e13b728c6880`, dated 22 October 2026. A separate, offline background process measured the factory workspace and evaluated the geometry and motion. The initial window positions, shading, 3D view and colors are in `refs/factory.json`. The reconstructed controls use larger local UI scales for close shots. Inactive workspace areas can fall outside those deliberate crops.

| Frames at 60 fps | Control or action | Reference |
| --- | --- | --- |
| 0–91 | Opening, selected cube and transforms | [Window system](https://docs.blender.org/manual/en/5.2/interface/window_system/introduction.html), [3D Viewport](https://docs.blender.org/manual/en/5.2/editors/3dview/introduction.html), [navigation](https://docs.blender.org/manual/en/5.2/editors/3dview/navigate/navigation.html), [Outliner](https://docs.blender.org/manual/en/5.2/editors/outliner/introduction.html), [Scale](https://docs.blender.org/manual/en/5.2/scene_layout/object/editing/transform/scale.html) |
| 92–288 | Bevel and Array | [Properties Editor](https://docs.blender.org/manual/en/5.2/editors/properties_editor.html), [modifier layout](https://docs.blender.org/manual/en/5.2/modeling/modifiers/introduction.html), [Bevel](https://docs.blender.org/manual/en/5.2/modeling/modifiers/generate/bevel.html), [Array](https://docs.blender.org/manual/en/5.2/modeling/modifiers/generate/array.html), [5.2 API changes](https://developer.blender.org/docs/release_notes/5.2/python_api/) |
| 289–574 | Building the barrel and fitting the mechanism | [Mesh primitives](https://docs.blender.org/manual/en/5.2/modeling/meshes/primitives.html), [Inset Faces](https://docs.blender.org/manual/en/5.2/modeling/meshes/editing/face/inset_faces.html) and [Extrude Faces](https://docs.blender.org/manual/en/5.2/modeling/meshes/editing/face/extrude_faces.html) |
| 575–1147 | Shading, the color picker and the grip | [Viewport shading](https://docs.blender.org/manual/en/5.2/editors/3dview/display/shading.html), [Shader Editor](https://docs.blender.org/manual/en/5.2/editors/shader_editor.html), [node parts](https://docs.blender.org/manual/en/5.2/interface/controls/nodes/parts.html), [color picker](https://docs.blender.org/manual/en/5.2/interface/controls/templates/color_picker.html), [Principled BSDF](https://docs.blender.org/manual/en/5.2/render/shader_nodes/shader/principled.html) and [Bump](https://docs.blender.org/manual/en/5.2/render/shader_nodes/displacement/bump.html) |
| 1148–1311 | Aim, preview and power of the Area light | [Light objects](https://docs.blender.org/manual/en/5.2/render/lights/light_object.html), [viewport light overlay](https://github.com/blender/blender/blob/v5.2.3/source/blender/draw/engines/overlay/overlay_light.hh), [light gizmo](https://github.com/blender/blender/blob/v5.2.3/source/blender/editors/space_view3d/view3d_gizmo_light.cc) and the bundled Cycles light panel |
| 1312–1884 | Animate the selector, focus ring, front cell and iris | [Timeline](https://docs.blender.org/manual/en/5.2/editors/timeline.html), [keyframe states](https://docs.blender.org/manual/en/5.2/animation/keyframes/introduction.html), [insertion](https://docs.blender.org/manual/en/5.2/animation/keyframes/editing.html), [Graph Editor](https://docs.blender.org/manual/en/5.2/editors/graph_editor/introduction.html) and [F-curve editing](https://docs.blender.org/manual/en/5.2/editors/graph_editor/fcurves/editing.html) |
| 1885–2620 | Render menu and final camera performance | [Rendering animations](https://docs.blender.org/manual/en/5.2/render/output/animation.html), the installed top bar script and the original P28 model |

The 5.2.3 distribution supplied factory theme colors, toolbar geometry, Inter and the Essentials Array. `studio/essentials.py` read the real asset inputs. The grip Array uses Line mode with Count 12, Relative X 1.075 / 0.725 and Realize Instances enabled. The native Blender project includes a local copy of that standard [Essentials](https://projects.blender.org/blender/blender-assets) node group. Its shipped `5.2/datafiles/assets/LICENSE` is [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). The only packed external data in the project is an original engraving texture.

`source/icons` contains the private build's local [5.2.3 icon set](https://github.com/blender/blender/tree/v5.2.3/release/datafiles/icons_svg) subset. The toolbar also reads the installed `5.2/datafiles/icons`. The Area and key moves use the [four-way Blender cursor](https://raw.githubusercontent.com/blender/blender/v5.2.3/release/datafiles/cursors/cursor_nsew_scroll.svg). The [transform input](https://github.com/blender/blender/blob/v5.2.3/source/blender/editors/transform/transform_input.cc), [cursor modes](https://github.com/blender/blender/blob/v5.2.3/source/blender/windowmanager/intern/wm_cursors.cc) and [angle guide](https://github.com/blender/blender/blob/v5.2.3/source/blender/editors/transform/transform_draw_cursors.cc) determined the movement cursors and tangential rotation indicator. No font or icon files are included in the exported movie or native scene. The interface type and the P28 engravings use glyph outlines from [Inter](https://rsms.me/inter/) under [SIL OFL 1.1](https://github.com/rsms/inter/blob/master/LICENSE.txt). The launch and credit lines use weight 510. The native corner icon appears in its original interface context. The 5.2 splash artwork is excluded.

The [5.2 manual](https://docs.blender.org/manual/en/5.2/) and the [public Shading pie example](https://blender.stackexchange.com/questions/270560/z-button-does-not-show-toggle-overlay) served as visual references. Local measurements, downloaded examples and manual extracts remain outside delivery. The code review covered `space_topbar.py`, `space_view3d.py`, `space_node.py`, `space_image.py`, `blender_default.py` and `addons_core/cycles/ui.py` from this build.

The project guide uses the [Outliner eye controls](https://docs.blender.org/manual/en/5.2/editors/outliner/interface.html), [playback keys](https://docs.blender.org/manual/en/5.2/animation/animation_editors.html) and [Graph Editor view commands](https://docs.blender.org/manual/en/5.2/editors/graph_editor/introduction.html). The quick editor switch was checked in the 5.2.3 factory keymap.

The [license overview](https://www.blender.org/about/license/), [logo usage](https://www.blender.org/about/logo/), [trademark guidance](https://www.blender.org/about/trademark-policy/) and [privacy policy](https://www.blender.org/privacy-policy/) informed the independent editorial treatment. No account, personal desktop, splash, private example data or external add-on was used.

## Editable project

The file starts in an isolated 5.2.3 factory process. The [FileSelectParams layout](https://github.com/blender/blender/blob/v5.2.3/source/blender/makesdna/DNA_space_types.h) and an inspection of the uncompressed file identified two places where a default folder or old path bytes could travel with the project. `portable.py` resets the inactive Save As folder in the generated copy and clears stale padding after the relative engraving filename. The copy keeps its original block lengths. A raw-string scan and a separate, offline Blender reopen check the compressed result.

`studio/inspect_project.py` looks for libraries, external files, script data, drivers and unbundled add-ons. It verifies the packed texture against the original artwork, compares all nine evaluated leaves across both scenes and projects four 3D landmarks through the native camera on every Photography frame. Cycles reference stills show how this editable scene renders separately from the movie.

## Score and effects

The chosen recording is [Monolithic](https://www.nihilore.com/s/Monolithic.mp3) by [Nihilore](https://www.nihilore.com/), from the [Drum & Bass](https://www.nihilore.com/drum-n-bass) collection. Its local SHA-256 is `b5d65a9036c145a65047e51100d911f4d3626309773cf67e73f7dd5cde9a7432`. The [artist's terms](https://www.nihilore.com/license) and [credit instructions](https://www.nihilore.com/crediting) specify [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See [credits.md](credits.md) for the public notice.

A private audition of nine pieces led to two full synchronization edits of Monolithic. The selected edit has four entries. `score.py` maps beat zero to 41 ms on the soundtrack and uses the original recording's 176 BPM pulse. The following beats use that local numbering convention.

| Film beat | Film frame nearest the attack | Recording beat | Trim |
| --- | --- | --- | --- |
| 0 | 2 | 705 | +1.9 dB |
| 32 | 657 | 769 | −0.7 dB |
| 64 | 1312 | 1025 | −2.1 dB |
| 96 | 1966 | 1185 | −3.0 dB |

The repeated musical phrase resolves at beat 128 against the shutter. A stereo delay derived from this recording extends the decay over the last four beats. The mix also contains edits of six [BigSoundBank recordings](https://bigsoundbank.com/licenses.html) by Joseph SARDIN, released under CC0 1.0. Their source pages and exact credits are listed in [credits.md](credits.md). Each `music/contacts/NNNN.json` holds the page, file URL, authorship, terms and SHA-256.

Two recorded clicks supply most of the editor contacts. A desk lamp switch supplies the mechanically firmer seats. Two motor recordings change pitch and amplitude with the velocity of the animated parts. The final movement spans both impulses of the [recorded camera](https://bigsoundbank.com/camera-s0011.html). Its 1257.77 and 1395.02 ms markers are fitted to film frames 2613 and 2621.

`matches.json` compares each isolated, edited source take directly with the decoded stereo program. `stage.find_hit` uses a local ±85 ms search around the intended frame. It reports the normalized correlation, competing peak and detection status. Velocity-shaped motor beds and diffuse movement sounds have no single contact and are documented separately in `proofs/aperture/mix.json`. The timings are independent of any visual classifier or motion model.

## Reference films

The user’s films were studied privately for pacing, local cause and response, scale changes and clarity. No reference picture, recording, logo treatment or scene was transferred into this production. The working journal records which boards and strips informed the cut.
