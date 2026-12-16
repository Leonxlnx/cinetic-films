"""One short serial ticket for the moving letter, rim and puncture tests."""
from device import *
import subprocess as sp
for script in ('tiptest.py','dotcheck.py'):
    budget(ROOT)
    sp.run([sys.executable,str(ROOT/script)],check=True)
