"""Compatibility entry point. New Bash hook calls panel.py directly."""
import sys
from panel import record
if __name__ == '__main__':
    record('main',int(sys.argv[1]),*sys.argv[2:5])
