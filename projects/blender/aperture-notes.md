# Aperture · inside the P28

Open `aperture.blend` in **Blender 5.2 LTS**. The first scene opens at frame 38 with the lens extended. With the pointer over the Timeline, press Shift + Left Arrow to return to the start, then Spacebar to play. These shortcuts use the default keymap. F12 renders a Cycles still with the glass, lighting and engraved rings.

Both scenes run at 60 fps. Use the Scene selector in the top bar to switch between them. The file contains the model, camera paths and lights, with its engraving texture packed inside. It needs no external images, scripts or third-party add-ons.

## Aperture

This is the 96-frame sequence played in the film. Frame 1 corresponds to film frame 1762, counting the first film frame as zero.

| Scene frame | What to look for |
| --- | --- |
| 1 | Lens parked, release raised |
| 22 | Mode dial reaches the aperture setting |
| 24 | First sleeve reaches its stop |
| 37 | Lens fully extended |
| 47 | Focus settled, iris open |
| 50 | First pressure point on the release |
| 56–59 | Diaphragm closed |
| 72 | All nine leaves clear the opening |
| 96 | End of the camera move |

**Look through the front glass.** Solid view treats the two curved elements as opaque. Search for `Spherical optic` in the Outliner and click the eye beside each of the two objects. Scrub frames 47–72 to see the nine leaves directly. Click both eyes again to restore the glass. These eye controls affect the viewport only.

**Edit the timing.** Select `Iris.01` in the Iris collection. Drag the top edge of the Timeline up for room, then press Shift + F6 over it to switch to the Graph Editor. Press Home to frame the curve. The local Y rotation moves from 0° to −31.5°. Eight Copy Rotation constraints carry that motion to the other leaves. Moving the last key from frame 72 to 80 recreates the slower return shown before the edit.

The housing starts from `Cube` with an editable Bevel. The first twelve grip ribs use the Array modifier on `Rib`. For the grip finish, inspect `Tangerine` on `Grip • overmould`. Its Principled BSDF uses roughness 0.430 and a Bump node with strength 0.145.

## Photography

These ten takes cover the photographic sequence that follows the Render Animation command. They share the original meshes and use separate objects for the camera, lights and mechanism. Object names here begin with `Shot • `. Editing a shared mesh changes it in both scenes. The camera, mechanical motion and focus are keyed to the faster edit. Scene frame 1 corresponds to film frame 1966. Add 1965 to any scene frame to find its zero-based film frame.

| Scene frames | Film frames | Take |
| --- | --- | --- |
| 1–82 | 1966–2047 | Light crosses the front glass |
| 83–123 | 2048–2088 | Focus settles on the dial |
| 124–144 | 2089–2109 | Power indicator |
| 145–195 | 2110–2160 | First sleeve |
| 196–246 | 2161–2211 | Front cell |
| 247–327 | 2212–2292 | Optical reflections |
| 328–491 | 2293–2456 | Camera on graphite |
| 492–573 | 2457–2538 | Front view |
| 574–632 | 2539–2597 | Ceramic release |
| 633–655 | 2598–2620 | Shutter closes at frame 648 |

For the poster angle, go to frame 434 of Photography. To inspect the mechanism head-on, try frames 633, 639 and 648.

The original design is in millimetres. One Blender unit represents 32 mm here, so the 112 mm body spans 3.5 units. Both scenes render at 1920 × 1080. Animation output uses numbered PNG files in a relative `frames` folder.

The film uses a separate renderer for the photographed finish, including the optical coating, surface grain, reflections, shutter integration, exposure and final flash. The native Cycles lighting will look different. The Blender interface animation, soundtrack and closing line belong to the film edit and sit outside these scenes.

The P28 is a fictional camera created for this independent motion study.
