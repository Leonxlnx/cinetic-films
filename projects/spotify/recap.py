"""Cue sheet and direct recording measurements.

The comparison uses the unscored source tracks and a public, fixed search window
of ±85 ms. Mixed or filtered sections can score weakly. All findings are retained.
"""
from common import *
import listening,music
from listening import find_hit
SPF=800
VISUAL={
 0:'Open on the Spotify launch mark',
 20:'Cut to Search',
 91:'Return Pool, Jam and Breath by KV',
 146:'Move from the query to the song choices',
 294:'Open the Pool sleeve into its moving illustration',
 442:'Confirm Added to Liked Songs',
 686:'Show the listener’s recently used playlists',
 783:'Settle on the playlist cover and title',
 900:'Bring tempo and key into focus',
 914:'Dock the Arena key, 9A',
 956:'Return to Night Swim with the Auto transition available',
 1028:'Move in on the drag handle',
 1069:'Follow Pool from the second slot into the first',
 1256:'Reveal the four-bar transition editor',
 1462:'Show the applied Overlap, End bass swap and low-pass settings',
 1631:'Follow the incoming filter curve',
 1786:'Bring each illustration into its recorded waveform',
 2067:'Cut from the skyline to the completed preview',
 2081:'Follow the playhead up to Save',
 2143:'See Pool, Rise and Arena together in Night Swim',
 2304:'Read the active mixed player over the moving stadium',
 2475:'Release the final phrase into Arena’s own ending',
 2544:'Bring up the full Spotify mark',
 2557:'Resolve on Mix on Premium'
}
MUSIC=[
    (0,0,54,'Pool enters below the opening icon'),
    (225,0,56,'First full beat of Pool'),
    (1125,0,64,'Pool hits the beat as its row settles'),
    (1575,0,68,'Start the four-bar overlap on Pool'),
    (1575,1,4,'The incoming Arena recording enters under the filter'),
    (1800,0,70,'Second half of the overlap, outgoing Pool recording'),
    (1800,1,6,'Second half of the overlap, incoming Arena recording'),
    (2025,1,8,'Arena takes the bass on the skyline cut'),
    (2250,1,10,'Arena continues into Now Playing'),
    (2475,1,55,'Cut to the original Arena release'),
]
def sheet(dest=H/'cues.json'):
    data=[{'frame':k,'action':v} for k,v in VISUAL.items()]
    data+=[{'frame':e.frame,'action':e.action} for e in listening.CUES]
    data.sort(key=lambda d:d['frame'])
    assert sorted(set(e['frame'] for e in data))==[e['frame'] for e in data]
    assert all(0<=e['frame']<2700 for e in data)
    Path(dest).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    return data

def compare_music(program,write_to=None):
    """Match each known bar directly from the independently licensed dry MP3."""
    results=[]
    for f,idx,measure,meaning in MUSIC:
        # MP3 and SRC both use the same source clock as the edit. The measured
        # material includes no volume, overlap, filter, score, mix or foley print.
        take=music.section(idx,measure,1.,preroll=.035,overrun=0.)
        event=find_hit(program,take,f/60.,.035)
        results.append(dict(frame=f,action=meaning,track=music.TRACK[idx],source_bar=measure,
            source_seconds=round(music.OFFSET+measure*240/music.BPM[idx],6),**event))
    if write_to:Path(write_to).write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf-8')
    return results

def evidence(filename,dest=H,stem=''):
    p=Path(filename)
    guard.budget(H,11)
    program=listening.read_audio(p)
    tracks=compare_music(program,Path(dest)/(stem+'music-matches.json'))
    taps=listening.compare(p,write_to=Path(dest)/(stem+'matches.json'))
    def stats(measures):
        return {k:sum(m['evidence']==k for m in measures) for k in ['match','weak','ambiguous']}
    print('Foley',stats(taps),'Music',stats(tracks),flush=True)
    for m in tracks:
        print(m['frame'],m['track'],m['delay_ms'],m['correlation'],m['evidence'],flush=True)
    return taps,tracks

if __name__=='__main__':
    sheet()
    if len(sys.argv)>1:
        dest=H/'review' if sys.argv[1]!='final.mp4' else H
        evidence(H/sys.argv[1],dest,Path(sys.argv[1]).stem+'-' if dest!=H else '')
