"""Verify every local input and publish a link-only provenance file."""
from pathlib import Path
import sys,json,hashlib
from importlib.metadata import version
ROOT=Path(__file__).resolve().parent
sys.path[:0]=[str(ROOT.parent),str(ROOT/'vendor')]
from guard import gentle,budget
gentle()
A=ROOT/'assets'
C=ROOT/'cache'
S=ROOT/'audio'
REFS={
    'stats1.jpg':'https://stories.strava.com/articles/new-add-stats-to-your-flyovers',
    'stats3.jpg':'https://stories.strava.com/articles/new-add-stats-to-your-flyovers',
    'release1.jpg':'https://press.strava.com/en-gb/articles/strava-releases-flyover-transforming-how-athletes-look-back-at-adventures',
    'ride-reference1.jpg':'https://support.strava.com/en-us/articles/15401797-how-do-i-invite-a-friend-to-my-activity',
    'fly1.jpg':'https://support.strava.com/en-us/articles/15401641-flyover'
}
def digest(fn):
    with open(fn,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
    budget(ROOT)
    records=json.loads((A/'receipt.json').read_text('utf8'))
    # Older snapshots of the GIS loader predate the final small cartography layers.
    for title,layer in [('roads','p_bz-TransportNetwork:LinksSequences-Queryable'),('water','p_bz-Hydrology:Watercourses')]:
        url='https://geoservices1.civis.bz.it/geoserver/ows?service=WFS&version=2.0.0&request=GetFeature&typeNames='+layer+'&bbox=610500,5153000,622100,5164100&outputFormat=application%2Fjson'
        records.setdefault(title+'.json',{'url':url,'sha256':digest(C/(title+'.json'))})
    prefix='https://raw.githubusercontent.com/google/fonts/main/ofl/barlowcondensed/'
    for local,source in [('Race.ttf','BarlowCondensed-BlackItalic.ttf'),('Drive.ttf','BarlowCondensed-ExtraBoldItalic.ttf'),('Barlow-OFL.txt','OFL.txt')]:
        records.setdefault(local,{'url':prefix+source,'sha256':digest(A/local)})
    images={}
    for name,row in records.items():
        p=A/name if (A/name).exists() else C/name
        if digest(p)!=row['sha256']:raise ValueError('Asset changed '+name)
        images[p.relative_to(ROOT).as_posix()]=row
    (A/'receipt.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),'utf8')
    music={}
    for p in sorted(S.glob('*.*.json')):
        fn=p.with_suffix('')
        j=json.loads(p.read_text('utf8'))
        if digest(fn)!=j['sha256']:raise ValueError('Recording changed '+fn.name)
        if fn.name=='music-620.mp3':
            j['measured_source_start_s']=.002663
        music[fn.name]=j
    cues=json.loads((ROOT/'cues.json').read_text('utf8'))
    used={q['source'] for q in cues}
    if used-set(music):raise ValueError('Cue recording absent '+str(used-set(music)))
    refs={f:{'url':u,'sha256':digest(C/f)} for f,u in REFS.items() if (C/f).exists()}
    deriv={}
    for f in ('assets/logo.svg','assets/echelon.svg','assets/ss38.npy','assets/horizon.npy','cache/route.npy','cache/registration.npy','cache/height.npy','cache/ao.npy','cache/roofs.npy'):
        p=ROOT/f
        deriv[f]={'sha256':digest(p),'bytes':p.stat().st_size}
    shared={name:digest(ROOT.parent/'assets'/name) for name in ['Text.ttf','Semibold.ttf','Strong.ttf']}
    versions={}
    for package in ('moderngl','numpy','scipy','opencv-python-headless','skia-python','Pillow','uharfbuzz','soundfile','beautifulsoup4','requests','psutil','shapely','pyproj'):
        try:versions[package]=version(package)
        except Exception:continue
    report={'picture_inputs':images,'app_reference_only':refs,'recordings':music,
            'derived_assets':deriv,'shared_typefaces':shared,'libraries':versions,
            'cues_count':len(cues),'unique_recordings_used':len(used)}
    (ROOT/'sources.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),'utf8')
    print(f'{len(images)} image and map inputs, {len(refs)} first-party references, {len(cues)} score cues from {len(used)} recordings')
if __name__=='__main__':main()
