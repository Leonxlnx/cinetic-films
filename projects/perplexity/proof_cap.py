"""Small studio ticket combining closing-light studies and contact sound."""
from machine import *
import boards
ed=boards.Edit(1920,2)
try:
    boards.end_b(ed)
    boards.return_b(ed)
finally:
    ed.close()
print(heartbeat(),flush=True)
import mix_compare
for variant in ['dew','facet']:mix_compare.monitor(variant)
