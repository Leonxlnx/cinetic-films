from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
import replay_earlier,page_checks,score_contacts
replay_earlier.check()
print(page_checks.sources(),flush=True)
page_checks.preflight()
score_contacts.refresh()

