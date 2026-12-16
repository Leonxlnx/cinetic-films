"""Foley for the shop and device, timed to the camera motions and the touch plane."""
from score import *
def cloth_and_glass(s):
    hit=s.take
    hit('cloth1',8.826,'Wind catches the right curtain',-24.8,.131,.011,.486,.77,-.44,53,6944,.04,.19)
    hit('clothBelt',8.953,'Cloth whips past the lens',-27.,.552,.283,.72,.86,.37,209,8600,.097,.083,room=-16.)
    hit('impactWood_medium_002',9.031,'Wooden rail',-30.5,.002,rate=.81,pan=.61,hp=124,lp=5470)
    hit('rain',9.151,'Rain under the eaves',-34.6,4.782,4.31,9.43,1.02,-.16,235,4127,.21,.56,room=-62.)
    hit('cloth3',9.521,'The lower line turns out',-24.8,.169,.041,.44,.74,-.08,57,7610,.049,.18)
    hit('cloth4',9.688,'Cotton kicks back',-29.1,.091,.032,.347,1.12,-.14,210,6800,.021,.12,room=-24.)
    hit('impactWood_light_003',9.874,'The second hem drops',-32.,.001,rate=.58,pan=.43,hp=169,lp=4210)
    hit('water8',10.456,'Water beads along the cotton',-31.7,4.541,4.269,4.93,.79,-.48,1528,9730,.16,.22)
    hit('clothBelt2',10.859,'Curtain rings',-30.4,.107,.041,.441,.834,.11,950,12500,.023,.24)
    hit('cloth2',10.942,'Left curtain',-27.1,.114,.021,.399,.68,-.57,66,6720,.036,.16,True)
    hit('cloth1',11.064,'Right curtain',-25.3,.131,.029,.53,.77,.57,52,7138,.041,.173)
    hit('impactBell_heavy_003',11.325,'A brass hook takes the load',-29.7,.002,rate=.528,pan=.21,hp=175,lp=3590,room=-13.6)
    hit('water6',11.751,'A drop from the shade',-30.8,.164,.119,.45,1.33,.18,1110,13400,.031,.087)
    hit('spaceEngineLow_002',11.927,'The sound of a single lamp',-34.3,1.86,.97,4.51,.85,.13,66,461,.73,.68,room=-32.)
    hit('rain',12.364,'In the street',-33.,1.24,.84,8.9,1.029,.13,150,7400,.37,.59,room=-62.)
    hit('cloth4',12.583,'A sleeve brushes past',-26.5,.09,.019,.35,.67,-.16,175,7920,.023,.232,True)
    hit('impactMetal_light_003',12.784,'Edge of the glass',-32.1,.007,rate=.78,pan=.23,hp=586,lp=5400,room=-12.2)
    hit('water8',13.204,'Onto the controls',-29.2,12.412,12.19,12.618,.807,-.03,113,3330,.199,.127,True)
    hit('click_001',13.733,'Translate down',-24.9,.001,rate=.923,hp=234,lp=9500,room=-26.)
    hit('switch_006',13.784,'Translate engaged',-26.7,.003,0.,.239,1.21,.08,207,6800,.0001,.116,room=-23.)
    hit('water6',14.299,'The view travels up',-28.6,.165,.084,.54,.841,-.11,112,4870,.107,.089,True)
    hit('tick_002',14.633,'Language control appears',-29.4,.001,rate=.729,pan=-.08,hp=231,lp=8210)
    hit('switch_002',14.954,'Japanese recognized',-26.6,.001,0.,.287,1.02,-.14,141,7210,.0001,.16,room=-26.)
    hit('impactGlass_light_001',14.986,'A glint on the picker',-33.,.002,rate=1.36,pan=.19,hp=710,lp=7901,room=-18.)
    hit('cloth2',15.684,'Hand settles',-28.8,.114,.016,.372,.761,.17,69,4533,.049,.158)
    hit('rain',15.918,'What reaches the microphone',-36.5,4.07,3.8,8.67,1.06,-.31,1498,11250,.23,.49,room=-61.)
    hit('click_001',16.244,'Shutter down',-24.6,.002,rate=.74,pan=.03,hp=286,lp=6200,room=-24.)
    hit('switch_001',16.29,'Capture latch',-23.3,.108,.073,.289,1.27,.04,311,10200,.008,.089,room=-22.)
    hit('click_002',16.364,'Shutter up',-28.1,.001,rate=1.13,pan=.09,hp=318,lp=8270,room=-25.)
    hit('impactGlass_medium_003',16.888,'Change in the glass',-32.6,.005,rate=.608,pan=-.04,hp=317,lp=4510,reverse=True,room=-18.)
    hit('switch_003',16.971,'Ramen on the captured glass',-24.9,.009,0.,.386,.893,.03,231,5940,.001,.147,room=-17.4)
    hit('water1',17.419,'Drop at the edge of the display',-32.9,1.706,1.596,1.988,1.33,-.67,1315,11300,.059,.145)
    hit('cloth3',18.054,'The translated text controls',-29.7,.169,.073,.397,.839,.07,101,4260,.059,.147,True)
    hit('impactWood_light_004',18.219,'Bottom of the sheet',-31.,.001,rate=1.16,pan=.08,hp=143,lp=6420,room=-26.)
    hit('water8',18.949,'Behind the display',-28.6,6.14,5.864,6.45,.654,.07,141,3940,.176,.32)
    hit('cloth1',19.437,'Lowering the phone',-27.4,.131,.031,.534,.72,-.31,72,8200,.058,.24)
    hit('engineCircular_001',19.746,'The first character warms up',-29.1,.458,.27,.917,.721,.18,118,2840,.15,.23)
    hit('impactMetal_medium_001',19.991,'The strand in the paper',-27.3,.002,rate=.553,pan=-.25,hp=216,lp=5219,reverse=True,room=-13.)
def suite(s):
    s.music_at(100.486,0.,20.149,[(0,-12.1),(.4,-11.3),(.52,-15.1),(.93,-11.),(1.23,-7.3),(1.54,-4.68),
       (2.12,-4.34),(2.43,-6.14),(2.71,-4.56),(3.3,-4.44),(3.51,-5.27),
       (3.64,-7.2),(3.86,-5.1),(4.43,-4.7),(5.07,-5.1),(5.5,-4.),(6.34,-3.93),
       (6.81,-7.1),(7.02,-4.9),(7.52,-5.08),(7.69,-6.92),(7.925,-4.34),(8.64,-4.75),
       (8.95,-7.18),(9.27,-4.85),(9.8,-5.84),(10.31,-4.62),(11.,-6.49),(11.632,-4.34),(12.357,-5.33),
       (13.19,-3.87),(13.73,-5.06),(14.27,-3.08),(14.97,-4.64),(15.68,-3.25),
       (16.25,-6.91),(16.65,-4.38),(16.98,-6.83),(17.65,-4.28),(18.45,-4.51),(19.65,-6.25),(20.,-9.17)],fo=.84)
def story(s):
    suite(s)
    s.music_at(175.766,19.28,1.57,[(0.,-13.),(.453,-7.2),(.72,-5.7),(1.57,-4.32)],fi=.575)
    cloth_and_glass(s)

