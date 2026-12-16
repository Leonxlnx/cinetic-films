"""First-party, public, current source materials for reconstruction. No product account."""
from desk import *
import re
pages={
'terms':'legal/terms-of-service',
'machine':'editor/state-machine/state-machine',
'states':'editor/state-machine/states',
'trans':'editor/state-machine/transitions',
'listen':'editor/state-machine/listeners',
'editing':'editor/fundamentals/edit-vertices',
'pen':'editor/fundamentals/pen-tool-overview',
'keys':'editor/animate-mode/keys',
'timeline':'editor/animate-mode/timeline',
'toolbar':'editor/interface-overview/toolbar',
'data':'editor/data-binding/overview',
'vm':'editor/data-binding/view-models',
'bind':'editor/data-binding/binding-data',
'control':'editor/data-binding/controlling-data',
'types':'editor/data-binding/property-types',
'map':'editor/data-binding/converters',
'web':'runtimes/web/data-binding',
}
def list_docs():
    home=get('https://rive.app/',R/'home.html').read_text(encoding="utf-8")
    mark=re.search(r'aria-label="Rive home".{0,180}?<img src="([^"]+)"',home)
    if mark:print(get(mark[1],A/'rive.svg').read_text(encoding='utf-8')[:160],flush=True)
    index={}
    for key,source in pages.items():
        try:
            url='https://rive.app/docs/'+source+'.md'
            doc=get(url,R/f'{key}.md').read_text(encoding='utf-8')
            assets=list(dict.fromkeys(re.findall(r'https://[^\s"()<>]+?\.(?:webp|gif|png|jpe?g|mp4)(?:\?[^\s"()<>]+)?',doc,re.I)))
            print(key,len(doc),len(assets),flush=True)
            index[key]=assets
        except Exception as e: print(key,e,flush=True)
    save(R/'official.json',index)
def assets(spec):
    data=read(R/'official.json')
    for s in spec:
        k,i=re.fullmatch(r'([a-z]+)(\d+)',s).groups()
        url=data[k][int(i)].replace(r'\&','&')
        ext=Path(url.split('?')[0]).suffix
        try:print(get(url,R/(s+ext)).name,flush=True)
        except Exception as e:print(e,flush=True)
if __name__=='__main__':
    if len(sys.argv)>1:assets(sys.argv[1:])
    else:list_docs()
