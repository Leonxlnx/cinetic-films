"""Static breakpoints and edited audio only. Use the shared queue."""
from project import *
import argparse

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--skip-audio',action='store_true')
    parser.add_argument('--skip-vectors',action='store_true')
    arg=parser.parse_args()
    if not arg.skip_vectors:
        import collateral
        collateral.export_outputs()
    check()
    if not arg.skip_audio:
        import mix,sync
        mix.full()
        sync.verify(D/'scratch/aac-test.m4a',D/'scratch/test-matches.json',report=D/'scratch/test-search.json')

if __name__=='__main__':main()
