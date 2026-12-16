"""Separate camera coordinates from measurements made in the decoded file."""
from master import *
from PIL import Image,ImageDraw,ImageFont
from probe import trace
import capture,buttons,opening,lift,lookup,pair
from camera import measured
def projected(rail,t,p):
    return [round(v,3) for v in trace(rail,t,p)[0]]
def film_point(t,w,h,focus=(.17,.18),zoom=1.012):
    # A five-field mean of the recorded warm-colour tracker, in CSS units.
    x,y=measured(t,2)
    s=max(w/1920,h/1080)*zoom
    return x*s+(w-1920*s)*focus[0],y*s+(h-1080*s)*focus[1]
def pair_record(name,frame,a,b):
    return {'subject':name,'frames':[frame-1,frame],'before_xy':a,'after_xy':b,
            'separation_px':round(math.dist(a,b),3)}
def pip_corners(t,floating):
    s,c=canvas(2,2)
    if floating:
        lift.player_mount(c,t)
        w,h=512,288
    else:
        x,y,w,r=lift.air(t)
        h=w*9/16
        mount(c,lift.eye(t))
        pose(c,(w/2,h/2),(x+w/2,y+h/2),1,r,6.8*wave(t,405,13))
    return [project(c,x,y) for x,y in ((0,0),(w,0),(w,h),(0,h))]
def authored():
    rows=[]
    def crossing(name,frame,path_a,pt_a,path_b,pt_b):
        rows.append(pair_record(name,frame,projected(path_a,frame-1,pt_a),projected(path_b,frame,pt_b)))
    crossing('Dive films favicon',88,opening.home_lens,(640,96+624*.416+103+.4-5.5),opening.favicon,(27,23))
    a=pip_corners(437,False)
    continued=pip_corners(438,False)
    b=pip_corners(438,True)
    row=pair_record('Picture-in-Picture window origin',438,[round(v,3) for v in a[0]],[round(v,3) for v in b[0]])
    row['same_frame_438_projection_difference_px']=[round(math.dist(p,q),6) for p,q in zip(continued,b)]
    rows.append(row)
    prior=film_point(1428,512,288)
    x,y=film_point(1429,1064,670,(.18,.36),1)
    crossing('Tracked point on the moving recording',1429,lookup.mezzanine,prior,pair.restored,(x+216,y+50))
    crossing('Crosshair center',2181,buttons.toward_menu,buttons.pointing(2180),capture.drag,capture.region_drag(2181,2181)[0])
    crossing('Copy icon and notebook favicon',2367,capture.drag,capture.CMD,capture.notebook,(25,304))
    crossing('Pointer at the same edit',2367,capture.drag,capture.MOUSE_COPY,capture.notebook,(38,311))
    return rows
def warm_pixels(pixels,crop):
    x,y,x2,y2=crop
    view=pixels[y:y2,x:x2]
    region=(view[...,0]>240)&(view[...,1]>194)&(view[...,2]<150)
    cy,cx=np.where(region)
    if len(cx)<50:raise ValueError('Insufficient colour data for this measurement')
    return [round(float(cx.mean()+x),3),round(float(cy.mean()+y),3)],len(cx)
def measured_bells(path,out):
    # Seek the exact whole second first, then select 29 and 30 frames later.
    selector='select=between(n\\,29\\,30),scale=in_range=tv:out_range=full:in_color_matrix=bt709,format=rgb24'
    cmd=['ffmpeg','-nostdin','-v','error','-xerror','-threads','2','-ss','30','-i',str(path),'-an','-filter_threads','1','-vf',selector,
         '-fps_mode','passthrough','-frames:v','2','-threads','1','-pix_fmt','rgb24','-f','rawvideo','-']
    pictures=np.frombuffer(sp.check_output(cmd),np.uint8).reshape((2,H,W,3))
    assert pictures[0].mean()<90 and pictures[1].mean()>180
    crop=(660,360,1270,550)
    a,area_a=warm_pixels(pictures[0],crop)
    b,area_b=warm_pixels(pictures[1],crop)
    measurement=pair_record('Warm highlights, live bell and ink plate',1830,a,b)
    measurement.update({'crop_xyxy':crop,'rule':'Red > 240 and green > 194 and blue < 150 in full-range RGB. Centroid of this colour range in the stated box.',
                        'pixel_counts':[area_a,area_b]})
    sheet=Image.new('RGB',(1744,684),'#171321')
    text=ImageDraw.Draw(sheet)
    font=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',17)
    for i,arr in enumerate(pictures):
        view=Image.fromarray(arr).crop((536,212,1408,864))
        sheet.paste(view,(872*i,0))
        text.text((872*i+8,658),str(1829+i),fill='#EEE9FC',font=font)
    sheet.save(out/'matched-bells.png',compress_level=3)
    return measurement
def measured_pair(path,out):
    # Measure the two yellow clusters in the actual 2050 poster frame of the
    # movie. The pane pitch is separately identified as a camera projection.
    selector='select=eq(n\\,10),scale=in_range=tv:out_range=full:in_color_matrix=bt709,format=rgb24'
    cmd=['ffmpeg','-nostdin','-v','error','-xerror','-threads','2','-ss','34','-i',str(path),'-an','-filter_threads','1','-vf',selector,
         '-fps_mode','passthrough','-frames:v','1','-threads','1','-pix_fmt','rgb24','-f','rawvideo','-']
    raw=sp.check_output(cmd)
    pixels=np.frombuffer(raw,np.uint8).reshape((H,W,3))
    boxes=[(400,258,651,482),(1320,258,1580,482)]
    a,n=warm_pixels(pixels,boxes[0])
    b,m=warm_pixels(pixels,boxes[1])
    x0=projected(pair.paired,2050,(pair.LEFT,0))[0]
    x1=projected(pair.paired,2050,(pair.RIGHT,0))[0]
    pitch=x1-x0
    delta=[round(a[0]+pitch-b[0],3),round(a[1]-b[1],3)]
    img=Image.frombytes('RGB',(W,H),raw)
    sheet=Image.new('RGB',(1164,342),'#171321')
    for i,x in enumerate((529,1460)):
        sheet.paste(img.crop((x-290,244,x+290,586)),(584*i,0))
    sheet.save(out/'paired-bells.png',compress_level=3)
    return dict(frame=2050,crop_xyxy=boxes,decoded_pixel_counts=[n,m],live_xy=a,illustrated_xy=b,
                projected_pane_spacing_px=round(pitch,3),live_minus_plate_relative_px=delta)
def report(path):
    guard.budget(ROOT,10)
    out=ROOT/'review'
    out.mkdir(exist_ok=True)
    records={'camera_projections':authored(),'decoded_pixel_measurement':measured_bells(path,out),
             'paired_view':measured_pair(path,out)}
    settle(out/'registration.json',records)
    print('Decoded highlight centroids',records['decoded_pixel_measurement'],flush=True)
    print('Relative positions at frame 2050',records['paired_view'],flush=True)
    return records
if __name__=='__main__':report(ROOT/'final.mp4')

