"""Load the same pure event checker used by the standalone reconciliation job."""
from pathlib import Path

RECON = (Path(__file__).resolve().parent/'demo_reconcile2.py').read_text()
EVENTS = RECON[RECON.index('def history('):RECON.index('# END shared event checks')]
exec(compile(EVENTS, 'demo_reconcile2.py:history', 'exec'))
