"""Rebuild the final audio stems and test a standalone private AAC copy."""
from common import *
import mix,evidence
if __name__=='__main__':
    mix.master()
    evidence.audio_trial()
