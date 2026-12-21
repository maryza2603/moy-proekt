"""Verify the current brand-matched edition."""
from pathlib import Path
import runpy
runpy.run_path(str(Path(__file__).with_name('verify-v3.py')), run_name='__main__')
