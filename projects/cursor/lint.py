"""Cheap preflight for missing global names across the compositing modules."""
from common import *
import importlib,dis,builtins,types
def check(module):
    a=importlib.import_module(module)
    missing=set()
    def probe(body):
        if not isinstance(body,types.CodeType):return
        for line in dis.get_instructions(body):
            if line.opname!='LOAD_GLOBAL':continue
            key=line.argval
            if key not in a.__dict__ and key not in vars(builtins):missing.add((body.co_name,key))
        for sub in body.co_consts:probe(sub)
    for k,obj in list(vars(a).items()):
        if getattr(obj,'__module__',None)==a.__name__:
            if hasattr(obj,'__code__'):probe(obj.__code__)
            if isinstance(obj,type):
                for arg in vars(obj).values():
                    if hasattr(arg,'__code__') and arg.__globals__ is vars(a):probe(arg.__code__)
    if missing:print(module,sorted(missing))
    return len(missing)
if __name__=="__main__":
    names=sys.argv[1:] or 'ink point stroke spatter wetland morph intro ui request source question design'.split()
    n=sum(check(k) for k in names)
    print(n,'unresolved global(s) in',len(names),'modules')
    if n:sys.exit(1)
