"""Writes the Ifrit Mask Stalker run prefs into the save (docs/SAVE.md): level-up order, limits, banish-at-limit,
run banishes, favourites, start / job skills and the 4 Plagiarism copies. The game MUST be closed.
Run: py -3 apply_stalker_prefs.py   (save_file.write_profile backs up profile.json first)."""
import subprocess, sys
sys.path.insert(0, r"<project>\Midgard Editor")
import save_file as sf

if "MidgardSurvivors.exe" in subprocess.run(["tasklist"], capture_output=True, text=True).stdout:
    sys.exit("The game is running: close it first, nothing was written.")

d, _ = sf.read_profile(); s = d["settings"]
K = "thief@1"                                     # Thief prefs split by job path: @0 Assassin, @1 Rogue / Stalker
order = ["back_stab", "signum_crucis", "dex", "luk", "str", "meltdown", "weapon_perfection", "intimidate", "full_strip",
         "envenom", "vultures_eye", "gangster_paradise", "agi"]
lim = {"back_stab": 150, "signum_crucis": 150, "luk": 174, "str": 165, "meltdown": 150, "weapon_perfection": 135, "intimidate": 125,
       "full_strip": 6, "envenom": 5, "vultures_eye": 4, "gangster_paradise": 2, "agi": 20}
bans = ["stat:vit", "stat:int"] + ["skill:" + x for x in ("double_attack", "double_strafe", "first_aid", "improve_dodge", "preserve",
                                                          "raid", "reject_sword", "snatcher", "steal", "throw_stone")]
have = set(d["plagiarism"])
for x in ("signum_crucis", "meltdown", "weapon_perfection", "assassin_cross_sunset"):
    assert x in have, "not plagiarized yet: " + x
s["pick_paths"]["thief"] = dict(s["pick_paths"].get("thief", {}), split=True, target=1)   # run start uses the Rogue prefs
s["pick_order"][K] = order
s["pick_limits"][K] = {k: float(v) for k, v in lim.items()}
s["pick_bans"][K] = list(lim)                     # banish each one when it reaches its limit
s["run_bans"][K] = bans
s["run_favs"][K] = ["back_stab", "signum_crucis"]
s["start_skill_thief"] = "envenom"
s["job_skill_rogue"] = "back_stab"; s["job_skill_stalker"] = "back_stab"
d["plagiarism_on"] = ["signum_crucis", "meltdown", "weapon_perfection"]   # PLAGIARISM_ACTIVE 3 (max 2 multipliers)
d["plagiarism_pick"] = "assassin_cross_sunset"                            # PLAGIARISM_ANY 1
sf.write_profile(d)
print("written:", len(bans), "banishes, order", len(order))
