# Open Court artwork

Serve.svg and Ace.svg are self-contained 1920 × 1080 posters. Ball, Headline and Court occupy the same order within both artworks. The lettering is outlined, and the original ball render and paper grain are embedded PNGs. The second ball uses a 130° layer rotation. Cast and Core are separate gradient shapes so the shadow can travel and change size with the ball.

## Recreate the click

1. [Import both SVGs into Figma Design](https://help.figma.com/hc/en-us/articles/360040027794-Guide-to-imports-in-Figma-Design). Use one clipping frame per design, named Serve and Ace. Keep the same layer names and nesting in both. Importers can rename or flatten layers, so check the Layers panel.
2. Select the Ball layer inside Serve. In the Prototype tab, drag its connection point to Ace. Set the trigger to On click, the action to Navigate to and the destination to Ace.
3. Choose Smart animate, Ease out and 900 ms. Present Serve and click the ball. See the [Figma connection guide](https://help.figma.com/hc/en-us/articles/360040315773-Connect-your-prototype) and [matching layer guide](https://help.figma.com/hc/en-us/articles/360039818874-Smart-animate-layers-between-frames).

SVG stores artwork. Prototype settings belong to the design file. The physical collision shots and cursor racquet are animated separately in the film.

## Verification

The local resvg import test ran with system fonts disabled. It checked the embedded images, measured outline overlap against the original letter shapes and placed each frame inside a larger transparent image to check all four mask edges. Results are in `import.json`. These checks used an independent SVG renderer. No Figma account was opened.
