"""Frame-zero positions shared by writing, the measured string and the score."""
KEYS=((1417,1427,1437),(1902,1912,1922),(2337,2347,2357))
STROKES=(
    ((689,.32),(699,.61),(709,.75),(790,.69),(800,.39),(810,.23)),
    ((2094,.70),(2114,.34),(2135,.24),(2175,.35),(2185,.54),(2205,.79)),
)


def stroke(take,index):
    frame,position=STROKES[take][index]
    number=(index+take)%4
    speed=.66+.09*number
    return frame,position,number,speed
