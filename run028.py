"""Run any heal_*.py script under the 0.2.8 rules: `py -3.14 run028.py heal_run.py 565`. Outputs land in out028/."""
import sys, runpy
sys.path.insert(0, r"<project>\builds\model")
import heal_model_028
sys.modules["heal_model"] = heal_model_028
script = sys.argv[1]; sys.argv = sys.argv[1:]
runpy.run_path(script, run_name="__main__")
