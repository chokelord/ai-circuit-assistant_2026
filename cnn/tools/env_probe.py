"""Test Python version, architecture and optionally installed AI packages.
No embedded Python code in PowerShell -c strings (Windows PowerShell 5.1 safe)."""
import argparse
import sys
import struct

p = argparse.ArgumentParser()
p.add_argument('--minimal', action='store_true')
p.add_argument('--packages', action='store_true')
args = p.parse_args()
print('[CHECK] Python:', sys.version.replace('\n', ' '))
print('[CHECK] Python executable:', sys.executable)
print('[CHECK] Python pointer size:', struct.calcsize('P') * 8, 'bits')
if sys.version_info[:2] != (3, 12) or struct.calcsize('P') != 8:
    raise SystemExit('[ERROR] Requires 64-bit Python 3.12')
if args.packages:
    import torch
    import numpy
    from PIL import __version__ as pillow_version
    print('[OK] PyTorch', torch.__version__)
    print('[OK] NumPy', numpy.__version__)
    print('[OK] Pillow', pillow_version)
print('[OK] Interpreter validated')
