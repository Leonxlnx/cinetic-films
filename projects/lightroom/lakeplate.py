"""Calibrated shorelines for the second original. The blue-hour photo."""
from device import *
from scipy.ndimage import gaussian_filter1d
SIZE=(4096,2304)
SCALE=SIZE[0]/1280
EDGE=[
 (0,126),(8,116),(16,118),(34,136),(45,135),(74,143),(91,148),(104,168),(115,174),(138,176),
 (150,178),(170,184),(210,191),(239,194),(258,198),(270,193),(280,192),(286,187),(295,189),(307,198),
 (325,201),(343,204),(361,199),(374,197),(384,194),(399,198),(410,201),(427,205),(447,213),(468,212),
 (481,206),(499,203),(510,207),(529,212),(542,213),(555,217),(574,220),(588,217),(602,222),(624,226),
 (642,226),(650,225),(656,220),(665,222),(669,216),(672,218),(675,222),(683,221),(688,215),
 (694,219),(704,220),(712,216),(716,213),(717,197),(722,188),(731,184),(736,171),(742,163),
 (748,144),(752,145),(754,141),(756,128),(763,120),(769,121),(778,129),(787,139),(798,160),
 (800,167),(807,176),(818,178),(826,184),(844,194),(857,202),(868,212),(881,222),(905,228),
 (930,237),(960,242),(995,236),(1028,226),(1068,221),(1100,211),(1160,192),(1220,181),(1280,168)]
SHORE=[
 (0,312),(64,311),(94,309),(179,310),(263,310),(384,307),(457,309),(524,309),(601,307),
 (656,308),(706,306),(763,305),(789,307),(840,306),(892,309),(934,309),(940,308),(1007,313),(1049,319),
 (1088,324),(1120,325),(1167,328),(1230,330),(1280,332)]
LEFT=[(136,378),(140,370),(135,363),(147,354),(154,353),(162,340),(179,325),(199,314),
      (217,304),(239,293),(252,278),(276,268),(303,269),(328,278),(350,292),(363,301),
      (390,316),(404,332),(432,354),(448,376),(455,386),(453,388),(458,393),(443,394),
      (412,392),(389,394),(361,394),(313,393),(275,390),(250,390),(221,392),(186,393),(157,394),(140,391),(132,385)]
CENTRE=[(499,354),(517,342),(529,334),(541,325),(566,313),(583,317),(596,337),(633,349),
        (665,354),(674,360),(688,365),(679,373),(672,375),(668,379),(649,378),(615,379),(571,379),
        (551,380),(524,381),(511,378),(502,375)]
RIGHT=[(1087,329),(1093,315),(1101,306),(1113,308),(1131,312),(1150,321),(1167,326),
       (1173,328),(1198,332),(1220,350),(1240,361),(1260,373),(1260,378),(1283,390),(1283,462),
       (1240,463),(1200,469),(1167,476),(1131,453),(1081,455),(1078,427),(1067,417),(1080,407),
       (1079,392),(1085,370),(1094,344),(1100,339)]
NEAR=[(1285,402),(1238,459),(1228,478),(1229,507),(1232,510),(1226,541),(1190,546),(1205,537),(1186,506),
      (1148,457),(1130,454),(1092,450),(1082,451),(1068,458),(1029,472),(1013,489),(1010,501),(1013,509),
      (1050,522),(1098,533),(1134,551),(1152,555),(1184,552),(1172,558),(1119,555),(1075,558),
      (1052,572),(1040,576),(1017,583),(980,582),(942,588),(910,584),(888,596),(879,604),(854,611),
      (837,618),(821,628),(815,648),(817,678),(820,712),(819,728),(1284,728)]
def line_at(vertices):
    return np.interp(np.arange(SIZE[0])/SCALE,*zip(*vertices)).astype('f4')*SCALE
def sheet(vertices):
    matte=np.zeros(SIZE[::-1],'u1')
    cv.fillPoly(matte,[np.int32(np.round(np.array(vertices)*SCALE))],255,lineType=cv.LINE_AA)
    return matte
def color_edge(pic):
    # Locate the real silhouette around the guide, preserving the tiny
    # steps and imperfections that make the ridge recognizable.
    y=line_at(EDGE)
    h,w=pic.shape[:2];x=np.arange(w)
    r=pic[:,:,2].astype('f4')
    r=cv.GaussianBlur(r,(3,3),.73)
    gy=cv.Sobel(r,cv.CV_32F,0,1,ksize=3)
    bands=np.arange(-41,42)[:,None]
    sample=(np.round(y)[None,:]+bands).astype('i4')
    score=-gy[sample,x]*np.exp(-.5*(bands/17.)**2)
    k=score.argmax(0)
    crest=sample[k,x]
    weight=np.clip((score[k,x]-18.)/69.,0.,1.)
    ridge=crest*weight+y*(1.-weight)
    ridge=gaussian_filter1d(ridge,.72)
    return np.uint8(np.clip((ridge[None,:]-np.arange(h)[:,None])*.47+.5,.0,1.)*255.)
def detail(pic,mask,width,where,upper,lower):
    # Keep vegetation while retaining the water just beyond the grass.
    y0,y1,x0,x1=[round(q*SCALE) for q in where]
    a=mask[y0:y1,x0:x1]
    k=cv.getStructuringElement(cv.MORPH_RECT,(width,width))
    zone=cv.dilate(a,k)>7
    core=cv.erode(a,k)>127
    val=pic[y0:y1,x0:x1].astype('f4')@np.array([.56,.36,.08],'f4')
    cut=np.clip((upper-val)/(upper-lower),0.,1.)
    a[:]=np.uint8(np.where(core,1.,zone*cut)*255.)
def generate():
    pic=cv.resize(cv.imread(str(SRC/'blue.jpg')),SIZE,interpolation=cv.INTER_AREA)
    h,w=pic.shape[:2]
    sky=color_edge(pic)
    shore=sheet([(0,720),*SHORE,(1280,720)])
    left=sheet(LEFT);centre=sheet(CENTRE);right=sheet(RIGHT);near=sheet(NEAR)
    detail(pic,centre,109,(310,376,468,712),54.,28.)
    detail(pic,near,136,(559,720,774,1070),121.,48.)
    detail(pic,near,57,(450,510,1002,1107),155.,61.)
    detail(pic,near,19,(404,532,1220,1280),125.,52.)
    detail(pic,right,41,(330,451,1047,1117),142.,36.)
    dry=np.maximum.reduce([left,centre,right,near])
    water=cv.min(shore,255-dry)
    smooth=lambda a:cv.GaussianBlur(a,(5,5),.72)
    water=smooth(water);sky=smooth(sky)
    plate=cv.cvtColor(pic,cv.COLOR_BGR2RGBA);plate[:,:,3]=sky
    # Value below the skyline also identifies the foreground actors.
    actor=np.zeros((h,w),'u1')
    actor[left>127]=42;actor[centre>127]=91;actor[right>127]=138;actor[near>127]=201
    masks=np.stack((water,smooth(shore),actor),2)
    np.save(TEX/'lake.npy',plate);np.save(TEX/'banks.npy',masks)
    cards=np.stack((left,centre,right,near),2)
    np.save(TEX/'actors.npy',smooth(cards))
    for name,p in [('water',water),('sky',sky)]:
        src=cv.resize(pic,(1280,720),interpolation=cv.INTER_AREA)
        matte=cv.resize(p,(1280,720),interpolation=cv.INTER_AREA)
        a=matte[:,:,None].astype('f4')*.57/255.
        display=np.uint8(np.clip((1.-a)*src+a*np.array([27,38,243]),0.,255.))
        cv.imwrite(str(ROOT/'research'/f'dusk-{name}.jpg'),display,[cv.IMWRITE_JPEG_QUALITY,96])
    print('Water',np.mean(water/255.),'Sky',np.mean(sky/255.),flush=True)
if __name__=='__main__':generate()
