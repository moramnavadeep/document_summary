import os
import sys
from pathlib import Path

current_dir = Path(__file__).parent.resolve()
sys.path.insert(0, str(current_dir))

# Also include parent
sys.path.insert(0, str(current_dir.parent.parent))

try:
    from run_ui import app
except Exception:
    from app.main import app
