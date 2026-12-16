"""The revised print passage, earliest opening contacts and final reading checks."""
import bench as b
import os,sys,math
from PIL import Image,ImageDraw,ImageFont
from cut import Sensor
import assay,joins,readout,phone,optics,contact_clock

def plate_board():
 from board import contact
 contact('cut','registration', [2396,2414,2420,2427,2431,2437,2451,2471,2476,2482,2498,2506],448,3)
 contact('cut','contacts', [115,119,122,124,127,131,331,334,340,500,501,505,861,868,872],368,3)

def check():
 b.budget()
 contact_clock.score()
 assert not assay.examine()
 b.budget()
 optics.each()
 optics.trace()
 b.budget()
 joins.inspect('104,119,122,133,334,500.5,872,2376,2384,2402,2414,2449,2462,2491,2505,2509,2511,2533,2540,2542,2592',480)
 plate_board()
 b.budget()
 readout.examine({504,2425,2481})
 b.budget()
 phone.probe()
 print('Final optical checks',b.utc(),flush=True)
if __name__=='__main__':
 assert os.getenv('CINETIC_JOB_CAPPED')
 check()
