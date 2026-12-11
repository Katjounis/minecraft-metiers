# -*- coding: utf-8 -*-
"""Salle du casino (dimension casino:casino), décrite bloc par bloc puis écrite en commandes fill/setblock.

Coordonnées absolues. Sol en y = 64 (on marche en y = 65), plafond en y = 74, murs en x = ±22 et z = ±22.
  - Ouest : 8 machines à sous alignées contre le mur, tabourets devant.
  - Centre nord : la table de roulette (roue qui tourne) et son croupier.
  - Est : deux tables de blackjack, croupiers, chaises.
  - Nord : le comptoir des jeux (pile ou face, dés du Sept, tickets à gratter), étagères et enseigne CASINO.
  - Sud : l'arrivée et la porte de sortie.
Moquette rouge à losanges noirs et or, murs tendus de rouge entre des pilastres en chêne noir, bandeau d'or,
plafond à caissons éclairés, lustres, colonnes de quartz, plantes, banquettes.
"""
M = "minecraft:"
V = {}
R = 22          # demi-largeur (murs)
Y0 = 64         # sol


def P(x, y, z, b):
    V[(x, y, z)] = b if ":" in b else M + b


def BX(x1, y1, z1, x2, y2, z2, b):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for y in range(min(y1, y2), max(y1, y2) + 1):
            for z in range(min(z1, z2), max(z1, z2) + 1):
                P(x, y, z, b)


# ------------------------------------------------------------------ sol : moquette rouge à losanges
for x in range(-R, R + 1):
    for z in range(-R, R + 1):
        if abs(x) == R or abs(z) == R:
            b = "polished_blackstone_bricks"
        elif abs(x) == R - 1 or abs(z) == R - 1:
            b = "polished_blackstone"
        else:
            d1, d2 = (x + z) % 8 == 0, (x - z) % 8 == 0
            b = "gold_block" if d1 and d2 else "black_concrete" if d1 or d2 else "red_concrete"
        P(x, Y0, z, b)
        P(x, Y0 - 1, z, "polished_blackstone")

# ------------------------------------------------------------------ murs
def mur(x, z, t):  # t : position le long du mur
    P(x, 65, z, "polished_blackstone_bricks")
    pil = t % 4 == 0
    for y in range(66, 71):
        P(x, y, z, "stripped_dark_oak_log[axis=y]" if pil else "red_terracotta")
    if pil and t % 8 == 0:
        P(x, 68, z, "ochre_froglight")
    P(x, 71, z, "gold_block")
    P(x, 72, z, "dark_oak_planks"); P(x, 73, z, "dark_oak_planks")


for t in range(-R, R + 1):
    mur(t, -R, t); mur(t, R, t); mur(-R, t, t); mur(R, t, t)
for x in (-R, R):
    for z in (-R, R):
        BX(x, 65, z, x, 73, z, "quartz_pillar[axis=y]")

# ------------------------------------------------------------------ plafond à caissons
for x in range(-R, R + 1):
    for z in range(-R, R + 1):
        if x % 6 == 3 and z % 6 == 3:
            b = "pearlescent_froglight"
        elif x % 6 == 0 or z % 6 == 0:
            b = "stripped_dark_oak_log[axis=x]" if z % 6 == 0 else "stripped_dark_oak_log[axis=z]"
        else:
            b = "dark_oak_planks"
        P(x, 74, z, b)
        P(x, 75, z, "polished_blackstone")
for x in range(-R + 1, R):
    for z in range(-R + 1, R):
        if z % 6 == 0:
            P(x, 73, z, "dark_oak_planks")

# ------------------------------------------------------------------ lustres
def lustre(cx, cz):
    P(cx, 73, cz, "gold_block"); P(cx, 72, cz, "end_rod[facing=down]")
    for dx, dz in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        P(cx + dx, 71, cz + dz, "gold_block")
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        P(cx + dx, 70, cz + dz, "lantern[hanging=true]")
    for dx, dz in ((1, 1), (-1, -1), (1, -1), (-1, 1)):
        P(cx + dx, 71, cz + dz, "end_rod[facing=up]")
    P(cx, 70, cz, "end_rod[facing=down]")


for cx, cz in ((-9, -10), (9, -10), (-9, 6), (9, 6), (0, 12)):
    lustre(cx, cz)

# ------------------------------------------------------------------ machines à sous (ouest)
SLOTS_Z = [-15, -11, -7, -3, 1, 5, 9, 13]
for z in SLOTS_Z:
    x = -21
    P(x, 65, z, "polished_blackstone_bricks"); P(x, 66, z, "gold_block"); P(x, 67, z, "sea_lantern")
    P(x, 68, z, "gold_block"); P(x, 69, z, "shroomlight")
    for dz in (-1, 1):
        P(x, 65, z + dz, "dark_oak_planks"); P(x, 66, z + dz, "red_nether_bricks")
        P(x, 67, z + dz, "red_nether_bricks"); P(x, 68, z + dz, "dark_oak_slab[type=bottom]")
    P(x, 67, z + 1, "red_nether_bricks")
    P(-19, 65, z, "dark_oak_fence"); P(-19, 66, z, "red_carpet")
# séparations basses entre les machines
for z in SLOTS_Z[:-1]:
    P(-21, 65, z + 2, "potted_flowering_azalea_bush")

# ------------------------------------------------------------------ roulette (centre nord) : x -4..4, z -8..-4
RT = []
for x in range(-4, 5):
    for z in range(-8, -3):
        if (abs(x) == 4 and z in (-8, -4)):
            continue
        RT.append((x, z))
for x, z in RT:
    bord = (x, z) in RT and any((x + dx, z + dz) not in RT for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    P(x, 65, z, "dark_oak_planks" if bord else "green_wool")
    if bord:
        P(x, 66, z, "dark_oak_slab[type=bottom]")
P(0, 66, -6, "polished_blackstone_slab[type=bottom]")
BX(-1, 64, -10, 1, 64, -10, "gold_block")

# ------------------------------------------------------------------ blackjack (est) : deux tables x 14..18
BJ_Z = [-10, 8]
for cz in BJ_Z:
    for x in range(14, 19):
        for z in range(cz - 2, cz + 3):
            if x == 14 and abs(z - cz) == 2:
                continue
            bord = x in (14, 18) or abs(z - cz) == 2 or (x == 15 and abs(z - cz) == 2)
            P(x, 65, z, "dark_oak_planks" if bord else "green_wool")
            if bord and x != 18:
                P(x, 66, z, "dark_oak_slab[type=bottom]")
    for dz in (-2, 0, 2):
        P(12, 65, cz + dz, "dark_oak_stairs[facing=west]")
    BX(19, 64, cz - 1, 20, 64, cz + 1, "gold_block")

# ------------------------------------------------------------------ comptoir des jeux (nord) : z -19
for x in range(-12, 13):
    P(x, 65, -19, "dark_oak_planks" if x % 4 else "stripped_dark_oak_log[axis=y]")
    P(x, 66, -19, "polished_blackstone_slab[type=bottom]")
for x in range(-12, 13):  # étagères du fond
    P(x, 65, -21, "barrel[facing=south]")
    P(x, 66, -21, "dark_oak_slab[type=top]")
    P(x, 67, -21, ["brewing_stand", "potted_red_tulip", "decorated_pot", "potted_bamboo"][x % 4])
for x in (-13, 13):
    BX(x, 65, -21, x, 66, -19, "dark_oak_planks")
for x in (-8, 0, 8):
    P(x, 67, -19, "lantern")

# ------------------------------------------------------------------ colonnes, plantes, banquettes
for x, z in ((-10, -2), (10, -2), (-10, 15), (10, 15)):
    P(x, 65, z, "gold_block"); BX(x, 66, z, x, 72, z, "quartz_pillar[axis=y]"); P(x, 73, z, "gold_block")
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        P(x + dx, 65, z + dz, "potted_flowering_azalea_bush" if (dx + dz) > 0 else "potted_bamboo")
for sx in (-1, 1):  # banquettes dans les coins sud
    x0 = 17 * sx
    BX(min(16 * sx, 20 * sx), 65, 20, max(16 * sx, 20 * sx), 65, 20, "dark_oak_stairs[facing=south]")
    P(18 * sx, 65, 18, "dark_oak_fence"); P(18 * sx, 66, 18, "potted_flowering_azalea_bush")

# ------------------------------------------------------------------ îlot de machines à sous (centre ouest), dos à dos
ILOT_X = [-15, -12, -9, -6]
for x in ILOT_X:
    z = 7
    P(x, 65, z, "polished_blackstone_bricks"); P(x, 66, z, "gold_block"); P(x, 67, z, "sea_lantern")
    P(x, 68, z, "gold_block"); P(x, 69, z, "shroomlight")
    for dx in (-1, 1):
        P(x + dx, 65, z, "dark_oak_planks"); P(x + dx, 66, z, "red_nether_bricks"); P(x + dx, 67, z, "red_nether_bricks")
        P(x + dx, 68, z, "dark_oak_slab[type=bottom]")
    for dz in (-2, 2):
        P(x, 65, z + dz, "dark_oak_fence"); P(x, 66, z + dz, "red_carpet")
BX(-17, 64, 6, -4, 64, 8, "polished_blackstone")

# ------------------------------------------------------------------ podium du jackpot (centre)
BX(-1, 64, 3, 1, 64, 5, "gold_block"); P(0, 65, 4, "gold_block"); BX(0, 66, 4, 0, 67, 4, "quartz_pillar[axis=y]")
P(0, 68, 4, "gold_block"); P(0, 69, 4, "end_rod[facing=up]")
for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
    P(dx, 65, 4 + dz, "polished_blackstone_slab[type=bottom]")
for dx, dz in ((1, 1), (-1, -1), (1, -1), (-1, 1)):
    P(dx, 65, 4 + dz, "lantern")

# ------------------------------------------------------------------ salon (est, entre les tables de blackjack)
for cz in (-1, 3):
    P(12, 65, cz, "dark_oak_fence"); P(12, 66, cz, "spruce_pressure_plate")
    P(11, 65, cz, "red_wool"); P(13, 65, cz, "red_wool")
    P(11, 66, cz, "red_carpet"); P(13, 66, cz, "red_carpet")

# ------------------------------------------------------------------ entrée / sortie (sud)
BX(-2, 65, 21, 2, 69, 21, "gold_block")
BX(-1, 65, 21, 1, 68, 21, "black_stained_glass")
BX(-3, 64, 18, 3, 64, 20, "polished_blackstone")
BX(-1, 64, 19, 1, 64, 20, "gold_block")
for x in (-3, 3):
    P(x, 65, 20, "polished_blackstone_wall"); P(x, 66, 20, "lantern")

# ------------------------------------------------------------------ commandes (fill par séries le long de x)
def commandes():
    out = []
    out += [f"fill -24 {y} -24 24 {y + 3} 24 minecraft:air" for y in range(Y0 - 1, 78, 4)]
    cle = sorted(V.items(), key=lambda kv: (kv[0][1], kv[0][2], kv[0][0]))
    i = 0
    while i < len(cle):
        (x, y, z), b = cle[i]
        j = i
        while j + 1 < len(cle) and cle[j + 1][0] == (x + (j + 1 - i), y, z) and cle[j + 1][1] == b:
            j += 1
        if j > i:
            out.append(f"fill {x} {y} {z} {x + j - i} {y} {z} {b}")
        else:
            out.append(f"setblock {x} {y} {z} {b}")
        i = j + 1
    return out
