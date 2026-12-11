# -*- coding: utf-8 -*-
# Maison d'accueil des Parcelles (v3, 11/12/2026), exécuté par parcelles.py.
# Tout est décrit bloc par bloc dans un dictionnaire V[(x, y, z)] (x vers l'est, z vers le sud, y = 0 : couche d'herbe 63,
# coin nord-ouest du chunk central en 0, 0, 0), puis écrit en setblock du bas vers le haut (supports avant lanternes,
# moitiés basses avant moitiés hautes). Les clôtures, vitres et murets reçoivent leurs connexions calculées ici.
# Contenu : terrasse en pierre surélevée, maison à deux niveaux (rez en moellons, étage à colombages en encorbellement,
# balcon, toit en tuiles de deepslate, cheminée qui fume, intérieur meublé sur deux étages avec échelle), place pavée,
# mare creusée avec ponton, nénuphars et cannes à sucre, puits couvert, deux cerisiers, massifs, buissons, réverbères.
M = "minecraft:"
V = {}


def P(x, y, z, b):
    V[(x, y, z)] = b if ":" in b else M + b


def BX(x1, y1, z1, x2, y2, z2, b):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        for y in range(min(y1, y2), max(y1, y2) + 1):
            for z in range(min(z1, z2), max(z1, z2) + 1):
                P(x, y, z, b)


def AIR(x1, y1, z1, x2, y2, z2):
    for x in range(x1, x2 + 1):
        for y in range(y1, y2 + 1):
            for z in range(z1, z2 + 1):
                V.pop((x, y, z), None)


def rnd(x, z, s=0):
    return ((x * 73856093) ^ (z * 19349663) ^ (s * 83492791) ^ 0x5bd1e995) % 100


def mix(x, z, s, choix):  # choix : [(bloc, poids), ...]
    r, acc = rnd(x, z, s), 0
    for b, p in choix:
        acc += p
        if r < acc:
            return b
    return choix[-1][0]


PIERRE = [("stone_bricks", 40), ("mossy_stone_bricks", 30), ("cracked_stone_bricks", 15), ("cobblestone", 15)]
MOELLON = [("cobblestone", 45), ("mossy_cobblestone", 30), ("stone_bricks", 15), ("andesite", 10)]
PAVE = [("polished_andesite", 35), ("stone_bricks", 25), ("cobblestone", 15), ("mossy_cobblestone", 10), ("andesite", 15)]

# ------------------------------------------------------------------ terrasse x1..14, z0..7 (dessus à y1)
for x in range(1, 15):
    for z in range(0, 8):
        if (x, z) in ((1, 0), (14, 0), (1, 7), (14, 7)):
            continue
        bord = x in (1, 14) or z in (0, 7)
        P(x, 1, z, mix(x, z, 1, PIERRE) if bord else "grass_block")
        P(x, 0, z, "dirt")
P(7, 1, 6, "polished_andesite"); P(8, 1, 6, "polished_andesite"); P(7, 1, 7, "polished_andesite"); P(8, 1, 7, "polished_andesite")
P(7, 1, 8, "stone_brick_stairs[facing=north]"); P(8, 1, 8, "stone_brick_stairs[facing=north]")
P(6, 1, 8, "stone_brick_slab[type=bottom]"); P(9, 1, 8, "stone_brick_slab[type=bottom]")

# ------------------------------------------------------------------ maison : emprise x3..12, z1..5 ; étage x3..12, z1..6
for x in range(3, 13):
    for z in range(1, 6):
        P(x, 1, z, "cobblestone" if x in (3, 12) or z in (1, 5) else "spruce_planks")
for y in range(2, 5):  # rez en moellons
    for x in range(3, 13):
        for z in range(1, 6):
            if x in (3, 12) or z in (1, 5):
                P(x, y, z, mix(x * 7 + y, z, 2, MOELLON))
for x, z in ((3, 1), (12, 1), (3, 5), (12, 5)):
    BX(x, 2, z, x, 4, z, "dark_oak_log[axis=y]")
AIR(4, 2, 2, 11, 4, 4)
EW, NSV = "glass_pane", "glass_pane"
for z in (1, 5):
    BX(4, 3, z, 5, 3, z, EW); BX(10, 3, z, 11, 3, z, EW)
P(3, 3, 3, NSV)
P(7, 2, 5, "dark_oak_door[facing=north,half=lower,hinge=left]"); P(7, 3, 5, "dark_oak_door[facing=north,half=upper,hinge=left]")
P(8, 2, 5, "dark_oak_door[facing=north,half=lower,hinge=right]"); P(8, 3, 5, "dark_oak_door[facing=north,half=upper,hinge=right]")
# plancher de l'étage, sablières et encorbellement
for x in range(3, 13):
    for z in range(1, 7):
        P(x, 5, z, "dark_oak_planks")
BX(3, 5, 1, 12, 5, 1, "dark_oak_log[axis=x]"); BX(3, 5, 6, 12, 5, 6, "dark_oak_log[axis=x]")
BX(3, 5, 1, 3, 5, 6, "dark_oak_log[axis=z]"); BX(12, 5, 1, 12, 5, 6, "dark_oak_log[axis=z]")
for x in (3, 6, 9, 12):
    P(x, 4, 6, "dark_oak_stairs[facing=north,half=top]")
P(5, 4, 6, "lantern[hanging=true]"); P(10, 4, 6, "lantern[hanging=true]")
SG = 'dark_oak_wall_sign[facing=south]{front_text:{color:"white",has_glowing_text:1b,messages:["","%s","",""]}}'
P(7, 4, 6, SG % "Bienvenue"); P(8, 4, 6, SG % "chez toi !")
# étage à colombages
for y in range(6, 9):
    for x in range(3, 13):
        for z in range(1, 7):
            if x in (3, 12) or z in (1, 6):
                P(x, y, z, "calcite")
for x in (3, 6, 9, 12):
    for z in (1, 6):
        BX(x, 6, z, x, 8, z, "stripped_dark_oak_log[axis=y]")
AIR(4, 6, 2, 11, 8, 5)
for z in (1, 6):
    BX(4, 6, z, 5, 7, z, EW); BX(10, 6, z, 11, 7, z, EW)
BX(7, 7, 1, 8, 7, 1, EW)
BX(3, 6, 3, 3, 7, 4, NSV); BX(12, 6, 3, 12, 7, 4, NSV)
# porte-fenêtre et balcon
P(7, 6, 6, "dark_oak_door[facing=north,half=lower,hinge=left]"); P(7, 7, 6, "dark_oak_door[facing=north,half=upper,hinge=left]")
P(8, 6, 6, "dark_oak_door[facing=north,half=lower,hinge=right]"); P(8, 7, 6, "dark_oak_door[facing=north,half=upper,hinge=right]")
BX(6, 5, 7, 9, 5, 8, "dark_oak_slab[type=top]")
BX(6, 6, 8, 9, 6, 8, "dark_oak_fence"); P(6, 6, 7, "dark_oak_fence"); P(9, 6, 7, "dark_oak_fence")
P(6, 7, 8, "potted_flowering_azalea_bush"); P(9, 7, 8, "potted_flowering_azalea_bush")
for x in (6, 9):
    P(x, 4, 7, "dark_oak_stairs[facing=north,half=top]"); P(x, 4, 8, "dark_oak_stairs[facing=north,half=top]")
# jardinières sous les fenêtres de l'étage
for x, pot in ((4, "potted_red_tulip"), (5, "potted_cornflower"), (10, "potted_allium"), (11, "potted_oxeye_daisy")):
    P(x, 5, 7, "spruce_trapdoor[facing=south,half=top,open=false]"); P(x, 6, 7, pot)
# toit (faîtage est-ouest, débord d'un bloc)
TU = "deepslate_tile_stairs"
for i, (zn, zs) in enumerate(((0, 7), (1, 6), (2, 5))):
    BX(2, 9 + i, zn, 13, 9 + i, zn, f"{TU}[facing=south]"); BX(2, 9 + i, zs, 13, 9 + i, zs, f"{TU}[facing=north]")
BX(2, 12, 3, 13, 12, 4, "deepslate_tile_slab[type=bottom]")
for x in (2, 13):  # rives : moitié haute en planches sombres sous le débord
    for y, z in ((9, 1), (9, 6), (10, 2), (10, 5), (11, 3), (11, 4)):
        P(x, y, z, "dark_oak_stairs[facing=%s,half=top]" % ("south" if z < 4 else "north"))
BX(3, 9, 1, 12, 9, 1, "dark_oak_log[axis=x]"); BX(3, 9, 6, 12, 9, 6, "dark_oak_log[axis=x]")
for x in (3, 12):
    BX(x, 9, 1, x, 9, 6, "dark_oak_log[axis=z]"); BX(x, 10, 2, x, 10, 5, "calcite"); BX(x, 11, 3, x, 11, 4, "dark_oak_planks")
    BX(x, 10, 3, x, 10, 4, NSV)
# cheminée en briques qui fume (côté est)
BX(13, 2, 2, 13, 3, 3, "cobblestone"); BX(13, 4, 2, 13, 13, 3, "bricks")
P(13, 14, 2, "campfire[lit=true,facing=south]"); P(13, 14, 3, "brick_slab[type=bottom]")

# ------------------------------------------------------------------ intérieur du rez (sol y1, x4..11, z2..4)
P(4, 2, 2, "smoker[facing=east]"); P(4, 2, 3, "barrel[facing=up]"); P(4, 2, 4, "water_cauldron[level=3]")
P(4, 3, 3, "potted_fern")
P(5, 2, 3, "dark_oak_fence"); P(6, 2, 3, "dark_oak_fence"); P(5, 3, 3, "white_candle[candles=3,lit=true]"); P(6, 3, 3, "spruce_pressure_plate")
P(5, 2, 2, "spruce_stairs[facing=north]"); P(6, 2, 2, "spruce_stairs[facing=north]")
P(5, 2, 4, "spruce_stairs[facing=south]"); P(6, 2, 4, "spruce_stairs[facing=south]")
BX(9, 2, 2, 9, 6, 2, "ladder[facing=south]")
P(10, 2, 2, "chest[facing=south]"); P(10, 2, 4, "lectern[facing=north]")
BX(7, 2, 3, 9, 2, 4, "red_carpet"); P(8, 2, 3, "white_carpet")
P(7, 4, 3, "lantern[hanging=true]"); P(10, 4, 4, "lantern[hanging=true]")
# étage (sol y5, x4..11, z2..5)
P(4, 6, 2, "blue_bed[facing=west,part=head]"); P(5, 6, 2, "blue_bed[facing=west,part=foot]")
P(4, 6, 5, "blue_bed[facing=west,part=head]"); P(5, 6, 5, "blue_bed[facing=west,part=foot]")
P(4, 6, 3, "barrel[facing=up]"); P(4, 7, 3, "lantern"); P(4, 6, 4, "crafting_table")
BX(11, 6, 4, 11, 7, 5, "bookshelf"); P(11, 6, 2, "chest[facing=west]"); P(11, 6, 3, "potted_azalea_bush")
BX(6, 6, 3, 8, 6, 4, "light_blue_carpet"); P(7, 6, 3, "white_carpet"); P(10, 6, 5, "white_carpet")
BX(6, 9, 2, 6, 9, 5, "dark_oak_log[axis=z]"); BX(9, 9, 2, 9, 9, 5, "dark_oak_log[axis=z]")
P(6, 8, 4, "lantern[hanging=true]"); P(9, 8, 4, "lantern[hanging=true]")

# ------------------------------------------------------------------ abords de la maison (sur la terrasse)
for x, fl in ((3, "peony"), (4, "rose_bush"), (5, "lilac"), (10, "lilac"), (11, "rose_bush"), (12, "peony")):
    P(x, 2, 6, fl + "[half=lower]"); P(x, 3, 6, fl + "[half=upper]")
P(6, 2, 6, "fern"); P(9, 2, 6, "fern")
P(2, 2, 2, "azalea"); P(2, 2, 3, "large_fern[half=lower]"); P(2, 3, 3, "large_fern[half=upper]")
P(2, 2, 4, "composter[level=6]"); P(2, 2, 5, "potted_red_mushroom") ; P(2, 2, 1, "flowering_azalea")
BX(13, 2, 5, 13, 2, 6, "oak_log[axis=z]"); P(13, 3, 5, "oak_log[axis=z]"); P(13, 2, 4, "hay_block[axis=y]")
P(13, 2, 1, "barrel[facing=up]")
for x, z in ((5, 7), (10, 7)):  # réverbères sur le muret
    P(x, 2, z, "stone_brick_wall"); BX(x, 3, z, x, 4, z, "dark_oak_fence"); P(x, 5, z, "lantern")
for x in range(4, 12):
    if x not in (5, 10) and rnd(x, 0, 3) < 45:
        P(x, 2, 0, "fern" if rnd(x, 0, 4) < 50 else "short_grass")

# ------------------------------------------------------------------ place pavée (z9..11, x3..12) et allées
for x in range(2, 14):
    for z in range(9, 12):
        if (x in (2, 13) and rnd(x, z, 5) < 50):
            P(x, 0, z, "coarse_dirt" if rnd(x, z, 6) < 50 else "gravel")
        elif 3 <= x <= 12:
            P(x, 0, z, mix(x, z, 7, PAVE))
P(7, 0, 10, "chiseled_stone_bricks"); P(8, 0, 10, "chiseled_stone_bricks")

# ------------------------------------------------------------------ mare creusée à l'ouest (x1..6, z12..14)
mare = set()
for x in range(0, 8):
    for z in range(11, 16):
        if ((x - 3.4) / 2.7) ** 2 + ((z - 13.2) / 1.55) ** 2 <= 1 and 1 <= x and z <= 14:
            mare.add((x, z))
for x, z in mare:
    prof = ((x - 3.4) / 2.7) ** 2 + ((z - 13.2) / 1.55) ** 2 < 0.45
    P(x, 0, z, "water"); P(x, -1, z, "water" if prof else ("sand" if rnd(x, z, 8) < 60 else "clay"))
    P(x, -2, z, "clay" if prof else "dirt")
    if prof and rnd(x, z, 9) < 35:
        P(x, -1, z, "sea_pickle[pickles=3,waterlogged=true]")
for x in range(0, 9):
    for z in range(10, 16):
        if (x, z) in mare:
            continue
        if any((x + dx, z + dz) in mare for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (-1, -1), (1, -1), (-1, 1))):
            r = rnd(x, z, 10)
            P(x, 0, z, "sand" if r < 30 else "gravel" if r < 45 else "mud" if r < 55 else "grass_block")
            P(x, -1, z, "dirt")
            ortho = any((x + dx, z + dz) in mare for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if r >= 55 and ortho and rnd(x, z, 11) < 40:
                BX(x, 1, z, x, 1 + rnd(x, z, 12) % 2 + 1, z, "sugar_cane")
            elif r < 30 and rnd(x, z, 13) < 30:
                P(x, 1, z, "mossy_cobblestone")
lily = [c for c in sorted(mare) if rnd(*c, 14) < 30]
for x, z in lily[:4]:
    P(x, 1, z, "lily_pad")
# ponton côté place
for x, z in ((5, 12), (5, 13), (6, 12)):
    if (x, z) in mare:
        P(x, 0, z, "spruce_slab[type=top,waterlogged=true]")
# banc face à la mare
P(2, 1, 15, "spruce_stairs[facing=south]"); P(3, 1, 15, "spruce_stairs[facing=south]")
P(1, 1, 15, "spruce_trapdoor[facing=west,open=true]"); P(4, 1, 15, "spruce_trapdoor[facing=east,open=true]")

# ------------------------------------------------------------------ puits couvert à l'est (x11..13, z12..14)
BX(11, 0, 12, 13, 0, 14, "mossy_cobblestone"); BX(11, -1, 12, 13, -1, 14, "cobblestone")
P(12, 0, 13, "water"); P(12, -1, 13, "water"); P(12, -2, 13, "cobblestone")
for x in range(11, 14):
    for z in range(12, 15):
        if (x, z) != (12, 13):
            P(x, 1, z, mix(x, z, 15, [("cobblestone", 50), ("mossy_cobblestone", 50)]))
for x, z in ((11, 12), (13, 12), (11, 14), (13, 14)):
    BX(x, 2, z, x, 3, z, "spruce_fence")
for x in range(10, 15):
    for z in range(11, 16):
        coin = x in (10, 14) and z in (11, 15)
        if coin:
            P(x, 4, z, "spruce_slab[type=bottom]")
        elif z == 11:
            P(x, 4, z, "spruce_stairs[facing=south]")
        elif z == 15:
            P(x, 4, z, "spruce_stairs[facing=north]")
        elif x == 10:
            P(x, 4, z, "spruce_stairs[facing=east]")
        elif x == 14:
            P(x, 4, z, "spruce_stairs[facing=west]")
        else:
            P(x, 4, z, "spruce_planks")
for x in range(11, 14):
    for z in range(12, 15):
        P(x, 5, z, "spruce_slab[type=bottom]" if (x, z) != (12, 13) else "spruce_planks")
P(12, 6, 13, "spruce_slab[type=bottom]")
P(12, 3, 13, "lantern[hanging=true]")
# allée de la place au puits
for x, z in ((12, 11), (13, 11), (10, 12), (10, 13), (14, 13)):
    if (x, 0, z) not in V:
        P(x, 0, z, "dirt_path" if rnd(x, z, 16) < 60 else "coarse_dirt")

# ------------------------------------------------------------------ deux cerisiers
FEU = "cherry_leaves[persistent=true]"
for tx, tz, h in ((2, 9, 5), (14, 9, 5)):
    BX(tx, 1, tz, tx, h, tz, "cherry_log[axis=y]")
    P(tx, 0, tz, "rooted_dirt")
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        if 0 <= tx + dx <= 15 and (tx + dx, 0, tz + dz) not in V:
            P(tx + dx, 0, tz + dz, "moss_block")
    for y in range(h - 1, h + 3):
        r = 2 if y <= h else 1
        for dx in range(-r - 1, r + 2):
            for dz in range(-r - 1, r + 2):
                x, z = tx + dx, tz + dz
                if not (0 <= x <= 15 and 0 <= z <= 15) or (x, y, z) in V:
                    continue
                d = abs(dx) + abs(dz)
                if d <= r + 1 and not (abs(dx) == r + 1 and abs(dz) == r + 1) and rnd(x * 3 + y, z, 17) < (92 if d <= r else 55):
                    P(x, y, z, FEU)
    for dx, dz in ((2, 1), (-2, -1), (1, -2), (-1, 2), (3, 0), (-3, 0)):  # branches tombantes
        x, z = tx + dx, tz + dz
        if 0 <= x <= 15 and 0 <= z <= 15 and (x, h - 2, z) not in V and (x, h - 1, z) in V:
            P(x, h - 2, z, FEU)
    for dx in range(-2, 3):
        for dz in range(-2, 3):
            x, z = tx + dx, tz + dz
            if 0 <= x <= 15 and 0 <= z <= 15 and (x, 1, z) not in V and V.get((x, 0, z), M + "grass_block") in (M + "grass_block", M + "moss_block") and rnd(x, z, 18) < 70:
                P(x, 1, z, "pink_petals[flower_amount=%d,facing=north]" % (rnd(x, z, 19) % 4 + 1))

# ------------------------------------------------------------------ buissons, réverbères et herbes
for x, z, h in ((0, 10, 2), (15, 11, 1), (15, 12, 2), (15, 13, 1), (8, 15, 1), (9, 15, 2), (10, 15, 1), (0, 15, 1), (15, 15, 2), (0, 8, 1), (15, 8, 1)):
    for y in range(1, h + 1):
        if (x, y, z) not in V and (x, 0, z) not in V:
            P(x, y, z, "flowering_azalea_leaves[persistent=true]" if rnd(x, z + y, 20) < 50 else "azalea_leaves[persistent=true]")
for x, z in ((9, 13), (6, 9)):
    P(x, 1, z, "stone_brick_wall"); BX(x, 2, z, x, 3, z, "dark_oak_fence"); P(x, 4, z, "lantern")
FL = ["poppy", "cornflower", "allium", "oxeye_daisy", "azure_bluet", "lily_of_the_valley", "orange_tulip", "pink_tulip", "dandelion"]
for x in range(0, 16):
    for z in range(0, 16):
        if (x, 0, z) in V or (x, 1, z) in V:
            continue
        r = rnd(x, z, 21)
        if r < 22:
            P(x, 1, z, "short_grass")
        elif r < 30:
            P(x, 1, z, FL[rnd(x, z, 22) % len(FL)])
        elif r < 33:
            P(x, 1, z, "fern")
        elif r < 37:
            P(x, 0, z, "moss_block" if r < 35 else "coarse_dirt")

# ------------------------------------------------------------------ connexions des clôtures, vitres et murets
SOUPLE = ("stairs", "slab", "fence", "pane", "_wall", "door", "trapdoor", "lantern", "carpet", "sign", "candle", "pressure_plate",
          "ladder", "potted", "flower", "fern", "grass", "petals", "lily", "cane", "bed", "campfire", "azalea", "lilac", "peony",
          "rose_bush", "poppy", "allium", "daisy", "bluet", "tulip", "dandelion", "lily_of", "pickle", "water", "chest", "lectern",
          "cauldron", "composter")


def nom(b):
    return b.split("[")[0].split("{")[0]


def plein(b):
    return b is not None and not any(k in nom(b) for k in SOUPLE)


for (x, y, z), b in list(V.items()):
    n = nom(b)
    voisins = {"north": V.get((x, y, z - 1)), "south": V.get((x, y, z + 1)), "west": V.get((x - 1, y, z)), "east": V.get((x + 1, y, z))}
    if n.endswith("_fence"):
        s = ",".join(f"{d}={'true' if (v and nom(v).endswith('_fence')) or plein(v) else 'false'}" for d, v in voisins.items())
        V[(x, y, z)] = f"{n}[{s}]"
    elif n.endswith("glass_pane"):
        s = ",".join(f"{d}={'true' if (v and 'pane' in nom(v)) or plein(v) else 'false'}" for d, v in voisins.items())
        V[(x, y, z)] = f"{n}[{s}]"
    elif n.endswith("_wall") and "sign" not in n:
        s = ",".join(f"{d}={'low' if (v and nom(v).endswith('_wall')) or plein(v) else 'none'}" for d, v in voisins.items())
        V[(x, y, z)] = f"{n}[up=true,{s}]"

# ------------------------------------------------------------------ commandes : on vide, on pose l'herbe, puis bloc par bloc
ACCUEIL = ["fill ~0 ~1 ~0 ~15 ~15 ~15 minecraft:air", "fill ~0 ~0 ~0 ~15 ~0 ~15 minecraft:grass_block"]
for (x, y, z), b in sorted(V.items(), key=lambda kv: (kv[0][1], "water" in kv[1], kv[0][0], kv[0][2])):
    if y == 0 and b == M + "grass_block":
        continue
    ACCUEIL.append(f"setblock ~{x} ~{y} ~{z} {b}")
ACCUEIL += ["particle minecraft:happy_villager ~8 ~3 ~8 5 2 5 0 120", "particle minecraft:cherry_leaves ~8 ~6 ~9 7 1 2 0 80",
            "playsound minecraft:block.amethyst_block.chime master @a[distance=..32] ~8 ~1 ~8 1 0.8",
            "playsound minecraft:ui.toast.challenge_complete master @a[distance=..32] ~8 ~1 ~8 0.6 1.2"]
