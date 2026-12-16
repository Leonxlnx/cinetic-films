"""Windward | the movement around the skipper's wink."""
from listening import *
from design import sheet
def study():
 if '--perch' in sys.argv:
  sheet('perch',[1098,1112,1118,1121,1124,1126,1128,1132,1138,1141,1145,1149,1153,1159,1171,1183],464,4,[1126,1132,1138,1145])
  return
 sheet('leeward',[1029,1057,1070,1086,1096,1109,1121,1131,1138,1148,1159,1171,1183,1194,1211,1233],464,4,[1109,1131,1148,1171])
if __name__=='__main__':study()
