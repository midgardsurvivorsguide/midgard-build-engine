import sys, json, copy
sys.path.insert(0, r"<project>\builds\model")
import heal_model_028 as hm
d = json.load(open(r"<project>\builds\model\heal_final.json"))
x = copy.deepcopy(d["build"]); print(round(hm.smooth_score(hm.state(x)), 2))
