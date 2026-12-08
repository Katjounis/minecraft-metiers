# 08/12/2026 : replanteur du Bûcheron, arbres en 2x2 (4 pousses). Importé par ref_skills.py ; le zip de prod a été patché avec ces mêmes fonctions.
NS = "metiers"
Q = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
def cells(dx, dz):
    return [(dx, 0), (0, dz), (dx, dz)]
F = {}
F["b/replante/poser"] = "\n".join([
    "$setblock ~ ~ ~ minecraft:$(pousse)",
    "particle minecraft:happy_villager ~ ~0.3 ~ 0.3 0.3 0.3 0 8",
    f"function {NS}:b/replante/gros"])
G = ["# 08/12/2026 : arbre en 2x2 (chêne noir, chêne pâle, et sapin ou jungle géants) : on replante les 4 pousses",
     "scoreboard players set #gros m.tmp 0",
     f'execute if data storage {NS}:bois {{pousse:"dark_oak_sapling"}} run scoreboard players set #gros m.tmp 1',
     f'execute if data storage {NS}:bois {{pousse:"pale_oak_sapling"}} run scoreboard players set #gros m.tmp 1']
for p in ("spruce_sapling", "jungle_sapling"):
    G.append(f'execute if score #abgros m.tmp matches 1 if data storage {NS}:bois {{pousse:"{p}"}} run scoreboard players set #gros m.tmp 1')
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for dy in (0, 1):
            G.append(f'execute if data storage {NS}:bois {{pousse:"{p}"}} if block ~{dx} ~{dy} ~{dz} #minecraft:logs run scoreboard players set #gros m.tmp 1')
G.append(f"execute if score #gros m.tmp matches 1 run function {NS}:b/replante/carre")
F["b/replante/gros"] = "\n".join(G)
C = []
for n, (dx, dz) in enumerate(Q):
    C.append(f"execute if function {NS}:b/replante/q{n}_tronc run return run function {NS}:b/replante/q{n}_planter with storage {NS}:bois")
for n, (dx, dz) in enumerate(Q):
    C.append(f"execute if function {NS}:b/replante/q{n}_ok run return run function {NS}:b/replante/q{n}_planter with storage {NS}:bois")
F["b/replante/carre"] = "\n".join(C)
F["b/replante/c_ok"] = "\n".join(["execute if block ~ ~ ~ #minecraft:logs run return 1",
                                  "execute if block ~ ~ ~ #minecraft:air if block ~ ~-1 ~ #minecraft:dirt run return 1", "return 0"])
for n, (dx, dz) in enumerate(Q):
    F[f"b/replante/q{n}_ok"] = "\n".join([f"execute positioned ~{x} ~ ~{z} unless function {NS}:b/replante/c_ok run return 0" for x, z in cells(dx, dz)] + ["return 1"])
    F[f"b/replante/q{n}_tronc"] = "\n".join([f"execute unless function {NS}:b/replante/q{n}_ok run return 0"] +
                                           [f"execute positioned ~{x} ~ ~{z} if block ~ ~ ~ #minecraft:logs run return 1" for x, z in cells(dx, dz)] + ["return 0"])
    F[f"b/replante/q{n}_planter"] = "\n".join(
        [f"$execute positioned ~{x} ~ ~{z} if block ~ ~ ~ #minecraft:air if block ~ ~-1 ~ #minecraft:dirt run setblock ~ ~ ~ minecraft:$(pousse)" for x, z in cells(dx, dz)] +
        [f"execute positioned ~{x} ~ ~{z} run particle minecraft:happy_villager ~ ~0.3 ~ 0.3 0.3 0.3 0 6" for x, z in cells(dx, dz)])
# lignes à ajouter en tête de tick (remise à zéro) et de demarrer (tronc 2x2 repéré avant l'abattage)
TICK_TETE = "scoreboard players set #abgros m.tmp 0"
DEM_TETE = [f"execute if block ~{dx} ~ ~{dz} #minecraft:logs run scoreboard players set #abgros m.tmp 1" for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1))]
