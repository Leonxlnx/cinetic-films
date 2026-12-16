"""The contact plates are private and labeled in the parent film's 60 Hz frame space."""
from inspect_poses import *
import watch
def build(group,name):
 variant=importlib.import_module(group)
 for suffix,frames in (
  ('-in',[341,344,346,349,352,355,358,360,361,363,365,368,369,372,374,376]),
  ('-join',[378,379,380,381,382,383,384,385,386,387,388,389,390,391,392,398,405,407,409,411,413,415,417,419]),
  ('-turn',[420,424,428,430,432,434,436,438,440,442,444,446,448,450,452,454,456,458,460,462,466,470,474,496]),
  ('-act',[442,444,446,448,449,450,451,452,453,454,455,456,457,458,459,460,461,462,464,466,468,470,472,474]),
  ('-small',[342,357,367,377,383,389,395,406,411,418,426,433,438,443,447,454,459,464,468,472,478,485,499,538])):
  sheet(name+suffix,[(variant,f) for f in frames],4,396,1.52)
 sheet(name+'-compare',[(n,f) for f in (346,365,377,384,392,405,424,434,445,455,463,477) for n in (t,variant)],4,390)
 watch.main(group,name)
if __name__=='__main__':build(*sys.argv[1:])
