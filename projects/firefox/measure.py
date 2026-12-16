"""Read only static visual interface references from a signed release's public assets.

The release archive is verified against Mozilla's SHA256SUMS in memory. Never
install or launch anything and never inspect any app or local profile. No
programs are written to disk. Only style, SVG and localization resources are
saved here, as local measurement references in a zip.
"""
from source import *
import io, tarfile, zipfile, struct
def static_archive(data):
    # Mozilla's optimized archive puts the central directory first.
    # Supply its directory to Python's reader in conventional order.
    if data[4:8]==b'PK\x01\x02':
        start=data.rfind(b'PK\x05\x06')
        size,at=struct.unpack_from('<II',data,start+12)
        if at!=4: raise ValueError(f'Unexpected directory {at}, {size}')
        data=data[:start]+data[at:at+size]+data[start:start+16]+struct.pack('<I',start)+data[start+20:]
    return zipfile.ZipFile(io.BytesIO(data),'r')
base='https://archive.mozilla.org/pub/firefox/releases/161.0/'
name='linux-x86_64/en-US/firefox-161.0.tar.xz'
ref=ROOT/'refs'/'nova.zip'
def collect():
    if ref.exists():return
    sums=grab(base+'SHA256SUMS','refs/mozilla-checksums.txt')
    expected=[l.split()[0] for l in sums.read_text().splitlines() if name==l.split()[-1]][0]
    guard.budget(ROOT,10)
    r=requests.get(base+name,timeout=44)
    r.raise_for_status()
    digest=hashlib.sha256(r.content).hexdigest()
    if digest!=expected:raise RuntimeError('Archive mismatch')
    print(f'{len(r.content):,} bytes verified',flush=True)
    stats=[]
    with tarfile.open(fileobj=io.BytesIO(r.content),mode='r|xz') as package,zipfile.ZipFile(ref.with_suffix('.tmp'),'w',compression=zipfile.ZIP_DEFLATED,compresslevel=1) as out:
        for member in package:
            if member.name not in ['firefox/browser/omni.ja','firefox/omni.ja']:continue
            chunk=package.extractfile(member).read()
            print(member.name,len(chunk),flush=True)
            with static_archive(chunk) as jar:
                prefix='firefox/' if member.name.endswith('browser/omni.ja') else 'toolkit/'
                for item in jar.namelist():
                    if not item.endswith(('.svg','.css','.ftl')):continue
                    if '..' in item or 'devtools/' in item or 'shumway/' in item:continue
                    data=jar.read(item)
                    out.writestr(prefix+item,data)
                    stats.append(prefix+item)
    ref.with_suffix('.tmp').replace(ref)
    (ROOT/'refs'/'nova-index.txt').write_text('\n'.join(sorted(stats))+'\n',encoding='utf-8')
    (ROOT/'refs'/'nova-provenance.json').write_text(json.dumps(dict(archive=base+name,sha256=digest,files=len(stats)),indent=2))
    print(len(stats),'style, svg, ftl resources')
if __name__=='__main__': collect()

