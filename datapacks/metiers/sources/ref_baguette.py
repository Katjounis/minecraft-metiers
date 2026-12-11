# -*- coding: utf-8 -*-
# 27/11/2026 : Baguette du bâtisseur (building wand). C'est l'outil du métier (elle remplace la truelle) : clic droit.
# Clic droit sur la face d'un bloc : chaque bloc identique de cette face (même bloc, même état) dans un carré centré
# sur le bloc visé reçoit une copie posée devant lui, tant que l'inventaire en contient. Taille du carré :
# 3x3, puis 5x5 au palier 4, 7x7 au palier 7, 9x9 au palier 10, un cran de plus avec la synergie Charpentier (9x9 au plus). Rien n'est cassé : la baguette ne remplit que de l'air, de l'eau ou de l'herbe basse.
# 08/12/2026 : accroupi + clic droit bascule en mode Ligne : 9 blocs tout droit depuis la face visée (12, 15, 18 aux paliers 4, 7, 10).
# La copie garde l'orientation (clone), l'objet retiré de l'inventaire est celui que donnerait le bloc au Toucher de soie.
BG = F + "baguette/"
NB = f"{NS}:baguette/"

wj(f"data/{NS}/tags/block/baguette_libre.json", {"values": [
    "minecraft:air", "minecraft:cave_air", "minecraft:void_air", "minecraft:water", "minecraft:short_grass", "minecraft:fern"]})
# blocs refusés : sans objet propre, sur deux blocs, accrochés à un support, ou qui se dupliqueraient
wj(f"data/{NS}/tags/block/baguette_interdit.json", {"values": [
    "minecraft:bedrock", "minecraft:barrier", "minecraft:light", "minecraft:structure_void", "minecraft:reinforced_deepslate",
    "minecraft:end_portal_frame", "minecraft:budding_amethyst", "minecraft:dragon_egg", "minecraft:piston_head", "minecraft:moving_piston",
    "minecraft:farmland", "minecraft:dirt_path", "minecraft:cake", "minecraft:snow", "minecraft:sea_pickle", "minecraft:turtle_egg",
    "minecraft:frogspawn", "minecraft:powder_snow", "minecraft:bubble_column", "minecraft:tall_grass", "minecraft:large_fern",
    "minecraft:sunflower", "minecraft:lilac", "minecraft:rose_bush", "minecraft:peony", "minecraft:pitcher_plant", "minecraft:tall_seagrass",
    "minecraft:torch", "minecraft:wall_torch", "minecraft:soul_torch", "minecraft:soul_wall_torch", "minecraft:redstone_torch",
    "minecraft:redstone_wall_torch", "minecraft:ladder", "minecraft:lever", "minecraft:vine", "minecraft:glow_lichen", "minecraft:tripwire",
    "minecraft:tripwire_hook", "minecraft:cocoa", "minecraft:chorus_plant", "minecraft:chorus_flower", "minecraft:kelp", "minecraft:kelp_plant",
    "minecraft:cave_vines", "minecraft:cave_vines_plant", "minecraft:weeping_vines", "minecraft:weeping_vines_plant",
    "minecraft:twisting_vines", "minecraft:twisting_vines_plant", "minecraft:big_dripleaf_stem", "minecraft:pointed_dripstone",
    "minecraft:infested_stone", "minecraft:infested_cobblestone", "minecraft:infested_stone_bricks", "minecraft:infested_mossy_stone_bricks",
    "minecraft:infested_cracked_stone_bricks", "minecraft:infested_chiseled_stone_bricks", "minecraft:infested_deepslate",
    "#minecraft:doors", "#minecraft:beds", "#minecraft:crops", "#minecraft:fire", "#minecraft:portals", "#minecraft:candles",
    "#minecraft:buttons", "#minecraft:pressure_plates", "#minecraft:rails", "#minecraft:saplings", "#minecraft:small_flowers",
    "#minecraft:wool_carpets", "#minecraft:banners", "#minecraft:all_signs"]})
# entités qui n'empêchent pas de poser
wj(f"data/{NS}/tags/entity_type/baguette_ignore.json", {"values": [
    "minecraft:item", "minecraft:experience_orb", "minecraft:marker", "minecraft:item_display", "minecraft:block_display",
    "minecraft:text_display", "minecraft:interaction", "minecraft:arrow", "minecraft:spectral_arrow", "minecraft:area_effect_cloud"]})

# ---------------------------------------------------------------- clic : lancer de rayon depuis les yeux
w(BG + "clic.mcfunction", "\n".join([
    "execute if score @s m.ocd matches 1.. run return 0",
    "scoreboard players set @s m.ocd 1",
    # 08/12/2026 : accroupi + clic droit : mode Carré (copie la face) ou Ligne (prolonge tout droit depuis la face)
    f"execute if predicate {NS}:accroupi run return run function {NB}mode",
    f"execute if entity @s[gamemode=adventure] run return run {tr('La baguette ne marche pas en mode aventure.', 'red')}",
    "kill @e[type=minecraft:marker,tag=metiers.bgair]",
    'summon minecraft:marker ~ ~ ~ {Tags:["metiers.bgair"]}',
    "scoreboard players set #pas m.tmp 0", "scoreboard players set #ok m.tmp 0", "scoreboard players set #ap m.tmp 0",
    f"execute anchored eyes positioned ^ ^ ^ run function {NB}rayon",
    "kill @e[type=minecraft:marker,tag=metiers.bgair]",
    f"execute if score #ok m.tmp matches 0 run title @s actionbar {{\"text\":\"Vise la face d'un bloc à portée.\",\"color\":\"red\"}}"]))
w(BG + "mode.mcfunction", "\n".join([
    f"execute if entity @s[tag={NS}.bgl] run return run function {NB}mode_carre",
    f"tag @s add {NS}.bgl",
    "playsound minecraft:block.wooden_button.click_on master @s ~ ~ ~ 0.8 1.4",
    'title @s actionbar [{"text":"Baguette : ","color":"#C08850"},{"text":"mode Ligne","color":"white","bold":true},{"text":" (prolonge tout droit depuis la face visée)","color":"gray"}]']))
w(BG + "mode_carre.mcfunction", "\n".join([
    f"tag @s remove {NS}.bgl",
    "playsound minecraft:block.wooden_button.click_off master @s ~ ~ ~ 0.8 1.2",
    'title @s actionbar [{"text":"Baguette : ","color":"#C08850"},{"text":"mode Carré","color":"white","bold":true},{"text":" (copie les blocs pareils de la face)","color":"gray"}]']))
# 07/12/2026 : aperçu. Toutes les 4 ticks, le joueur qui tient la baguette voit (lui seul) le contour des blocs qui seraient
# posés. Même calcul que le clic (#ap = 1) : la pose est remplacée par des particules, rien n'est posé ni payé.
w(BG + "apercu.mcfunction", "\n".join([
    "execute if entity @s[gamemode=adventure] run return 0",
    "execute if entity @s[gamemode=spectator] run return 0",
    "kill @e[type=minecraft:marker,tag=metiers.bgair]",
    'summon minecraft:marker ~ ~ ~ {Tags:["metiers.bgair"]}',
    "scoreboard players set #pas m.tmp 0", "scoreboard players set #ok m.tmp 0", "scoreboard players set #ap m.tmp 1",
    f"execute anchored eyes positioned ^ ^ ^ run function {NB}rayon",
    "kill @e[type=minecraft:marker,tag=metiers.bgair]",
    "scoreboard players set #ap m.tmp 0"]))
w(BG + "apercu_tick.mcfunction", "\n".join([
    "scoreboard players add #bgap m.tmp 1",
    "execute if score #bgap m.tmp matches 4.. run scoreboard players set #bgap m.tmp 0",
    "execute unless score #bgap m.tmp matches 0 run return 0",
    'execute as @a if items entity @s weapon.mainhand *[minecraft:custom_data~{metiers_outil:"k"}] at @s run function metiers:baguette/apercu']))
# pas de 0,1 bloc, 9 blocs au plus ; le marker garde la dernière case libre traversée
w(BG + "rayon.mcfunction", "\n".join([
    "scoreboard players add #pas m.tmp 1",
    "execute if score #pas m.tmp matches 91.. run return 0",
    f"execute unless block ~ ~ ~ #{NS}:baguette_libre align xyz run return run function {NB}touche",
    "execute align xyz run tp @e[type=minecraft:marker,tag=metiers.bgair,limit=1] ~ ~ ~",
    f"execute positioned ^ ^ ^0.1 run function {NB}rayon"]))

# bloc touché (exécuté au coin du bloc) : face = case libre - bloc touché
w(BG + "touche.mcfunction", "\n".join([
    "scoreboard players set #ok m.tmp 1",
    "execute store result score #hx m.tmp run data get entity @e[type=minecraft:marker,tag=metiers.bgair,limit=1] Pos[0]",
    "execute store result score #hy m.tmp run data get entity @e[type=minecraft:marker,tag=metiers.bgair,limit=1] Pos[1]",
    "execute store result score #hz m.tmp run data get entity @e[type=minecraft:marker,tag=metiers.bgair,limit=1] Pos[2]",
    "tp @e[type=minecraft:marker,tag=metiers.bgair,limit=1] ~ ~ ~",
    "execute store result score #bx m.tmp run data get entity @e[type=minecraft:marker,tag=metiers.bgair,limit=1] Pos[0]",
    "execute store result score #by m.tmp run data get entity @e[type=minecraft:marker,tag=metiers.bgair,limit=1] Pos[1]",
    "execute store result score #bz m.tmp run data get entity @e[type=minecraft:marker,tag=metiers.bgair,limit=1] Pos[2]",
    "scoreboard players operation #hx m.tmp -= #bx m.tmp", "scoreboard players operation #hy m.tmp -= #by m.tmp",
    "scoreboard players operation #hz m.tmp -= #bz m.tmp",
    # premier pas du rayon déjà dans un bloc : pas de case libre connue
    f"execute if score #pas m.tmp matches 1 run return run execute if score #ap m.tmp matches 0 run {tr('Recule un peu : la baguette a besoin de voir la face.', 'red')}",
    # bloc refusé
    f"execute if data block ~ ~ ~ x run return run execute if score #ap m.tmp matches 0 run title @s actionbar {{\"text\":\"Ce bloc ne se copie pas (bloc avec un contenu).\",\"color\":\"red\"}}",
    f"execute if block ~ ~ ~ #{NS}:baguette_interdit run return run execute if score #ap m.tmp matches 0 run title @s actionbar {{\"text\":\"Ce bloc ne se copie pas à la baguette.\",\"color\":\"red\"}}",
    f"execute if block ~ ~ ~ #minecraft:slabs[type=double] run return run execute if score #ap m.tmp matches 0 run title @s actionbar {{\"text\":\"Pas de dalles doubles à la baguette.\",\"color\":\"red\"}}",
    # objet correspondant (Toucher de soie)
    "kill @e[type=minecraft:item_display,tag=metiers.bgloot]",
    'summon minecraft:item_display ~0.5 ~0.5 ~0.5 {Tags:["metiers.bgloot"]}',
    'loot replace entity @e[type=minecraft:item_display,tag=metiers.bgloot,limit=1] contents mine ~ ~ ~ minecraft:netherite_pickaxe[minecraft:enchantments={"minecraft:silk_touch":1}]',
    f"data remove storage {NS}:bg id",
    f"data modify storage {NS}:bg id set from entity @e[type=minecraft:item_display,tag=metiers.bgloot,limit=1] item.id",
    "kill @e[type=minecraft:item_display,tag=metiers.bgloot]",
    f"execute unless data storage {NS}:bg id run return run execute if score #ap m.tmp matches 0 run title @s actionbar {{\"text\":\"Ce bloc ne se copie pas à la baguette.\",\"color\":\"red\"}}",
    # 11/12/2026 : nombre de blocs selon le palier de l'outil : 25, 64 (palier 4), 128 (7), 256 (10) ; +50 % avec Charpentier.
    # Mode Ligne : 16, 24, 32, 48 blocs (+8 avec Charpentier).
    'execute store result score #pal m.tmp run data get entity @s SelectedItem.components."minecraft:custom_data".palier',
    "scoreboard players set #wn m.tmp 25", "scoreboard players set #wl m.tmp 16",
    "execute if score #pal m.tmp matches 4.. run scoreboard players set #wn m.tmp 64",
    "execute if score #pal m.tmp matches 4.. run scoreboard players set #wl m.tmp 24",
    "execute if score #pal m.tmp matches 7.. run scoreboard players set #wn m.tmp 128",
    "execute if score #pal m.tmp matches 7.. run scoreboard players set #wl m.tmp 32",
    "execute if score #pal m.tmp matches 10.. run scoreboard players set #wn m.tmp 256",
    "execute if score #pal m.tmp matches 10.. run scoreboard players set #wl m.tmp 48",
    f"execute if entity @s[tag={NS}.sk.ykb] run scoreboard players operation #wn m.tmp += #wn m.tmp",
    f"execute if entity @s[tag={NS}.sk.ykb] run scoreboard players operation #wn m.tmp /= #2 m.const",
    f"execute if entity @s[tag={NS}.sk.ykb] run scoreboard players operation #wn m.tmp *= #3 m.const",
    f"execute if entity @s[tag={NS}.sk.ykb] run scoreboard players add #wl m.tmp 8",
    f"function {NB}stock with storage {NS}:bg",
    "execute if entity @s[gamemode=creative] run scoreboard players set #reste m.tmp 9999",
    f"execute if score #reste m.tmp matches ..0 run return run execute if score #ap m.tmp matches 0 run title @s actionbar {{\"text\":\"Il te faut ce bloc dans ton inventaire.\",\"color\":\"red\"}}",
    "scoreboard players set #poses m.tmp 0",
    "scoreboard players set #lc m.tmp 1"] +
    [f"execute if entity @s[tag={NS}.bgl] if score #hx m.tmp matches {dx} if score #hy m.tmp matches {dy} if score #hz m.tmp matches {dz} run function {NB}ligne_{nom}"
     for nom, (dx, dy, dz) in (("est", (1, 0, 0)), ("ouest", (-1, 0, 0)), ("haut", (0, 1, 0)), ("bas", (0, -1, 0)), ("sud", (0, 0, 1)), ("nord", (0, 0, -1)))] +
    [f"execute unless entity @s[tag={NS}.bgl] if score #hx m.tmp matches {dx} if score #hy m.tmp matches {dy} if score #hz m.tmp matches {dz} run function {NB}face_{nom}"
     for nom, (dx, dy, dz) in (("est", (1, 0, 0)), ("ouest", (-1, 0, 0)), ("haut", (0, 1, 0)), ("bas", (0, -1, 0)), ("sud", (0, 0, 1)), ("nord", (0, 0, -1)))] +
    ["execute if score #ap m.tmp matches 1 if score #poses m.tmp matches 1.. run title @s actionbar [{\"text\":\"Baguette : \",\"color\":\"#C08850\"},{\"score\":{\"name\":\"#poses\",\"objective\":\"m.tmp\"},\"color\":\"white\"},{\"text\":\" blocs au clic droit\",\"color\":\"#C08850\"}]",
     "execute if score #ap m.tmp matches 1 run return 0",
     f"execute if score #poses m.tmp matches 0 run return run execute if score #ap m.tmp matches 0 run title @s actionbar {{\"text\":\"Rien à prolonger ici (place libre ou face nette).\",\"color\":\"gray\"}}",
     f"execute store result storage {NS}:bg n int 1 run scoreboard players get #poses m.tmp",
     f"execute unless entity @s[gamemode=creative] run function {NB}payer with storage {NS}:bg",
     "playsound minecraft:block.amethyst_block.chime master @a ~ ~ ~ 1 1.2",
     'title @s actionbar [{"text":"Baguette : ","color":"#C08850"},{"score":{"name":"#poses","objective":"m.tmp"},"color":"white"},{"text":" blocs posés","color":"#C08850"}]']))
w(BG + "stock.mcfunction", "$execute store result score #reste m.tmp run clear @s $(id) 0")
w(BG + "payer.mcfunction", "$clear @s $(id) $(n)")
_COINS = [(x, y, z) for x in (0.05, 0.5, 0.95) for y in (0.05, 0.5, 0.95) for z in (0.05, 0.5, 0.95)
          if [x, y, z].count(0.5) <= 1]   # 8 coins et 12 milieux d'arête : le contour du bloc
w(BG + "pose_apercu.mcfunction", "\n".join(
    [f"particle minecraft:dust{{color:[0.95,0.75,0.35],scale:0.55}} ~{x} ~{y} ~{z} 0 0 0 0 1 force @s" for x, y, z in _COINS] +
    ["scoreboard players remove #reste m.tmp 1", "scoreboard players add #poses m.tmp 1"]))
w(BG + "pose.mcfunction", "\n".join([
    f"execute if score #ap m.tmp matches 1 run return run function {NB}pose_apercu",
    "$clone ~$(sx) ~$(sy) ~$(sz) ~$(sx) ~$(sy) ~$(sz) ~ ~ ~",
    "scoreboard players remove #reste m.tmp 1", "scoreboard players add #poses m.tmp 1",
    "particle minecraft:wax_on ~0.5 ~0.5 ~0.5 0.3 0.3 0.3 0 3"]))

# 11/12/2026 : mode Carré refait. On part de la case devant le bloc visé et on s'étend de proche en proche (par couches,
# les plus proches d'abord) sur les blocs pareils de la même face, jusqu'au nombre de blocs du palier. Une ligne de 15
# blocs se prolonge donc en entier même si on vise son bout contre un mur : la forme suit ce qui est déjà construit.
# Marqueurs : metiers.bgv (case déjà vue), metiers.bgn (couche suivante), metiers.bgc (couche en cours).
for nom, n in (("est", (1, 0, 0)), ("ouest", (-1, 0, 0)), ("haut", (0, 1, 0)), ("bas", (0, -1, 0)), ("sud", (0, 0, 1)), ("nord", (0, 0, -1))):
    axes = [i for i in range(3) if n[i] == 0]
    dirs = []
    for ax in axes:
        for sg in (1, -1):
            d = [0, 0, 0]; d[ax] = sg; dirs.append(d)
    m = [-n[i] for i in range(3)]                       # de la case cible vers sa source (le bloc derrière)
    POSE = f"run function {NB}pose {{sx:{m[0]},sy:{m[1]},sz:{m[2]}}}"
    LIBRE = f"if block ~ ~ ~ #{NS}:baguette_libre unless entity @e[type=!#{NS}:baguette_ignore,dx=0,dy=0,dz=0]"
    MARQ = 'summon minecraft:marker ~ ~ ~ {Tags:["metiers.bgv","metiers.bgn"]}'
    w(BG + f"face_{nom}.mcfunction", "\n".join([
        "kill @e[type=minecraft:marker,tag=metiers.bgv]",
        f"execute positioned ~{n[0]} ~{n[1]} ~{n[2]} {LIBRE} run function {NB}case_{nom}",
        f"execute if score #poses m.tmp matches 1.. run function {NB}couche_{nom}",
        "kill @e[type=minecraft:marker,tag=metiers.bgv]"]))
    w(BG + f"couche_{nom}.mcfunction", "\n".join([
        "tag @e[type=minecraft:marker,tag=metiers.bgn] add metiers.bgc",
        "tag @e[type=minecraft:marker,tag=metiers.bgc] remove metiers.bgn",
        f"execute at @e[type=minecraft:marker,tag=metiers.bgc] run function {NB}voisins_{nom}",
        "tag @e[type=minecraft:marker,tag=metiers.bgc] remove metiers.bgc",
        f"execute if score #reste m.tmp matches 1.. if score #poses m.tmp < #wn m.tmp if entity @e[type=minecraft:marker,tag=metiers.bgn] run function {NB}couche_{nom}"]))
    V = []
    for d in dirs:
        # depuis la case T' = T + d : sa source T' + m doit être pareille à la source de T (T + m), vue depuis T' en -d + m
        cmp = f"if blocks ~{m[0]} ~{m[1]} ~{m[2]} ~{m[0]} ~{m[1]} ~{m[2]} ~{m[0]-d[0]} ~{m[1]-d[1]} ~{m[2]-d[2]} all"
        pre = (f"execute if score #reste m.tmp matches 1.. if score #poses m.tmp < #wn m.tmp positioned ~{d[0]} ~{d[1]} ~{d[2]} "
               f"unless entity @e[type=minecraft:marker,tag=metiers.bgv,distance=..0.1] {cmp} {LIBRE}")
        V.append(f"{pre} run function {NB}case_{nom}")
    w(BG + f"voisins_{nom}.mcfunction", "\n".join(V))
    w(BG + f"case_{nom}.mcfunction", "\n".join([MARQ, f"function {NB}pose {{sx:{m[0]},sy:{m[1]},sz:{m[2]}}}"]))

# 08/12/2026 : mode Ligne : tout droit depuis la face visée, jusqu'au premier obstacle, copie du bloc visé
LMAX = 56
for nom, n in (("est", (1, 0, 0)), ("ouest", (-1, 0, 0)), ("haut", (0, 1, 0)), ("bas", (0, -1, 0)), ("sud", (0, 0, 1)), ("nord", (0, 0, -1))):
    L = []
    for d in range(1, LMAX + 1):
        t = [n[i] * d for i in range(3)]
        pos = f"positioned ~{t[0]} ~{t[1]} ~{t[2]}"
        cond = f"execute if score #lc m.tmp matches 1 if score #wl m.tmp matches {d}.."
        L += [f"{cond} {pos} unless block ~ ~ ~ #{NS}:baguette_libre run scoreboard players set #lc m.tmp 0",
              f"{cond} {pos} if entity @e[type=!#{NS}:baguette_ignore,dx=0,dy=0,dz=0] run scoreboard players set #lc m.tmp 0",
              f"{cond} if score #reste m.tmp matches 1.. {pos} run function {NB}pose {{sx:{-t[0]},sy:{-t[1]},sz:{-t[2]}}}"]
    w(BG + f"ligne_{nom}.mcfunction", "\n".join(L))

# ---------------------------------------------------------------- l'ancienne truelle (pinceau) est échangée contre la baguette
_VT = 'minecraft:brush[minecraft:custom_data~{metiers_outil:"k"}]'
w(BG + "echange.mcfunction", "\n".join([
    f"clear @s {_VT}",
    f"function {NS}:k/outil_donner",
    "playsound minecraft:block.amethyst_block.chime master @s ~ ~ ~ 1 1.4",
    tr("Ta truelle devient la Baguette du bâtisseur : clic droit sur la face d’un bloc pour la prolonger avec les blocs de ton inventaire.", "light_purple")]))
add_lines(F + "refonte/joueur.mcfunction", [
    f"execute if score #quatre m.timer matches 0 if items entity @s container.* {_VT} run function {NS}:baguette/echange",
    f"execute if score #quatre m.timer matches 0 if items entity @s weapon.offhand {_VT} run function {NS}:baguette/echange"])
add_lines(F + "tick.mcfunction", [f"function {NS}:baguette/apercu_tick"])   # 07/12/2026 : aperçu de la baguette
