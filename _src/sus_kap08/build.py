"""Rebuild the SuS Kap. 8 pages:  python3 _src/sus_kap08/build.py  (run from the repo root)."""
import os, sys, importlib
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [HERE, os.path.dirname(HERE)]          # page scripts + common.py, pzlib.py
OUT = os.path.join(ROOT, "sus", "kap08")
os.makedirs(OUT, exist_ok=True)
for mod, fn in [("p_pol_nullstellen_z", "pol-nullstellen-z.html")]:
    open(os.path.join(OUT, fn), "w").write(importlib.import_module(mod).HTML)
print("built", OUT)
