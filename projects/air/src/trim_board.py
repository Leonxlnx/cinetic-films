from trim import *
def main():
 import cost, guides
 guard.budget(proj)
 import film
 film.sheet()
 film.generate()
 rt=First(1280,2)
 shots=[rt.sample(f) for f in [51,98,143,149,436,451,455,521]]
 assemble(shots,'preflight',632)
 del shots,rt
 study()
 print('Introducing handoff',flush=True)
 for name,i in [('fcmain',0),('fcmain',3),('fcconnect',0),('fcconnect',1),('fcconnect',2),('fcadd',3),('fcadd',5),('fcadd',8)]:
  guides.still(name,i)
 import workspace,wheels
 workspace.test()
 wheels.test()
 cost.job()
if __name__=='__main__':main()
