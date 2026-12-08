"""Run decomp_ind.py / dumpdata.py with an extra patch pack layered on top.
usage: py -3.14 run_with_patch.py <extra.pck> <script.py> <args...>"""
import sys, runpy
sys.path.insert(0, r"<project>\Midgard Editor")
import game_files as gf
extra = sys.argv[1]
_orig = gf.pack_paths
gf.pack_paths = lambda g: _orig(g) + [extra]
script = sys.argv[2]
sys.argv = [script] + sys.argv[3:]
runpy.run_path(script, run_name="__main__")
