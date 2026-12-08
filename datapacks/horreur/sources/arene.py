# -*- coding: utf-8 -*-
# Arène du Croque-mitaine (08/12/2026). Exécuté par datapack.py (partage w, wj, F, NS, C).
#
# Quand le Croque-mitaine sort (minuit d'une Nuit de sang, #ch_arene % de chance), tous les joueurs qui ne sont pas
# spectateurs sont emmenés dans la Fosse aux cauchemars (dimension horreur:cauchemar) après 10 s de préavis, comme les
# boss du pack Boss. On ne meurt pas : à 4 cœurs, ou en tombant de la plate-forme, on est K.O. et renvoyé chez soi.
# Victoire : 20 s pour ramasser le butin, puis tout le monde rentre. Fuite au bout de 10 min, défaite si tout le monde
# est K.O. Admin : /function horreur:arene/forcer (lance l'arène tout de suite), horreur:arene/annuler.
import math as _m

Y = 64                      # sol de l'arène
R = 22                      # rayon de la plate-forme
DIM = "horreur:cauchemar"
KO_PV = 8                   # K.O. à 4 cœurs ou moins
DUREE = 600                 # 10 min de combat au plus

LIT = {"can_set_spawn": "never", "can_sleep": "never", "error_message": {"text": "Impossible de dormir ici."}}
wj(f"data/{NS}/dimension_type/cauchemar.json", {
    "ambient_light": 0.06,
    "attributes": {"minecraft:gameplay/bed_rule": LIT, "minecraft:gameplay/straw_bed_rule": LIT,
                   "minecraft:gameplay/respawn_anchor_works": False, "minecraft:gameplay/can_start_raid": False},
    "coordinate_scale": 1.0, "has_ceiling": False, "has_ender_dragon_fight": False, "has_fixed_time": True,
    "has_skylight": False, "height": 256, "infiniburn": "#minecraft:infiniburn_end", "logical_height": 256,
    "min_y": 0, "monster_spawn_block_light_limit": 0, "monster_spawn_light_level": 0, "skybox": "none", "timelines": []})
wj(f"data/{NS}/worldgen/biome/cauchemar.json", {
    "attributes": {
        "minecraft:gameplay/natural_mob_spawns": {"argument": {"spawn_costs": {}, "spawns_by_category": {
            k: [] for k in ("ambient", "axolotls", "creature", "misc", "monster", "underground_water_creature", "water_ambient", "water_creature")}},
            "modifier": "overlay"},
        "minecraft:visual/fog_color": "#1a0205", "minecraft:visual/sky_color": "#0d0002",
        "minecraft:visual/fog_start_distance": 14.0, "minecraft:visual/fog_end_distance": 90.0,
        "minecraft:visual/ambient_particles": {"argument": [{"particle": {"type": "minecraft:crimson_spore"}, "probability": 0.02}], "modifier": "append"},
        "minecraft:audio/ambient_sounds": {"mood": {"block_search_extent": 8, "offset": 2.0, "sound": "minecraft:ambient.crimson_forest.mood", "tick_delay": 3000},
                                            "additions": {"sound": "minecraft:ambient.crimson_forest.additions", "tick_chance": 0.008}},
        "minecraft:audio/background_music": {"default": {"max_delay": 24000, "min_delay": 12000, "sound": "minecraft:music.nether.crimson_forest"}}},
    "carvers": [], "downfall": 0.0, "effects": {"water_color": "#3a0a0a"}, "features": [], "has_precipitation": False, "temperature": 0.5})
wj(f"data/{NS}/dimension/cauchemar.json", {"type": f"{NS}:cauchemar", "generator": {"type": "minecraft:flat", "settings": {
    "biome": f"{NS}:cauchemar", "features": False, "lakes": False, "layers": [], "structure_overrides": []}}})

# ---------------------------------------------------------------- construction (plate-forme ronde, anneau, piliers)
B = [f"forceload add {-R - 2} {-R - 2} {R + 2} {R + 2}"]
for x in range(-R, R + 1):
    h = int(_m.sqrt(max(0, R * R - x * x)))
    B.append(f"fill {x} {Y - 3} {-h} {x} {Y} {h} minecraft:blackstone")
    B.append(f"fill {x} {Y + 1} {-h} {x} {Y + 12} {h} minecraft:air")
# motif du sol : anneaux de pierre polie, cercle de sang au centre
for r, bloc in ((R, "minecraft:red_nether_bricks"), (R - 1, "minecraft:red_nether_bricks"), (15, "minecraft:polished_blackstone_bricks"),
                (8, "minecraft:polished_blackstone_bricks"), (3, "minecraft:crimson_nylium")):
    vus = set()
    for i in range(int(2 * _m.pi * r * 2)):
        a = i / (2 * r * 2)
        x, z = round(r * _m.cos(a)), round(r * _m.sin(a))
        if (x, z) not in vus:
            vus.add((x, z)); B.append(f"setblock {x} {Y} {z} {bloc}")
B.append(f"fill -2 {Y} -2 2 {Y} 2 minecraft:crimson_nylium")
B.append(f"setblock 0 {Y} 0 minecraft:crying_obsidian")
# 8 piliers à lanternes des âmes sur le bord, et un muret bas (on peut tomber par les trous entre les piliers)
PIL = [(round((R - 2) * _m.cos(k * _m.pi / 4)), round((R - 2) * _m.sin(k * _m.pi / 4))) for k in range(8)]
for x, z in PIL:
    B += [f"fill {x} {Y + 1} {z} {x} {Y + 4} {z} minecraft:polished_blackstone_brick_wall",
          f"setblock {x} {Y + 5} {z} minecraft:soul_lantern"]
B += [f"setblock {x} {Y + 1} {z} minecraft:soul_campfire" for x, z in ((5, 5), (-5, 5), (5, -5), (-5, -5))]
w(F + "arene/construire.mcfunction", "\n".join(f"execute in {DIM} run {c}" for c in B))

# ---------------------------------------------------------------- annonce, départ
SPAWN = [(round(14 * _m.cos(k * _m.pi / 6)), round(14 * _m.sin(k * _m.pi / 6))) for k in range(12)]
w(F + "arene/annonce.mcfunction", """
scoreboard players set #ar hr.cfg 1
function horreur:arene/construire
title @a times 10 60 20
title @a subtitle {"text":"Dans 10 secondes, il vous emmène tous dans sa fosse...","color":"red"}
title @a title {"text":"Le Croque-mitaine vous réclame","color":"dark_red","bold":true}
execute as @a at @s run playsound minecraft:entity.warden.emerge master @s ~ ~ ~ 1 0.5
tellraw @a [{"text":"☠ ","color":"dark_red"},{"text":"Le Croque-mitaine sort de l'ombre ! Dans 10 s, tout le monde est emmené dans la Fosse aux cauchemars. ","color":"red"},{"text":"On n'y meurt pas : à 4 cœurs, tu es renvoyé chez toi sans rien perdre.","color":"gray"}]
effect give @a[gamemode=!spectator] minecraft:darkness 12 0 true
schedule function horreur:arene/depart 200t replace""")
w(F + "arene/depart.mcfunction", f"""
execute unless score #ar hr.cfg matches 1 run return 0
scoreboard players set #slot hr.tmp 0
execute as @a[gamemode=!spectator] unless dimension {DIM} run function horreur:arene/entrer
execute in {DIM} positioned 0 {Y + 1} 0 run function horreur:invoquer/croque
execute in {DIM} run tag @e[tag=hr.c.croque,distance=0..] add hr.arene
execute in {DIM} as @e[tag=hr.c.croque,distance=0..] run bossbar set horreur:boss players @a[tag=hr.ar]
scoreboard players set #ar hr.cfg 2
scoreboard players set #art hr.cfg 0
execute as @a[tag=hr.ar] at @s run playsound minecraft:entity.wither.spawn master @s ~ ~ ~ 0.8 0.6
title @a[tag=hr.ar] title {{"text":"Survis.","color":"dark_red","bold":true}}
title @a[tag=hr.ar] subtitle {{"text":"Tuez le Croque-mitaine avant qu'il ne vous emporte","color":"red"}}""")
SAUVER = ["execute store result score @s hr.rx run data get entity @s Pos[0] 10",
          "execute store result score @s hr.ry run data get entity @s Pos[1] 10",
          "execute store result score @s hr.rz run data get entity @s Pos[2] 10",
          "scoreboard players set @s hr.rd 0",
          "execute if dimension minecraft:the_nether run scoreboard players set @s hr.rd 1",
          "execute if dimension minecraft:the_end run scoreboard players set @s hr.rd 2",
          "scoreboard players set @s hr.gm 0",
          "execute if entity @s[gamemode=creative] run scoreboard players set @s hr.gm 1",
          "execute if entity @s[gamemode=adventure] run scoreboard players set @s hr.gm 2"]
ENTRER = SAUVER + ["tag @s add hr.ar"]
ENTRER += [f"execute if score #slot hr.tmp matches {i} in {DIM} run tp @s {x + .5} {Y + 1} {z + .5} facing 0 {Y + 2} 0" for i, (x, z) in enumerate(SPAWN)]
ENTRER += ["scoreboard players add #slot hr.tmp 1", f"execute if score #slot hr.tmp matches {len(SPAWN)}.. run scoreboard players set #slot hr.tmp 0",
           "execute if score @s hr.gm matches 0 run gamemode adventure @s",
           "effect give @s minecraft:resistance 6 4 true", "effect give @s minecraft:instant_health 1 2 true",
           "scoreboard players set @s hr.mort 0"]
w(F + "arene/entrer.mcfunction", "\n".join(ENTRER))

# ---------------------------------------------------------------- retour chez soi
w(F + "arene/retour.mcfunction", """
tag @s remove hr.ar
execute if score @s hr.gm matches 0 if entity @s[gamemode=adventure] run gamemode survival @s
execute unless score @s hr.rx = @s hr.rx run return run execute in minecraft:overworld run spreadplayers 0 0 0 1 false @s
execute store result storage horreur:r x double 0.1 run scoreboard players get @s hr.rx
execute store result storage horreur:r y double 0.1 run scoreboard players get @s hr.ry
execute store result storage horreur:r z double 0.1 run scoreboard players get @s hr.rz
data modify storage horreur:r d set value "minecraft:overworld"
execute if score @s hr.rd matches 1 run data modify storage horreur:r d set value "minecraft:the_nether"
execute if score @s hr.rd matches 2 run data modify storage horreur:r d set value "minecraft:the_end"
function horreur:arene/retour_m with storage horreur:r
effect clear @s minecraft:darkness
effect clear @s minecraft:slowness
effect give @s minecraft:resistance 5 4 true
effect give @s minecraft:slow_falling 5 0 true""")
w(F + "arene/retour_m.mcfunction", "$execute in $(d) run tp @s $(x) $(y) $(z)")
w(F + "arene/ko.mcfunction", """
effect give @s minecraft:instant_health 1 3 true
effect give @s minecraft:regeneration 10 1 true
title @s times 5 40 15
title @s title {"text":"K.O.","color":"red","bold":true}
title @s subtitle {"text":"Renvoyé chez toi, sans perte","color":"gray"}
tellraw @a[tag=hr.ar] [{"selector":"@s","color":"white"},{"text":" est K.O. !","color":"red"}]
function horreur:arene/retour""")

# ---------------------------------------------------------------- chaque seconde
w(F + "arene/seconde.mcfunction", f"""
execute as @a[tag=hr.ar,scores={{hr.mort=1..}}] run function horreur:arene/mort
execute unless score #ar hr.cfg matches 2..3 as @a[tag=hr.ar] run function horreur:arene/retour
execute as @a at @s if dimension {DIM} unless entity @s[tag=hr.ar] unless entity @s[gamemode=creative] unless entity @s[gamemode=spectator] run function horreur:arene/retour
execute as @a[tag=hr.ar] at @s unless dimension {DIM} run tag @s remove hr.ar
execute unless score #ar hr.cfg matches 2..3 run return 0
scoreboard players add #art hr.cfg 1
execute if score #ar hr.cfg matches 3 if score #art hr.cfg matches 20.. run return run function horreur:arene/cloture
execute if score #ar hr.cfg matches 3 if score #art hr.cfg matches 10 run title @a[tag=hr.ar] actionbar {{"text":"Retour dans 10 s : ramassez le butin !","color":"gold"}}
execute if score #ar hr.cfg matches 3 run return 0
execute as @a[tag=hr.ar] at @s if dimension {DIM} if entity @s[y=-64,dy={Y - 6 + 64}] run function horreur:arene/ko
execute as @a[tag=hr.ar,gamemode=!creative] at @s if dimension {DIM} run function horreur:arene/pv
execute in {DIM} unless entity @e[tag=hr.c.croque,distance=0..] run return run function horreur:arene/victoire
execute unless entity @a[tag=hr.ar] run return run function horreur:arene/defaite
execute if score #art hr.cfg matches {DUREE}.. run return run function horreur:arene/fuite
execute in {DIM} as @e[tag=hr.c.croque,distance=0..] run bossbar set horreur:boss players @a[tag=hr.ar]""")
w(F + "arene/pv.mcfunction", f"""
execute store result score #hp hr.tmp run data get entity @s Health
execute if score #hp hr.tmp matches ..{KO_PV} run function horreur:arene/ko""")
# mort malgré tout (gros coup d'un seul tenant) : il réapparaît chez lui, on rend son mode de jeu
w(F + "arene/mort.mcfunction", """
scoreboard players set @s hr.mort 0
tag @s remove hr.ar
execute if score @s hr.gm matches 0 if entity @s[gamemode=adventure] run gamemode survival @s""")
w(F + "arene/victoire.mcfunction", """
scoreboard players set #ar hr.cfg 3
scoreboard players set #art hr.cfg 0
title @a[tag=hr.ar] times 10 60 20
title @a[tag=hr.ar] title {"text":"Le Croque-mitaine est vaincu","color":"gold","bold":true}
title @a[tag=hr.ar] subtitle {"text":"20 s pour ramasser son butin","color":"yellow"}
tellraw @a [{"text":"☠ ","color":"dark_red"},{"text":"Le Croque-mitaine est vaincu ! Bravo aux combattants.","color":"gold"}]
execute as @a[tag=hr.ar] at @s run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 1 0.8""")
w(F + "arene/defaite.mcfunction", """
tellraw @a [{"text":"☠ ","color":"dark_red"},{"text":"Le Croque-mitaine a eu raison de tout le monde. Il retourne dans l'ombre...","color":"red"}]
function horreur:arene/cloture""")
w(F + "arene/fuite.mcfunction", """
tellraw @a [{"text":"☠ ","color":"dark_red"},{"text":"Le Croque-mitaine se lasse et disparaît dans le noir...","color":"red"}]
function horreur:arene/cloture""")
w(F + "arene/cloture.mcfunction", f"""
scoreboard players set #ar hr.cfg 0
schedule clear horreur:arene/depart
execute in {DIM} run tp @e[tag=hr.c.croque,distance=0..] 0 -200 0
execute in {DIM} run kill @e[tag=hr.c.croque,distance=0..]
execute in {DIM} run kill @e[tag=hr.e,distance=0..]
execute as @a[tag=hr.ar] run function horreur:arene/retour
execute in {DIM} run kill @e[type=minecraft:item,distance=0..]
execute in {DIM} run kill @e[type=#minecraft:arrows,distance=0..]
bossbar set horreur:boss visible false
execute in {DIM} run forceload remove all""")
w(F + "arene/forcer.mcfunction", "# Admin : lance l'arène du Croque-mitaine tout de suite\nscoreboard players set #bossfait hr.cfg 1\nfunction horreur:arene/annonce")
w(F + "arene/annuler.mcfunction", '# Admin : arrête le combat et ramène tout le monde\ntellraw @a {"text":"Un administrateur a arrêté le combat contre le Croque-mitaine.","color":"gray"}\nfunction horreur:arene/cloture')
w(F + "arene/chance.mcfunction", '# Admin : /function horreur:arene/chance {p:40}\n$scoreboard players set #ch_arene hr.cfg $(p)\ntellraw @s {"text":"Chance que le Croque-mitaine sorte pendant une Nuit de sang enregistrée.","color":"gray"}')
