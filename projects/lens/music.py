"""One uninterrupted score assembly for the full travel film."""
from score import *
from middle import suite,cloth_and_glass
LENGTH=44.6
def lights_and_kitchen(s):
    # The high guitar takes the image from the mount into the bowl.
    levels=[
        (0.,-13.),(.453,-7.2),(.72,-5.7),(1.58,-4.1),(1.93,-4.8),(2.42,-5.62),
        (2.93,-6.),(3.08,-10.7),(3.38,-7.2),(4.06,-5.4),(4.53,-7.1),(4.77,-4.3),
        (5.4,-3.8),(5.87,-4.7),(6.12,-8.6),(6.55,-7.),(6.83,-4.7),
        (7.58,-3.76),(8.22,-4.3),(9.05,-3.9),(9.79,-4.34),
        (10.53,-5.81),(10.69,-9.41),(10.89,-7.32),(11.13,-6.84),
        (11.32,-10.31),(11.48,-9.27),(11.87,-4.88),(12.47,-4.29),
        (12.938,-5.13),(13.23,-4.54),(13.711,-5.68),(14.237,-5.31),
        (14.69,-4.62),(15.1,-3.89),(15.63,-4.53),(16.15,-4.7),(16.706,-5.17)]
    s.music_at(175.766,19.28,16.741,levels,fi=.575,fo=.481)
    # The last cut overlaps the shared F, A-flat, C chord. The original
    # recording's last drum strike is reserved for the drop on glass.
    levels=[
        (0.,-6.019),(.513,-5.32),(1.083,-4.04),(1.459,-7.682),(1.81,-4.46),
        (2.103,-4.263),(3.1,-4.65),(3.382,-6.98),(3.84,-5.31),(4.223,-4.24),
        (4.513,-7.82),(4.694,-6.217),(5.119,-4.017),(5.913,-3.759),
        (6.84,-3.71),(7.7,-4.121),(8.079,-4.3),(9.21,-7.46)]
    s.music_at(235.892,35.406,LENGTH-35.406,levels,fi=.512,fo=1.13)
def broth_and_pen(s):
    hit=s.take
    hit('water8',27.927,'Steam drifting off the sauce',-34.6,18.11,17.74,21.633,1.08,-.32,2010,11700,.34,.81,room=-29.)
    hit('water8',27.387,'Sauce slides down the far strand',-33.,15.323,15.144,15.681,1.12,-.05,1239,9642,.118,.181,room=-22.)
    hit('water6',28.061,'A last ripple under the strand',-29.1,.173,.088,.499,1.184,.084,249,8840,.071,.177,room=-18.)
    hit('impactWood_light_002',28.534,'Chopsticks settle',-31.4,.001,rate=.92,pan=-.35,hp=314,lp=6730)
    hit('cloth4',28.992,'Up to the bamboo tip',-26.8,.091,.031,.31,.627,-.21,64,6417,.047,.106,True)
    hit('impactWood_medium_002',29.187,'A tiny turn of the wood',-30.8,.001,rate=.81,pan=.19,hp=339,lp=7439)
    hit('water8',29.782,'The amber bead collects',-27.,13.68,13.49,14.061,.61,.09,73,3384,.194,.23,True)
    hit('impactGlass_light_002',29.963,'Last contact with the chopsticks',-32.4,.001,rate=1.37,pan=.04,hp=716,lp=12610,room=-13.6)
    hit('water6',29.981,'The thread lets go',-23.9,.162,.11,.394,1.227,-.06,161,8964,.019,.119)
    hit('cloth3',30.413,'Down past the blue rim',-28.2,.169,.054,.364,.571,-.17,51,2711,.119,.182,True)
    hit('water1',30.622,'First contact with the broth',-21.1,.327,.239,.731,.836,.01,73,12421,.047,.237,room=-15.3)
    hit('impactPlate_heavy_003',30.642,'Sound under the surface',-26.5,.003,rate=.516,pan=.0,hp=51,lp=2107,room=-15.)
    hit('water6',30.737,'Crown rises',-24.6,.172,.095,.747,.858,-.16,83,5400,.043,.194,room=-17.)
    hit('water8',30.799,'Fine spray beside the crown',-30.3,15.256,15.181,15.767,.862,.36,1764,14400,.082,.177)
    hit('water1',31.041,'Returning bead',-28.5,1.712,1.608,2.067,1.31,-.04,373,9811,.055,.139,room=-19.)
    hit('water8',31.423,'Wave over the shallows',-30.2,9.886,9.674,10.531,1.12,-.22,1378,11060,.179,.374)
    hit('impactPlate_light_003',31.784,'Porcelain catches light',-32.1,.003,rate=1.21,pan=.49,hp=714,lp=8370)
    hit('impactBell_heavy_002',32.147,'First turn of the pink curl',-31.4,.004,rate=.792,pan=-.11,hp=236,lp=4145,room=-14.4)
    hit('water1',32.461,'A glint runs outward',-31.8,2.676,2.509,3.012,1.21,.38,1274,10491,.084,.162,True)
    hit('slime_000',32.941,'First wet edge lifts',-31.2,.132,.068,.326,.61,-.32,339,6840,.044,.126,room=-24.)
    hit('water8',33.461,'The thread rises',-27.8,10.123,9.829,10.57,.733,-.22,389,7331,.197,.159,True)
    hit('impactGlass_medium_002',33.719,'The loop starts to close',-33.,.002,rate=.89,pan=-.17,hp=369,lp=4980,reverse=True,room=-18.)
    hit('cloth2',33.993,'The loop fills the lens',-27.9,.114,.023,.383,.781,-.31,73,3754,.074,.203)
    hit('impactGlass_light_002',34.05,'Capital O',-28.6,.001,rate=.774,pan=-.35,hp=402,lp=8537,room=-15.)
    hit('water1',34.424,'First terminal',-31.7,1.737,1.563,2.12,1.12,-.21,747,8376,.107,.177)
    hit('slime_000',34.817,'Wet through the m',-31.7,.405,.21,.484,1.07,.251,438,8111,.089,.056,True,room=-23.)
    hit('water6',35.169,'The last turn of more',-31.2,.27,.11,.49,1.31,.49,227,9100,.086,.093)
    hit('impactGlass_light_001',35.393,'Comma lands',-28.4,.001,rate=.98,pan=.652,hp=544,lp=10240,room=-16.)
    hit('water8',35.612,'The p drops under the line',-29.1,13.697,13.551,13.984,1.09,-.45,143,8411,.052,.171)
    hit('impactPlate_light_002',35.872,'Over the l',-31.4,.001,rate=1.19,pan=-.32,hp=371,lp=8700,room=-17.)
    hit('slime_000',36.298,'Curl of the s',-32.3,.16,.017,.336,.886,.23,362,10547,.117,.127)
    hit('water8',36.614,'Last upward flourish',-30.1,15.348,15.171,15.651,.94,.46,577,8714,.093,.239,True)
    hit('water6',36.934,'The little period',-25.3,.176,.107,.369,1.33,.564,227,9463,.028,.093,room=-12.3)
    hit('impactGlass_light_004',36.948,'The glint on the period',-29.4,.001,rate=1.17,pan=.59,hp=359,lp=11700,room=-12.)
    hit('water8',37.843,'Steam at the far side',-35.,18.412,17.81,20.288,1.12,.24,2174,11390,.47,.692)
def clear_the_pane(s):
    hit=s.take
    hit('water8',38.107,'The period slips free',-30.8,13.674,13.491,13.889,.964,.34,258,6948,.087,.11)
    hit('impactGlass_light_002',38.267,'An inverted shopfront',-30.6,.001,rate=.68,pan=.28,hp=516,lp=7391,reverse=True,room=-16.)
    hit('cloth2',38.523,'Falling with the last stop',-28.9,.114,.019,.376,.544,-.084,59,5419,.031,.236,True)
    hit('rain',38.927,'All the street inside it',-30.9,3.8,3.347,5.92,.887,-.19,654,9721,.38,1.187,room=-24.)
    hit('water6',39.147,'Small pearls skimming past',-31.4,.221,.112,.419,1.811,.23,598,10684,.068,.071)
    hit('water1',39.536,'The shadow under the bead',-29.1,1.766,1.622,2.139,.683,-.06,82,3608,.119,.122,True)
    hit('water8',39.924,'Close against wet glass',-24.6,13.619,13.48,14.162,.579,-.17,78,7944,.223,.126,True)
    hit('impactPlate_heavy_003',40.,'Under the pane',-25.3,.003,rate=.638,pan=.0,hp=51,lp=2571,room=-17.4)
    hit('impactGlass_light_004',40.,'Blue pupil',-25.2,.001,rate=.859,pan=-.03,hp=289,lp=9447,room=-12.3)
    hit('water1',40.02,'The last drop spreads',-21.4,.327,.218,.861,1.089,.07,81,11679,.076,.314,room=-16.2)
    hit('water6',40.194,'Follow the edge of the wash',-25.9,.173,.088,.961,.741,.33,171,8536,.091,.337)
    hit('water8',40.316,'Tiny beads swept to the left',-29.6,15.256,15.088,16.393,.839,-.54,1886,11013,.128,.438,room=-22.)
    hit('water6',40.682,'A drop catches on the green',-28.2,.211,.098,.649,.944,.42,719,10641,.078,.181)
    hit('cloth3',41.121,'Pull back from the mark',-31.3,.169,.054,.364,.552,.097,71,3517,.119,.19)
    hit('water1',41.512,'Last bead off the edge',-28.6,1.73,1.619,2.171,1.238,-.43,418,8960,.093,.239)
    hit('impactBell_heavy_002',41.98,'The street rings out',-31.7,.004,rate=1.169,pan=.04,hp=314,lp=6130,room=-12.2)
    hit('rain',42.279,'Beyond the glass',-39.2,3.2,1.52,5.724,1.071,.024,839,7190,.924,1.388,room=-60.)
def compose():
    s=Score(LENGTH)
    suite(s)
    s.night();s.lamps();cloth_and_glass(s)
    lights_and_kitchen(s)
    s.sign(t=20.,var=2)
    broth_and_pen(s)
    clear_the_pane(s)
    return s
if __name__=='__main__':
    s=compose()
    y=s.finish()
    print(len(y),len(s.cues),flush=True)

