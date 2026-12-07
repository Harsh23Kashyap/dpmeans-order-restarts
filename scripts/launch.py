"""Run one command with a gzip receipt: launch.py <receipt.json.gz> -- <command ...>."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "toolkit"))
from prt import integrity

receipt, cmd = sys.argv[1], sys.argv[sys.argv.index("--") + 1:]
r = integrity.run_with_receipt(cmd, receipt, timeout=3600)
sys.stdout.write(r["stdout"])
sys.stderr.write(r["stderr"])
sys.exit(r["returncode"] if r["returncode"] is not None else 124)
