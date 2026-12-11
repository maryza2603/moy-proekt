"""Build the current illustrated edition. First edition is preserved in v1-schemes."""
from pathlib import Path
import runpy
runpy.run_path(str(Path(__file__).with_name('assemble-v2.py')), run_name='__main__')
