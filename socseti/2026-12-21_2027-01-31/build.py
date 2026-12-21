"""Build the current brand-matched edition. Previous editions are retained."""
from pathlib import Path
import runpy
runpy.run_path(str(Path(__file__).with_name('assemble-v3.py')), run_name='__main__')
