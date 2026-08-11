
# Tells what is project root
from pathlib import Path
import sys

ROOT = Path(__file__).resolve() if "__file__" in globals() else Path.cwd()

while not (ROOT / "notebooks").exists():
    if ROOT.parent == ROOT:
        raise RuntimeError("Could not find project root containing 'notebooks'")
    ROOT = ROOT.parent

sys.path.insert(0, str(ROOT))
