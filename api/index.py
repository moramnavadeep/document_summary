import os
import sys
from pathlib import Path

# Ensure root is in path
root_dir = Path(__file__).parent.parent.resolve()
sys.path.insert(0, str(root_dir))

from run_ui import app
