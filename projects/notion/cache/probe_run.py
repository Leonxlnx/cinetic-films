"""Run checks against the staged edits while the V03 proxy is source-locked."""
import sys
sys.argv.append('--test')
from boundaries import *
import stride_revision
sys.modules['stride_check']=stride_revision
import checks
checks.review()

