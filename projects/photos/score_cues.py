"""Editorial frame scale. One signature mechanism and the actual touch of a finger."""
from dataclasses import dataclass,asdict
from score import F
@dataclass(frozen=True)
class Event:
    frame:int
    action:str
    take:str=''
    level:float=-20.
    pan:float=0.
    speed:float=1.
    offset:float=0.
    music_beat:int=0

# id, leading edge in the original recording, duration, pre-roll (ms), high-pass Hz
TAKES={
 'key1':(1428,.093,.047,3,510),
 'key2':(1428,.150,.072,4,490),
 'key3':(1428,.243,.045,4,350),
 'key4':(1428,.292,.034,3,420),
 'key5':(1428,.330,.075,4,455),
 'key6':(1428,.608,.040,3,420),
 'key7':(1428,.652,.060,4,450),
 'key8':(1428,.721,.052,4,370),
 'pad1':(1428,1.165,.061,6,180),
 'pad2':(1428,1.230,.054,3,170),
 'pad3':(1428,1.685,.062,5,220),
 'pad4':(1428,1.751,.043,3,200),
 'pad5':(1428,2.211,.064,5,185),
 'pad6':(1428,2.277,.056,3,214),
 'pad7':(1428,2.340,.042,4,211),
 'pad8':(1428,2.387,.109,4,240),
 'detent':(2818,.038,.049,12,510),
 'lock':(2818,.093,.165,6,330),
 'wind':(2818,.527,.157,13,390),
 'expose':(11,1.25615,.389,15,427),
 'release':(11,3.45615,.437,16,477),
 'flame':(778358,12.754,1.52,25,132),
}
def pulse(i,action):return Event(F(i),action,music_beat=i)
def events():
    """Onsets measured in source seconds. Negative offsets are intentional anticipation, in ms."""
    actions=[
        pulse(115,'Memories rise under the product name'),
        pulse(116,'The app header takes over'),
        pulse(117,'Follow the day down to Photos'),
        Event(107,'Open classic search','pad1',-18,.33,.978),
        Event(147,'Type b','key1',-25,.02,1.17),
        Event(157,'Type a','key3',-23,-.27,1.06),
        Event(165,'Type the first l','key4',-22,.22,1.13),
        Event(171,'Type the second l','key4',-22,.23,1.04),
        Event(187,'Type the first o','key6',-24,.25,1.12),
        Event(194,'Type the second o','key6',-26,.23,1.03),
        Event(203,'Type n','key3',-21,.06,1.19),
        Event(220,'Type s','key8',-21,-.19,1.05),
        Event(240,'Submit balloons','pad6',-20,.25,.94),
        Event(264,'First matching exposures arrive','expose',-16,-.04,1.15,-3),
        Event(368,'Choose the 6:09 exposure','pad2',-18,0,1.01),
        Event(433,'Favorite the picture','lock',-15,.21,1.31),
        Event(484,'Open the photo menu','pad1',-16,.27,.945),
        Event(548,'Open Create','pad7',-17,.1,.91),
        Event(630,'Select Cinematic photo','pad8',-15,-.05,.94),
        pulse(136,'A still becomes a moving view'),
        pulse(140,'The moving view resolves into the phone'),
        Event(892,'Save the cinematic photo','wind',-19,.19,1.18),
        Event(945,'Hold the saved clip on the day grid','pad1',-20,.21,.92),
        Event(963,'The clip selects under the thumb','detent',-20,.2,1.24),
        Event(991,'Sweep through the next pictures','key4',-22,.18,1.01),
        Event(1012,'Reach the first row boundary','key6',-24,-.17,1.15),
        Event(1048,'Complete the selection of ten','pad4',-20,-.26,1.07),
        Event(1088,'Choose Create from the selection','pad7',-18,.21,1.042),
        Event(1154,'Open Video maker','wind',-19,.01,1.21),
        pulse(152,'The chosen pictures run along the edit track'),
        Event(1284,'Open Music','pad2',-18,0,.948),
        Event(1366,'Choose On device','pad3',-16,-.24,1.04),
        Event(1414,'Preview So Good','detent',-19,-.18,1.14),
        Event(1481,'Select the recording','lock',-16,.18,1.21),
        Event(1596,'Match beats','pad8',-15,.16,.941),
        pulse(165,'Pick up the right trim handle'),
        pulse(166,'Align it with the music'),
        Event(1707,'Play the result','key1',-22,-.27,1.02),
        pulse(167,'Begin the moving preview'),
        Event(1743,'A real burner catches at the basket','flame',-11.75,.04,1.,-3),
        pulse(170,'Cut inside the canopy'),
        Event(F(170.5),'Step outside on the half beat',music_beat=170.5),
        pulse(172,'The yellow envelope clears the ridge'),
        pulse(174,'Register the near striped canopy'),
        pulse(175,'Match the stripe against open ground'),
        pulse(177,'A wider view of the landing line'),
        pulse(178,'Cross the panorama'),
        pulse(181,'Reach first light'),
        pulse(184,'The playhead reaches the end'),
        Event(2299,'Save the video','lock',-16,.16,1.03),
        Event(2364,'Open the share sheet','pad2',-16,-.21,.978),
        Event(F(189),'Choose Create link in the illustrative share sheet','wind',-19,-.18,1.05),
        Event(F(191),'Copy the illustrative link preview','detent',-18,.19,1.06),
        pulse(192,'Reveal the Google Photos signature'),
    ]
    return sorted(actions,key=lambda a:a.frame)

