"""Motor de dano do Midgard Survivors.

Cada módulo espelha funções do jogo. ENGINE_SOURCES diz quais: quando o corpo de uma delas muda num patch,
calc/diff.py manda revisar aquele módulo. Os números vêm de calc/versions/<versão>/constants.json via Game.K.
"""
ENGINE_SOURCES = {
    "stats": ["autoload/game_data.gd::skill_value", "autoload/game_data.gd::overlevel_steps", "autoload/game_data.gd::skill_cap",
              "autoload/game_data.gd::soft_haste", "autoload/game_data.gd::proc_level_mult", "core/player.gd::_keep",
              "core/player.gd::_capped"],
    "gear": ["core/equipment.gd::item_mods", "core/equipment.gd::_base_mods", "core/equipment.gd::refine_safe",
             "core/equipment.gd::hel_wings", "core/equipment.gd::two_hands", "autoload/game_data.gd::wing_fx",
             "autoload/game_data.gd::two_handed", "core/potential.gd::value", "core/potential.gd::mods", "core/potential.gd::is_perfect"],
    "player": ["core/player.gd::recompute", "core/player.gd::_counters", "core/player.gd::aspd", "core/player.gd::swing_hits",
               "core/player.gd::attack_delay", "core/player.gd::agi_aspd_cut", "core/player.gd::basic_atk",
               "core/player.gd::basic_stat", "core/player.gd::capped_ro",
               "core/player.gd::can_evolve", "core/player.gd::evolve", "core/player.gd::evolved_level"],   # evolução: calc/web.py
    "procs": ["core/player.gd::on_basic_hit", "core/player.gd::_proc_cast", "autoload/game_data.gd::card_merges"],
    "festival": ["core/main.gd::damage_enemy", "core/skills.gd::_holy_burst", "core/skills.gd::cast",
                 "core/player.gd::vengeance_mult", "core/enemy.gd::_touch_heroes", "core/festival_run.gd::score",
                 "core/festival_run.gd::_broken", "core/main.gd::lex_aeterna", "core/main.gd::_pet_hit",
                 "core/player.gd::debuff_mult", "core/player.gd::grace_on"],
    "survival": ["core/player.gd::take_damage"],
    "run": ["core/altars.gd::_rise", "core/altars.gd::spawn", "core/karma.gd::tick", "core/karma.gd::route_won",
            "core/karma.gd::take_altar", "core/karma.gd::open_chest"],
}
