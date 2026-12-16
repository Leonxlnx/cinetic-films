"""The isolated native poses and the scored evidence-to-Computer sequence."""
from machine import *
import runpy
from studio import require_gate
if __name__=="__main__":
    require_gate()
    print(heartbeat(),'native exposure marks',flush=True)
    runpy.run_path(str(P/'shutter_profile.py'),run_name='__main__')
    print(heartbeat(),'scored passage',flush=True)
    import build
    build.make(build.PLANS['sequence'])
