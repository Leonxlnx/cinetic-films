"""Audit an editorial revision against a sealed movie and its RGB witnesses."""
from pathlib import Path
from argparse import ArgumentParser
from fractions import Fraction
import sys,subprocess as sp,json
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from common import *
from segments import digest
from verify_frames import verify_receipt,load_frame

def packets(path,kind):
    cmd=['ffprobe','-v','error','-select_streams',kind+':0','-show_packets','-show_streams',
         '-show_data_hash','SHA256','-show_entries','stream=time_base:packet=pts,size,duration,data_hash',
         '-of','json',str(path)]
    values=json.loads(sp.check_output(cmd))
    base=Fraction(values['streams'][0]['time_base'])
    result={}
    for packet in values['packets']:
        clock=base*int(packet['pts'])
        if clock in result:raise ValueError('Repeated presentation time')
        result[clock]=(base*int(packet['duration']),int(packet['size']),packet['data_hash'])
    return result

def changes(a,b):
    if a.keys()!=b.keys():raise ValueError('The presentation times changed.')
    if any(v[0]!=b[t][0] for t,v in a.items()):raise ValueError('A packet duration changed.')
    return sorted(t for t,v in a.items() if b[t]!=v)

def check(before,after,start,end,out):
    old_folder=S/before;new_folder=S/after
    old=S/(before+'.mp4');new=S/(after+'.mp4')
    r0=verify_receipt(old_folder,old)
    r1=verify_receipt(new_folder,new)
    prev={p['first']:p for p in r0['sections']}
    kept=[]
    for p in r1['sections']:
        f=p['first']
        if f<end and f+p['frames']>start:continue
        if p!=prev[f]:raise ValueError(f'Chapter {f} changed.')
        kept.append(f)
    guard.budget(ROOT)
    music=packets(old,'a')
    if changes(music,packets(new,'a')):raise ValueError('The soundtrack changed.')
    guard.budget(ROOT)
    video=packets(old,'v')
    when=changes(video,packets(new,'v'))
    if any(t*FPS<start or t*FPS>=end for t in when):raise ValueError('Picture changed outside the revision.')
    shots=[]
    for image in sorted((old_folder/'witness').glob('*.png')):
        i=int(image.stem)
        revised=new_folder/'witness'/image.name
        if not (start<=i<end):
            if digest(image)!=digest(revised):raise ValueError(f'Witness {i} changed.')
            continue
        guard.budget(ROOT)
        a,b=load_frame(image),load_frame(revised)
        change=cv.absdiff(a,b).max(axis=2)
        mask=(change>2).astype('uint8')
        changed=int(np.count_nonzero(mask))
        region=list(cv.boundingRect(mask)) if changed else None
        shots.append({'frame':i,'pixels_changed_above_two_levels':changed,'bounds_xywh':region})
    result={'before':digest(old),'after':digest(new),'permitted_range_exclusive':[start,end],
            'retained_chapter_starts':kept,'unchanged_audio_packets':len(music),
            'video_packet_count':len(video),'unchanged_video_packets':len(video)-len(when),
            'changed_packet_span_inclusive':[int(when[0]*FPS),int(when[-1]*FPS)] if when else None,
            'witness_changes':shots,
            'method':'Packet payloads are compared by exact presentation time, duration and SHA-256. RGB changes come from the uncompressed source images.'}
    out.parent.mkdir(exist_ok=True,parents=True)
    out.write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2),flush=True)
if __name__=='__main__':
    a=ArgumentParser()
    a.add_argument('before');a.add_argument('after');a.add_argument('start',type=int);a.add_argument('end',type=int)
    args=a.parse_args()
    check(args.before,args.after,args.start,args.end,S/(args.after+'-proof')/'retained.json')
