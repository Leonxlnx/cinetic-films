"""Check the first selection, trigger and duration plus the latest seam sampling."""
from native_pass import *
from board import hero

def strip(video,stations,dest,w=326,h=212):
    palette=np.full(((h+4)*len(stations)-4,(w+4)*4-4,3),34,np.uint8)
    tiles={at+i:(j,i,x,y) for j,(at,x,y) in enumerate(stations) for i in range(4)}
    for index,tile in frames(video,list(tiles),1920):
        j,i,cx,cy=tiles[index]
        x=i*(w+4);y=j*(h+4)
        palette[y:y+h,x:x+w]=tile[cy-h//2:cy+h//2,cx-w//2:cx+w//2]
    cv.imwrite(str(out/dest),palette[:,:,::-1],[cv.IMWRITE_PNG_COMPRESSION,1])

def build():
    if not (S/'hard-pass'/'track.csv').exists():
        sp.run([sys.executable,str(S/'native_qc.py'),'hard-pass'],check=True)
    stage=OnClock(1920,2,'gl')
    try:
        if not make(stage,'first',0,226,True):return
        if not make(stage,'trigger',669,797,True):return
        if 'u=(b-48.)/4.55' in (ROOT/'court.py').read_text(encoding='utf-8'):
            if not make(stage,'seam',1344,1356,True):return
        if remaining()>111.:
            if not make(stage,'type',1174,1238,True):return
    finally:stage.close()
    print('opening and trigger complete',flush=True)
    atlas(out/'first.mp4',[0,5,11,30,51,55,57,59,61,65,68,76,94,105,112,113,117,129,140,151,155,164,172,180,185,198,206,221],'first.jpg',368,4)
    atlas(out/'trigger.mp4',[f-669 for f in [669,675,680,686,692,700,705,712,718,722,727,732,737,749,754,759,760,766,779,796]],'trigger.png',368,4)
    strip(out/'first.mp4',[(4,1203,422),(56,959,915),(111,1045,561),(176,1179,512)],'opening-detail.png')
    strip(out/'trigger.mp4',[(705-669,941,394),(725-669,901,818),(754-669,938,623)],'trigger-detail.png')
    if (out/'seam.mp4').is_file():
        strip(out/'seam.mp4',[(4,966,539),(4,1275,307)],'seam-detail.png')
        sp.run([sys.executable,str(S/'probe_seam.py'),a.folder],check=True)
    if (out/'type.mp4').is_file():
        sp.run([sys.executable,str(S/'type_compare.py'),a.folder],check=True)
    hero(out/'first.mp4',out/'hero.jpg',6.39)
    print('sheets complete',flush=True)
    if remaining()>33.:
        sp.run([sys.executable,str(S/'checkpoint_probe.py')],check=True)
    if remaining()>52.:
        sp.run([sys.executable,str(ROOT/'match_audio.py'),str(S/'open-court-edit.mp4'),str(out/'audio')],check=True)
    if remaining()>68.:
        proof=out/'svg'
        guard.budget(ROOT)
        sp.run([sys.executable,str(ROOT/'check_posters.py'),'--lib',str(S/'check-libs'),'--out',str(proof)],check=True)
if __name__=='__main__':build()
