"""Workprint contact sheets."""
from strips import *
def opening(prefix='launch-a'):
    import launch
    a=[4,23,36,43,59,75,84,95,101,108,119,135,174,216,225,230,235,243,250,253,254,260,266,273,281,293,294,302,317,329,339,371,396,419,431,449,464,491,504,512]
    sheet(launch.scene,a,prefix,4,448)
def sequence(prefix='run-a'):
    import route
    a=[508,519,535,558,582,594,606,614,619,629,643,655,673,679,685,696,710,722,731,738,744,753,772,787,806,827,855,883,900,923,947,968,984,995,1013,1034,1059,1070,1083,1097,1113,1125,1137,1153,1165,1180,1209,1215,1232,1254,1270,1294,1321,1349,1371,1388,1401,1410,1434,1462]
    sheet(route.scene,a,prefix,4,432)
def landing(prefix='end-a'):
    import end
    a=[2040,2053,2069,2078,2086,2098,2110,2120,2134,2147,2157,2172,2183,2193,2208,2222,2230,2243,2250,2259,2275,2293,2310,2340,2385,2445,2475,2500,2515,2531,2548,2580,2590,2620,2643,2686]
    sheet(end.scene,a,prefix,4,448)
if __name__=='__main__':
    targets=sys.argv[1:]
    if targets==['open:a']:targets+=['run:a','end:a']
    for a in targets:
        command,_,suffix=a.partition(':')
        {'open':opening,'run':sequence,'end':landing}[command](command+'-'+(suffix or 'a'))
    if 'open:a' in targets:
        import listening
        listening.output('mix-preview',quick=True)
        p=H/'review/mix-preview.wav'
        print(listening.loud(listening.read_audio(p)),flush=True)
        print(listening.compare(p,write_to=H/'review/contact-check.json'),flush=True)
        import picture
        timing=[]
        for frame in [84,244,313,422,542,789,933,1116,1320,1543,1698,1829,1862,1881,1985,2055,2226,2316,2416,2506,2592]:
            guard.budget(H,10)
            t0=time.perf_counter();cpu=time.process_time()
            c,buf=new_canvas(1920,1080)
            picture.scene(c,float(frame))
            wall=time.perf_counter()-t0
            rec=dict(frame=frame,wall_ms=round(wall*1000),cpu_ms=round((time.process_time()-cpu)*1000),min_a=int(buf[:,:,3].min()))
            print(rec,flush=True)
            timing.append(rec)
        (H/'review/timing-a.json').write_text(json.dumps(timing,indent=2))
