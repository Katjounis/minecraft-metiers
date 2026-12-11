# -*- coding: utf-8 -*-
# Parcelles (11/12/2026), exécuté par atelier.py. Triggers 8300..8399.
# Une dimension commune et vide (commerce:parcelles) découpée en 64 parcelles géantes de 16 x 16 chunks (256 x 256 blocs),
# rangées sur une grille de 8 x 8 avec 2 chunks d'allée entre deux parcelles. Chaque joueur achète sa parcelle (le chunk du
# centre est offert), puis débloque les autres chunks un par un, là où il se tient.
# Protection : dans cette dimension, on n'est en survie que sur ses chunks débloqués ; partout ailleurs (allées, chunks
# pas encore achetés, parcelles des voisins) on passe en aventure : on visite, on ne casse ni ne pose rien.
# Débloquer un chunk pose un sol d'herbe à la couche 63 (seulement là où il n'y a rien), le reste du monde est du vide.
# Scores : c.plot (numéro de parcelle, 1 à 64), c.pcn (chunks débloqués), c.pr0..c.pr15 (une ligne de chunks par score,
# un bit par colonne), c.prx/c.pry/c.prz/c.prd (où te ramener quand tu rentres).
PA = F + "parcelle/"
DIM = f"{NS}:parcelles"
PAS = 288                      # 16 chunks de parcelle + 2 d'allée
PRIX_PARCELLE = 1000000       # 11/12/2026 : entrée accessible, ce sont les chunks qui montent en flèche
# prix d'un chunk, n = chunks déjà débloqués : 250 000 + 40 000 n + 1 500 n² (crescendo : 0,3 M, puis 0,8 M au 10e, 6 M au 50e,
# 19 M au 100e, 108 M au dernier)
CH_BASE, CH_PAS, CH_CARRE = 250000, 40000, 1500
def ptxt(n):
    return f"{n:,}".replace(",", " ")
wj(f"data/{NS}/dimension/parcelles.json", {"type": "minecraft:overworld", "generator": {"type": "minecraft:flat", "settings": {
    "biome": "minecraft:the_void", "features": False, "lakes": False, "layers": [], "structure_overrides": []}}})
OBJ_P = ["c.plot", "c.pcn", "c.pacc", "c.prx", "c.pry", "c.prz", "c.prd"] + [f"c.pr{i}" for i in range(16)]
w(PA + "load.mcfunction", [f"scoreboard objectives add {o} dummy" for o in OBJ_P] +
  [f"scoreboard players set #p{i} c.g {2 ** i}" for i in range(16)] +
  ["scoreboard players set #2 c.g 2", "scoreboard players set #288 c.g 288", "scoreboard players set #16 c.g 16", "scoreboard players set #8 c.g 8", "scoreboard players add #nplot c.g 0"])

# ---------------------------------------------------------------- où est-on ? (#q parcelle, #lx #lz chunk dans la parcelle, #in 1 si dans une parcelle)
w(PA + "situer.mcfunction", [
    "scoreboard players set #in c.t 0",
    "execute store result score #x c.t run data get entity @s Pos[0]", "execute store result score #z c.t run data get entity @s Pos[2]",
    "execute if score #x c.t matches ..-1 run return 0", "execute if score #z c.t matches ..-1 run return 0",
    "scoreboard players operation #px c.t = #x c.t", "scoreboard players operation #px c.t /= #288 c.g",
    "scoreboard players operation #pz c.t = #z c.t", "scoreboard players operation #pz c.t /= #288 c.g",
    "execute if score #px c.t matches 8.. run return 0", "execute if score #pz c.t matches 8.. run return 0",
    "scoreboard players operation #lx c.t = #x c.t", "scoreboard players operation #lx c.t %= #288 c.g", "scoreboard players operation #lx c.t /= #16 c.g",
    "scoreboard players operation #lz c.t = #z c.t", "scoreboard players operation #lz c.t %= #288 c.g", "scoreboard players operation #lz c.t /= #16 c.g",
    "execute if score #lx c.t matches 16.. run return 0", "execute if score #lz c.t matches 16.. run return 0",
    "scoreboard players operation #q c.t = #pz c.t", "scoreboard players operation #q c.t *= #8 c.g",
    "scoreboard players operation #q c.t += #px c.t", "scoreboard players add #q c.t 1",
    "scoreboard players set #in c.t 1"])
# le chunk (#lx, #lz) est-il débloqué pour @s ? -> #own
w(PA + "bit.mcfunction", ["scoreboard players set #own c.t 0", "scoreboard players set #row c.t 0"] +
  [f"execute if score #lz c.t matches {i} run scoreboard players operation #row c.t = @s c.pr{i}" for i in range(16)] +
  [f"execute if score #lx c.t matches {i} run scoreboard players operation #row c.t /= #p{i} c.g" for i in range(16)] +
  ["scoreboard players operation #own c.t = #row c.t", "scoreboard players operation #own c.t %= #2 c.g"])
# chaque tick, pour les joueurs dans la dimension : survie chez soi, aventure ailleurs
w(PA + "mode.mcfunction", [
    "execute if entity @s[gamemode=creative] run return 0", "execute if entity @s[gamemode=spectator] run return 0",
    f"function {NS}:parcelle/situer", "scoreboard players set #own c.t 0",
    f"execute if score #in c.t matches 1 if score #q c.t = @s c.plot run function {NS}:parcelle/bit",
    "execute if score #own c.t matches 1 if entity @s[gamemode=adventure,tag=commerce.pmode] run gamemode survival @s",
    "execute if score #own c.t matches 0 if entity @s[gamemode=survival] run tag @s add commerce.pmode",
    "execute if score #own c.t matches 0 if entity @s[gamemode=survival] run gamemode adventure @s"])
w(PA + "tick.mcfunction", [
    f"execute as @a[tag=commerce.psol] at @s if dimension {DIM} run function {NS}:parcelle/sol_centre",
    f"execute as @a at @s if dimension {DIM} run function {NS}:parcelle/mode",
    f"execute as @a[tag=commerce.pmode] at @s unless dimension {DIM} run function {NS}:parcelle/sortie"])
w(PA + "sortie.mcfunction", ["execute if entity @s[gamemode=adventure] run gamemode survival @s", "tag @s remove commerce.pmode"])

# ---------------------------------------------------------------- sol d'un chunk et coin de parcelle
w(PA + "sol.mcfunction", [  # macro : $(x) $(z) coin du chunk
    f"$execute in {DIM} run fill $(x) 62 $(z) $(x2) 62 $(z2) minecraft:dirt replace minecraft:air",
    f"$execute in {DIM} run fill $(x) 63 $(z) $(x2) 63 $(z2) minecraft:grass_block replace minecraft:air"])
w(PA + "chunk_xz.mcfunction", [  # #q -> coin de la parcelle ; + #lx #lz -> coin du chunk dans storage pa
    "scoreboard players operation #ox c.t = #q c.t", "scoreboard players remove #ox c.t 1",
    "scoreboard players operation #oz c.t = #ox c.t", "scoreboard players operation #ox c.t %= #8 c.g", "scoreboard players operation #oz c.t /= #8 c.g",
    "scoreboard players operation #ox c.t *= #288 c.g", "scoreboard players operation #oz c.t *= #288 c.g",
    "scoreboard players operation #cx c.t = #lx c.t", "scoreboard players operation #cx c.t *= #16 c.g", "scoreboard players operation #cx c.t += #ox c.t",
    "scoreboard players operation #cz c.t = #lz c.t", "scoreboard players operation #cz c.t *= #16 c.g", "scoreboard players operation #cz c.t += #oz c.t",
    f"execute store result storage {NS}:pa x int 1 run scoreboard players get #cx c.t",
    f"execute store result storage {NS}:pa z int 1 run scoreboard players get #cz c.t",
    "scoreboard players add #cx c.t 15", "scoreboard players add #cz c.t 15",
    f"execute store result storage {NS}:pa x2 int 1 run scoreboard players get #cx c.t",
    f"execute store result storage {NS}:pa z2 int 1 run scoreboard players get #cz c.t",
    "scoreboard players remove #cx c.t 7", "scoreboard players remove #cz c.t 7",
    f"execute store result storage {NS}:pa cx int 1 run scoreboard players get #cx c.t",
    f"execute store result storage {NS}:pa cz int 1 run scoreboard players get #cz c.t"])
# poser le bit (#lx, #lz) de @s
w(PA + "poser_bit.mcfunction", [f"execute if score #lz c.t matches {i} if score #lx c.t matches {j} run scoreboard players add @s c.pr{i} {2 ** j}"
                                 for i in range(16) for j in range(16)] + ["scoreboard players add @s c.pcn 1"])

# ---------------------------------------------------------------- achats et voyages
w(PA + "acheter_parcelle.mcfunction", [
    "execute if score @s c.plot matches 1.. run return run " + say("Tu as déjà ta parcelle.", "gray"),
    "execute if score #nplot c.g matches 64.. run return run " + say("Toutes les parcelles sont prises.", "red"),
    f"execute unless score @s c.ecus matches {PRIX_PARCELLE}.. run return run " + say(f"Ta parcelle coûte {ptxt(PRIX_PARCELLE)} Écus.", "red"),
    f"scoreboard players remove @s c.ecus {PRIX_PARCELLE}", f"scoreboard players add @s c.ta {PRIX_PARCELLE}",
    "scoreboard players add #nplot c.g 1", "scoreboard players operation @s c.plot = #nplot c.g",
    *[f"scoreboard players set @s c.pr{i} 0" for i in range(16)], "scoreboard players set @s c.pcn 0",
    "scoreboard players operation #q c.t = @s c.plot", "scoreboard players set #lx c.t 8", "scoreboard players set #lz c.t 8",
    f"function {NS}:parcelle/poser_bit",
    "playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 1 1",
    say("Parcelle achetée ! Son chunk central est à toi. Va-y avec « Aller à ma parcelle ».", "green"),
    f"function {NS}:parcelle/page"])
w(PA + "aller.mcfunction", [
    "execute unless score @s c.plot matches 1.. run return run " + say("Achète d’abord ta parcelle.", "red"),
    f"execute unless dimension {DIM} run function {NS}:parcelle/sauver",
    "scoreboard players operation #q c.t = @s c.plot", "scoreboard players set #lx c.t 8", "scoreboard players set #lz c.t 8",
    f"function {NS}:parcelle/chunk_xz", f"function {NS}:parcelle/aller_m with storage {NS}:pa",
    # le sol du chunk central est posé au tick suivant, une fois le chunk chargé (on tombe au ralenti d'ici là)
    "effect give @s minecraft:slow_falling 5 0 true", "tag @s add commerce.psol",
    "playsound minecraft:entity.enderman.teleport master @s ~ ~ ~ 0.8 1"])
w(PA + "sol_centre.mcfunction", ["tag @s remove commerce.psol", "scoreboard players operation #q c.t = @s c.plot",
                                 "scoreboard players set #lx c.t 8", "scoreboard players set #lz c.t 8",
                                 f"function {NS}:parcelle/chunk_xz", f"function {NS}:parcelle/sol with storage {NS}:pa",
                                 f"execute unless score @s c.pacc matches 2.. run function {NS}:parcelle/accueil with storage {NS}:pa",
                                 "scoreboard players set @s c.pacc 2"])
# Maison d'accueil, posée une fois sur le chunk central (coin du chunk en ~ ~ ~, sol d'herbe à la couche 63).
# v2 (11/12/2026) : chaumière à colombages (toit en tuiles de deepslate, cheminée qui fume, intérieur meublé),
# place pavée, fontaine en cascade, deux cerisiers, potager, coin bûcher, massifs de fleurs et réverbères.
w(PA + "accueil.mcfunction", f"$execute in {DIM} positioned $(x) 63 $(z) run function {NS}:parcelle/accueil_b")
AC = []
def f_(x1, y1, z1, x2, y2, z2, b, extra=""):
    AC.append(f"fill ~{x1} ~{y1} ~{z1} ~{x2} ~{y2} ~{z2} {b}{extra}")
def s_(x, y, z, b):
    AC.append(f"setblock ~{x} ~{y} ~{z} {b}")
M = "minecraft:"
# remise à plat du chunk
f_(0, 1, 0, 15, 12, 15, M + "air"); f_(0, 0, 0, 15, 0, 15, M + "grass_block")
# --- maison : emprise x3..12, z1..6 ---
f_(3, 0, 1, 12, 0, 6, M + "cobblestone"); f_(4, 0, 2, 11, 0, 5, M + "spruce_planks")
def murs(y1, y2, b):
    f_(3, y1, 1, 12, y2, 1, b); f_(3, y1, 6, 12, y2, 6, b); f_(3, y1, 1, 3, y2, 6, b); f_(12, y1, 1, 12, y2, 6, b)
murs(1, 1, M + "stone_bricks"); murs(2, 3, M + "calcite")
f_(3, 4, 1, 12, 4, 1, M + "dark_oak_log[axis=x]"); f_(3, 4, 6, 12, 4, 6, M + "dark_oak_log[axis=x]")
f_(3, 4, 1, 3, 4, 6, M + "dark_oak_log[axis=z]"); f_(12, 4, 1, 12, 4, 6, M + "dark_oak_log[axis=z]")
for x in (3, 6, 9, 12):
    for z in (1, 6):
        f_(x, 1, z, x, 4, z, M + "stripped_dark_oak_log[axis=y]")
f_(4, 1, 2, 11, 4, 5, M + "air")
# fenêtres
EW = M + "glass_pane[east=true,west=true]"; NS_ = M + "glass_pane[north=true,south=true]"
for z in (1, 6):
    f_(4, 2, z, 5, 3, z, EW); f_(10, 2, z, 11, 3, z, EW)
f_(7, 2, 1, 8, 3, 1, EW)
f_(3, 2, 3, 3, 3, 4, NS_); f_(12, 2, 3, 12, 3, 4, NS_)
# porte double
s_(7, 1, 6, M + "dark_oak_door[facing=north,half=lower,hinge=left]"); s_(7, 2, 6, M + "dark_oak_door[facing=north,half=upper,hinge=left]")
s_(8, 1, 6, M + "dark_oak_door[facing=north,half=lower,hinge=right]"); s_(8, 2, 6, M + "dark_oak_door[facing=north,half=upper,hinge=right]")
# toit à deux pans (faîtage est-ouest), débord d'un bloc tout autour
TUI = M + "deepslate_tile_stairs"
for i, (zn, zs) in enumerate(((0, 7), (1, 6), (2, 5))):
    f_(2, 5 + i, zn, 13, 5 + i, zn, TUI + "[facing=south]"); f_(2, 5 + i, zs, 13, 5 + i, zs, TUI + "[facing=north]")
f_(2, 8, 3, 13, 8, 4, M + "deepslate_tile_slab[type=bottom]")
f_(3, 5, 1, 12, 5, 1, M + "dark_oak_planks"); f_(3, 5, 6, 12, 5, 6, M + "dark_oak_planks")
for x in (3, 12):   # pignons
    f_(x, 5, 1, x, 5, 6, M + "calcite"); f_(x, 6, 2, x, 6, 5, M + "calcite"); f_(x, 7, 3, x, 7, 4, M + "dark_oak_planks")
    f_(x, 5, 3, x, 6, 4, NS_)
# cheminée en briques qui fume
f_(10, 0, 0, 11, 9, 0, M + "bricks"); s_(10, 10, 0, M + "campfire[lit=true,facing=south]"); s_(11, 10, 0, M + "brick_slab[type=bottom]")
# charpente intérieure et lanternes
f_(5, 4, 2, 5, 4, 5, M + "stripped_dark_oak_log[axis=z]"); f_(10, 4, 2, 10, 4, 5, M + "stripped_dark_oak_log[axis=z]")
s_(5, 3, 4, M + "lantern[hanging=true]"); s_(10, 3, 3, M + "lantern[hanging=true]")
# mobilier
f_(4, 1, 2, 4, 2, 3, M + "bookshelf"); s_(5, 1, 2, M + "lectern[facing=south]")
f_(6, 1, 3, 9, 1, 4, M + "red_carpet"); s_(7, 1, 3, M + "white_carpet"); s_(8, 1, 4, M + "white_carpet")
s_(5, 1, 4, M + "dark_oak_fence"); s_(5, 2, 4, M + "potted_red_tulip")
s_(5, 1, 5, M + "spruce_stairs[facing=south]"); s_(6, 1, 5, M + "spruce_stairs[facing=east]")
s_(4, 1, 5, M + "potted_fern")
s_(10, 1, 5, M + "red_bed[facing=east,part=foot]"); s_(11, 1, 5, M + "red_bed[facing=east,part=head]")
s_(11, 1, 4, M + "chest[facing=west]"); s_(11, 1, 2, M + "crafting_table"); s_(10, 1, 2, M + "barrel[facing=up]")
s_(11, 1, 3, M + "furnace[facing=west]")
# auvent : lanternes et enseigne
s_(6, 4, 7, M + "lantern[hanging=true]"); s_(9, 4, 7, M + "lantern[hanging=true]")
SG = M + 'dark_oak_wall_sign[facing=south]{front_text:{color:"white",has_glowing_text:1b,messages:["","%s","",""]}}'
s_(7, 3, 7, SG % "Bienvenue"); s_(8, 3, 7, SG % "chez toi !")
# massifs devant la façade (fleurs hautes)
for x, fl in ((3, "peony"), (4, "rose_bush"), (5, "lilac"), (10, "lilac"), (11, "rose_bush"), (12, "peony")):
    s_(x, 1, 7, M + fl + "[half=lower]"); s_(x, 2, 7, M + fl + "[half=upper]")
for x in (4, 5, 7, 8, 10, 11):
    s_(x, 1, 0, M + ("fern" if x % 2 else "large_fern[half=lower]"))
    if not x % 2: s_(x, 2, 0, M + "large_fern[half=upper]")
# --- place pavée et allées ---
f_(3, 0, 8, 12, 0, 9, M + "polished_andesite"); f_(6, 0, 7, 9, 0, 7, M + "stone_bricks"); f_(7, 0, 7, 8, 0, 9, M + "chiseled_stone_bricks")
f_(0, 0, 8, 2, 0, 9, M + "dirt_path"); f_(13, 0, 8, 15, 0, 9, M + "dirt_path")
# --- fontaine en cascade x5..10, z10..15 ---
f_(5, 0, 10, 10, 0, 15, M + "mossy_stone_bricks"); f_(5, 1, 10, 10, 1, 15, M + "stone_bricks")
f_(5, 2, 10, 10, 2, 15, M + "stone_brick_slab[type=bottom]"); f_(6, 2, 11, 9, 2, 14, M + "air")
f_(6, 1, 11, 9, 1, 14, M + "water")
f_(7, 1, 12, 8, 3, 13, M + "chiseled_stone_bricks"); f_(7, 4, 12, 8, 4, 13, M + "water")
s_(6, 1, 14, M + "sea_pickle[pickles=4,waterlogged=true]"); s_(9, 1, 11, M + "sea_pickle[pickles=4,waterlogged=true]")
s_(6, 2, 11, M + "lily_pad"); s_(9, 2, 14, M + "lily_pad")
for x, z in ((5, 10), (10, 10), (5, 15), (10, 15)):
    s_(x, 2, z, M + "stone_bricks"); s_(x, 3, z, M + "lantern")
# --- deux cerisiers de part et d'autre de la fontaine ---
FEU = M + "cherry_leaves[persistent=true]"
for cx in (2, 13):
    f_(cx, 1, 12, cx, 4, 12, M + "cherry_log[axis=y]")
    for y in (4, 5):
        f_(cx - 2, y, 11, cx + 2, y, 13, FEU, " replace minecraft:air"); f_(cx - 1, y, 10, cx + 1, y, 14, FEU, " replace minecraft:air")
    f_(cx - 1, 6, 11, cx + 1, 6, 13, FEU, " replace minecraft:air"); s_(cx, 7, 12, FEU)
    f_(cx - 2, 1, 10, cx + 2, 1, 15, M + "pink_petals[flower_amount=4,facing=north]", " replace minecraft:air")
# --- potager à l'ouest ---
f_(0, 0, 1, 2, 0, 6, M + "farmland[moisture=7]"); s_(1, 0, 3, M + "water")
f_(0, 1, 1, 0, 1, 6, M + "wheat[age=7]"); f_(1, 1, 1, 1, 1, 6, M + "carrots[age=7]"); f_(2, 1, 1, 2, 1, 6, M + "potatoes[age=7]")
s_(1, 1, 3, M + "air"); s_(0, 1, 0, M + "composter[level=5]"); s_(1, 1, 0, M + "hay_block[axis=x]")
# --- coin bûcher et banc à l'est ---
f_(13, 1, 1, 14, 1, 2, M + "oak_log[axis=x]"); f_(13, 2, 1, 14, 2, 1, M + "oak_log[axis=x]"); s_(15, 1, 1, M + "barrel[facing=up]")
f_(15, 1, 4, 15, 1, 5, M + "spruce_stairs[facing=east]")
s_(15, 1, 3, M + "spruce_trapdoor[facing=north,open=true]"); s_(15, 1, 6, M + "spruce_trapdoor[facing=south,open=true]")
s_(13, 1, 5, M + "potted_flowering_azalea_bush")
# --- réverbères ---
for x, z in ((2, 7), (13, 7), (0, 10), (15, 10)):
    s_(x, 1, z, M + "stone_brick_wall"); f_(x, 2, z, x, 3, z, M + "dark_oak_fence"); s_(x, 4, z, M + "lantern")
# --- fleurs semées dans l'herbe libre ---
FL = ["poppy", "cornflower", "allium", "oxeye_daisy", "azure_bluet", "lily_of_the_valley", "orange_tulip", "pink_tulip"]
for k, (x, z) in enumerate(((4, 15), (11, 15), (0, 15), (15, 15), (3, 10), (12, 10), (14, 4), (13, 6), (0, 7), (15, 7))):
    AC.append(f"execute if block ~{x} ~1 ~{z} minecraft:air run setblock ~{x} ~1 ~{z} {M}{FL[k % len(FL)]}")
AC += ["particle minecraft:happy_villager ~8 ~3 ~8 5 2 5 0 120", "particle minecraft:cherry_leaves ~8 ~5 ~12 6 1 3 0 80",
       "playsound minecraft:block.amethyst_block.chime master @a[distance=..32] ~8 ~1 ~8 1 0.8",
       "playsound minecraft:ui.toast.challenge_complete master @a[distance=..32] ~8 ~1 ~8 0.6 1.2"]
w(PA + "accueil_b.mcfunction", AC)
# arrivée sur la place, face à la maison
w(PA + "aller_m.mcfunction", f"$execute in {DIM} positioned $(cx) 64 $(cz) run tp @s ~0.5 ~ ~0.5 180 0")
w(PA + "sauver.mcfunction", [
    "execute store result score @s c.prx run data get entity @s Pos[0] 10", "execute store result score @s c.pry run data get entity @s Pos[1] 10",
    "execute store result score @s c.prz run data get entity @s Pos[2] 10", "scoreboard players set @s c.prd 0",
    "execute if dimension minecraft:the_nether run scoreboard players set @s c.prd 1", "execute if dimension minecraft:the_end run scoreboard players set @s c.prd 2"])
w(PA + "rentrer.mcfunction", [
    f"execute unless dimension {DIM} run return run " + say("Tu n’es pas dans les parcelles.", "gray"),
    "execute unless score @s c.prx = @s c.prx run return run execute in minecraft:overworld run tp @s 0 100 0",
    f"execute store result storage {NS}:pa rx double 0.1 run scoreboard players get @s c.prx",
    f"execute store result storage {NS}:pa ry double 0.1 run scoreboard players get @s c.pry",
    f"execute store result storage {NS}:pa rz double 0.1 run scoreboard players get @s c.prz",
    f'data modify storage {NS}:pa rd set value "minecraft:overworld"',
    f'execute if score @s c.prd matches 1 run data modify storage {NS}:pa rd set value "minecraft:the_nether"',
    f'execute if score @s c.prd matches 2 run data modify storage {NS}:pa rd set value "minecraft:the_end"',
    f"function {NS}:parcelle/rentrer_m with storage {NS}:pa",
    "playsound minecraft:entity.enderman.teleport master @s ~ ~ ~ 0.8 1"])
w(PA + "rentrer_m.mcfunction", "$execute in $(rd) run tp @s $(rx) $(ry) $(rz)")
# prix du prochain chunk -> #px
w(PA + "prix.mcfunction", ["scoreboard players operation #n2 c.t = @s c.pcn", "scoreboard players operation #n2 c.t *= @s c.pcn",
                            f"scoreboard players set #k c.t {CH_CARRE}", "scoreboard players operation #n2 c.t *= #k c.t",
                            "scoreboard players operation #px c.t = @s c.pcn", f"scoreboard players set #k c.t {CH_PAS}",
                            "scoreboard players operation #px c.t *= #k c.t", f"scoreboard players add #px c.t {CH_BASE}",
                            "scoreboard players operation #px c.t += #n2 c.t"])
w(PA + "acheter_chunk.mcfunction", [
    f"execute unless dimension {DIM} run return run " + say("Va sur ta parcelle (« Aller à ma parcelle ») et place-toi dans le chunk à débloquer.", "red"),
    f"function {NS}:parcelle/situer",
    "execute unless score #in c.t matches 1 run return run " + say("Tu es dans une allée : place-toi dans un chunk de ta parcelle.", "red"),
    "execute unless score #q c.t = @s c.plot run return run " + say("Ce chunk est dans la parcelle d’un voisin.", "red"),
    f"function {NS}:parcelle/bit",
    "execute if score #own c.t matches 1 run return run " + say("Ce chunk est déjà à toi.", "gray"),
    f"function {NS}:parcelle/prix",
    "execute unless score @s c.ecus >= #px c.t run return run " + say("Pas assez d’Écus pour ce chunk (prix sur le bouton).", "red"),
    "scoreboard players operation @s c.ecus -= #px c.t", "scoreboard players operation @s c.ta += #px c.t",
    f"function {NS}:parcelle/poser_bit", f"function {NS}:parcelle/chunk_xz", f"function {NS}:parcelle/sol with storage {NS}:pa",
    "playsound minecraft:block.note_block.chime master @s ~ ~ ~ 1 1.3",
    "tellraw @s " + L(PREFIX, T("Chunk débloqué ! Tu en as ", "green"), '{score:{name:"@s",objective:"c.pcn"},color:"white"}', T(" sur 256.", "green")),
    f"function {NS}:parcelle/page"])

# ---------------------------------------------------------------- page
w(PA + "page.mcfunction", SOLDE(f"{NS}:pp") + [
    f"function {NS}:parcelle/prix",
    f"execute store result storage {NS}:pp px int 1 run scoreboard players get #px c.t",
    f"execute store result storage {NS}:pp n int 1 run scoreboard players get @s c.pcn",
    f"execute store result storage {NS}:pp q int 1 run scoreboard players get @s c.plot",
    f"execute unless score @s c.plot matches 1.. run return run function {NS}:parcelle/page_achat with storage {NS}:pp",
    f"function {NS}:parcelle/page_d with storage {NS}:pp"])
INTRO = ("Une dimension vide, rien qu’à nous : 64 parcelles géantes de 16 x 16 chunks, tous voisins. Ta parcelle coûte "
         f"{ptxt(PRIX_PARCELLE)} Écus avec son chunk central, puis chaque chunk se débloque à part, de plus en plus cher (290 000 Écus le 2e, 800 000 le 10e, 6 M le 50e, 19 M le 100e). "
         "Tu n’es en survie que sur tes chunks : ailleurs tu visites en aventure, sans rien casser ni poser.")
w(PA + "page_achat.mcfunction", "$" + dlg(T("Parcelles", "dark_green", True),
    [f'{{type:"minecraft:plain_message",width:310,contents:{L(SOLDE_TXT, T("\\\\n" + INTRO, "gray"))}}}'],
    [btn(T(f"Acheter ma parcelle ({PRIX_PARCELLE // 1000000} M)", "green", True), 8301, 310), btn(T("Atelier", "white"), 8000, 150), btn(T("Rentrer", "white"), 8304, 150)], cols=2))
w(PA + "page_d.mcfunction", "$" + dlg(T("Ma parcelle", "dark_green", True),
    [f'{{type:"minecraft:plain_message",width:310,contents:{L(SOLDE_TXT, T("\\\\nParcelle n° $(q) · $(n) chunks sur 256. Pour débloquer un chunk, tiens-toi dedans (F3 + G montre les bords) et clique sur Débloquer.", "gray"))}}}'],
    [btn(T("Aller à ma parcelle", "green", True), 8302, 150), btn(T("Rentrer", "white"), 8304, 150),
     btn(L(T("Débloquer ce chunk", "gold", True), T("  $(px) Écus", "gray")), 8303, 310, "Débloque le chunk où tu te tiens, dans ta parcelle."),
     btn(T("Atelier", "white"), 8000, 150), btn(T("Actualiser", "gray"), 8300, 150)], cols=2))
w(PA + "entree.mcfunction", [f"execute if score #v c.t matches 8300 run return run function {NS}:parcelle/page",
                             f"execute if score #v c.t matches 8301 run return run function {NS}:parcelle/acheter_parcelle",
                             f"execute if score #v c.t matches 8302 run return run function {NS}:parcelle/aller",
                             f"execute if score #v c.t matches 8303 run return run function {NS}:parcelle/acheter_chunk",
                             f"execute if score #v c.t matches 8304 run return run function {NS}:parcelle/rentrer"])
