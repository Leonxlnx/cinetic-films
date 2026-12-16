from base import *
import subprocess
def run(*a):
    room()
    subprocess.run([sys.executable,'-B',str(H/a[0]),*a[1:]],check=True)
if __name__=='__main__':
    run('gate.py','--cost','preview')
    run('gate.py','--cost','final')
    run('read_audit.py','--key','reads-hd','--target','final')
