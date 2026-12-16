"""Independent read-only review of the MP4 sample tables and edit lists.

Read metadata once. Locate sync samples using chunk tables and direct file
offsets. Never decode or rebuild the mdat. FFmpeg separately checks the
elementary headers, the random seeks and a complete strict decode.
"""
from media import *
import struct,itertools

def u16(b,i=0):return struct.unpack_from('>H',b,i)[0]
def u32(b,i=0):return struct.unpack_from('>I',b,i)[0]
def u64(b,i=0):return struct.unpack_from('>Q',b,i)[0]
def top_level(path):
    boxes={}
    size=path.stat().st_size
    with path.open('rb') as f:
        offset=0
        while offset+8<=size:
            f.seek(offset)
            header=f.read(16)
            n=u32(header)
            code=header[4:8].decode('latin1')
            skip=8
            if n==1:n=u64(header,8);skip=16
            elif n==0:n=size-offset
            require(n>=skip and offset+n<=size,(code,offset,n))
            boxes.setdefault(code,[]).append((offset+skip,offset+n))
            offset+=n
        require(offset==size,(offset,size))
        a,b=boxes['moov'][0]
        require(b-a<16*1024*1024,'unexpectedly large moov')
        f.seek(a)
        payload=f.read(b-a)
    return boxes,payload
def children(b,skip=0):
    i=skip
    while i+8<=len(b):
        size,name=struct.unpack_from('>I4s',b,i)
        start=i+8
        if size==1:size=u64(b,start);start+=8
        elif size==0:size=len(b)-i
        require(start<=i+size<=len(b),(name,i,size,len(b)))
        yield name.decode('latin1'),b[start:i+size]
        i+=size
    require(i==len(b),(i,len(b)))
def one(b,path,optional=False):
    for name in path.split('/'):
        rows=[data for typ,data in children(b) if typ==name]
        if optional and len(rows)==0:return None
        require(len(rows)==1,(path,name,len(rows)))
        b=rows[0]
    return b
def length(header):
    return struct.unpack_from('>IQ' if header[0] else '>II',header,20 if header[0] else 12)
def edits(box):
    if not box:return []
    form='>Qqhh' if box[0] else '>Iihh'
    return [dict(duration=n,start=t,rate=[a,b]) for n,t,a,b in struct.iter_unpack(form,box[8:])]
def expand(box,signed=False):
    require(u32(box,4)*8==len(box)-8,('time records',u32(box,4),len(box)))
    seq=[]
    for n,delta in struct.iter_unpack('>Ii' if signed else '>II',box[8:]):
        require(n<1000000,n)
        seq.extend(itertools.repeat(delta,n))
    return seq
def entries(box,spec):
    count=u32(box,4)
    require(count*struct.calcsize(spec)==len(box)-8,(len(box),spec,count))
    return list(struct.iter_unpack(spec,box[8:]))
def locations(stbl,mdat):
    lengths=one(stbl,'stsz')
    fixed,count=struct.unpack_from('>II',lengths,4)
    if fixed:sizes=[fixed]*count
    else:sizes=[k[0] for k in struct.iter_unpack('>I',lengths[12:])]
    require(len(sizes)==count,count)
    stco=one(stbl,'stco',True)
    offsets=entries(stco,'>I') if stco else entries(one(stbl,'co64'),'>Q')
    chunks=entries(one(stbl,'stsc'),'>III')
    require(chunks[0][0]==1 and all(i==1 for a,b,i in chunks),'sample descriptions')
    points=[]
    row=0
    for i,(address,) in enumerate(offsets,1):
        if row+1<len(chunks) and chunks[row+1][0]==i:row+=1
        for k in range(chunks[row][1]):
            size=sizes[len(points)]
            require(mdat[0]<=address<address+size<=mdat[1],(address,size,mdat))
            points.append((address,size))
            address+=size
    require(len(points)==count,(len(points),count))
    return points,len(offsets)
def avc_config(data):
    require(data[0]==1 and data[1]==100 and data[3]==42,tuple(data[:4]))
    nalu_size=(data[4]&3)+1
    sps=data[5]&31
    i=6
    parameter_sets={}
    for v in range(2):
        count=sps if v==0 else data[i]
        if v:i+=1
        require(count>0,('empty set',v))
        for _ in range(count):
            n=u16(data,i)
            nal=data[i+2:i+2+n]
            require(len(nal)==n and (nal[0]&31)==7+v,(v,n))
            parameter_sets.setdefault(7+v,[]).append(hashlib.sha256(nal).hexdigest())
            i+=2+n
    return nalu_size,parameter_sets
def check_keyframes(path,table,points,nlen,ps):
    stss=one(table,'stss',True)
    keys=[row[0]-1 for row in entries(stss,'>I')] if stss else list(range(len(points)))
    require(keys[0]==0,keys[0])
    rows=[]
    with path.open('rb') as handle:
        for i in keys:
            offset,size=points[i]
            handle.seek(offset)
            payload=handle.read(size)
            j=0
            types=[]
            while j<size:
                n=int.from_bytes(payload[j:j+nlen],'big')
                j+=nlen
                require(n>0 and j+n<=size,('length',i,j,n,size))
                kind=payload[j]&31
                types.append(kind)
                if kind in (7,8):
                    h=hashlib.sha256(payload[j:j+n]).hexdigest()
                    require(h in ps[kind],('changed parameter set',kind,i,h))
                j+=n
            require(j==size and 5 in types,('non-IDR sync sample',i,types))
            rows.append(dict(index=i,nal_types=types))
    return rows
def audit(path,expected=None):
    path=Path(path)
    boxes,moov=top_level(path)
    require(len(boxes['mdat'])==1 and len(boxes['moov'])==1,'flat MP4')
    require(boxes['moov'][0][1]<=boxes['mdat'][0][0],'faststart')
    mv_ticks,mv_dur=length(one(moov,'mvhd'))
    counts={}
    for typ,track in children(moov):
        if typ!='trak':continue
        handler=one(track,'mdia/hdlr')[8:12].decode('ascii')
        media_ticks,media_dur=length(one(track,'mdia/mdhd'))
        el=edits(one(track,'edts/elst',True))
        require(len(el)==1 and el[0]['duration']==mv_dur and el[0]['rate']==[1,0],(handler,el,mv_dur))
        lead=el[0]['start']
        table=one(track,'mdia/minf/stbl')
        points,chunks=locations(table,boxes['mdat'][0])
        step=expand(one(table,'stts'))
        require(len(step)==len(points),(handler,len(step),len(points)))
        require(u32(one(table,'stsd'),4)==1,'one sample description')
        (format,payload),=list(children(one(table,'stsd'),8))
        summary=dict(codec=format,edit=el[0],ticks=media_ticks,duration=media_dur,
            presentation_origin_in_track_ticks=lead,packets=len(step),chunks=chunks,step_values=sorted(set(step)))
        if handler=='soun':
            require(format=='mp4a' and media_ticks==48000,summary)
            require(sum(step)==media_dur,('audio sample duration',summary,sum(step)))
            require((media_dur-lead)*mv_ticks==mv_dur*media_ticks,('audio length',summary,mv_ticks,mv_dur))
            require(lead==1024,('audio priming',lead))
        elif handler=='vide':
            require(format=='avc1' and media_ticks==60000,summary)
            require(mv_ticks==60000 and mv_dur==len(points)*1000 and set(step)=={1000},('video length',summary))
            width,height=struct.unpack_from('>HH',payload,24)
            visual=payload[78:]
            c=one(visual,'colr')
            require(c[:4]==b'nclx' and struct.unpack_from('>HHHB',c,4)==(1,1,1,0),c.hex())
            avc=one(visual,'avcC')
            nlen,ps=avc_config(avc)
            ctts=one(table,'ctts',True)
            clocks=expand(ctts,bool(ctts[0])) if ctts else [0]*len(step)
            require(len(clocks)==len(step),'composition count')
            # See FFmpeg n8.0.1 libavformat/movenc.c, get_pts_range and the
            # start_cts update near line 6563. A B-frame in the first few
            # decoded samples can shift only the unedited mdhd origin. The
            # composition range and movie edits must still be exact.
            first=min(v for i,v in enumerate(clocks) if i*1000<=lead)
            pre_roll=lead-first
            require(0<=pre_roll<=lead and sum(step)+pre_roll==media_dur,('media range',first,summary))
            require(sum(step)==mv_dur,('video duration',sum(step),mv_dur))
            summary.update(mdhd_lead_ticks=pre_roll,presentation_ticks=mv_dur)
            pts=[i*1000+v-lead for i,v in enumerate(clocks)]
            require(sorted(pts)==list(range(0,mv_dur,1000)),('PTS',pts[:6]))
            keys=check_keyframes(path,table,points,nlen,ps)
            for k in keys:k['pts']=pts[k['index']]
            summary.update(size=[width,height],nclx=[1,1,1,0],sps=ps[7],pps=ps[8],sync=keys,
                           config=hashlib.sha256(avc).hexdigest())
            if expected is not None:
                require((width,height)==(expected.width,expected.height),(width,height))
                require(len(step)==expected.length,'movie length')
                sync={row['pts'] for row in keys}
                require(all((a-expected.bounds[0])*1000 in sync for a,_ in expected.chapters),'sync starts')
        else:raise ValueError(('unexpected handler',handler))
        counts[handler]=summary
    return dict(top=boxes,movie_timebase=mv_ticks,movie_duration=mv_dur,tracks=counts)
if __name__=='__main__':
    data=audit(Path('sound/score.m4a'))
    print(json.dumps(data,indent=2))
