# Two sides

The film’s Python program makes a drawing that moves between a chevron and an open fan every eight seconds. Open any of the three SVG files in a browser to see the animated print.

| File | Line 7 | Line 23 |
| --- | --- | --- |
| `before.svg` | `top = fan(6)` | `bottom = fan(6)` |
| `between.svg` | `top = fan(12)` | `bottom = fan(6)` |
| `after.svg` | `top = fan(12)` | `bottom = fan(12)` |

To make your own, keep [pleat.py](pleat.py) and [paper.py](paper.py) in the same folder and run `python pleat.py` with Python 3.9 or later. It writes `pleat.svg` beside the program, replacing that file if it already exists. The script uses the standard library only.

Change the positive integers on lines 7 and 23 to adjust the number of folds. Try swapping the two four-color palettes to print the top half in violet. The first entry in each palette colors the shadow, and the last catches the light.
